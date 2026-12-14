"""Interfaccia web del gestionale ospiti (Flask)."""

from __future__ import annotations

import json
import os
import secrets
import time
from datetime import date, datetime, timedelta
from functools import wraps
from pathlib import Path

from flask import (Flask, abort, flash, jsonify, redirect, render_template, request,
                   send_from_directory, session, url_for)
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash

from . import copie, ross1000
from .alloggiati_ws import ClientAlloggiati, ErroreServizio, SimulatoreAlloggiati
from .config import Config, carica_config
from .db import Archivio
from .tabelle import Tabelle
from .tracciato import (ITALIA, MAX_GIORNI, TIPI_ALLOGGIATO, TIPI_CON_DOCUMENTO, data_partenza,
                        righe_soggiorno, valida_ospite, valida_soggiorno)

STATI_SOGGIORNO = {
    "bozza": "Da inviare",
    "controllato": "Controllato, da inviare",
    "simulato": "Provato (modalità prova)",
    "inviato": "Inviato",
    "inviato_parziale": "Inviato in parte",
}
TIPI_TURISMO = ["Non specificato", "Culturale", "Balneare", "Congressuale/Affari", "Enogastronomico",
                "Sportivo", "Religioso", "Naturalistico", "Altro"]
MEZZI_TRASPORTO = ["Non specificato", "Auto", "Aereo", "Treno", "Autobus", "Nave", "Moto", "Altro"]


def _chiave_sessione(cfg: Config) -> str:
    if cfg.chiave_sessione:
        return cfg.chiave_sessione
    file = cfg.cartella_dati / ".chiave_sessione"
    if file.exists():
        return file.read_text().strip()
    chiave = secrets.token_hex(32)
    file.write_text(chiave)
    try:
        os.chmod(file, 0o600)
    except OSError:
        pass
    return chiave


def create_app(cfg: Config | None = None, client=None) -> Flask:
    cfg = cfg or carica_config()
    cfg.cartella_dati.mkdir(parents=True, exist_ok=True)
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=_chiave_sessione(cfg),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        MAX_CONTENT_LENGTH=20 * 1024 * 1024,
        SESSION_COOKIE_SECURE=cfg.dietro_proxy_https,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
    )
    if cfg.dietro_proxy_https:  # dietro Caddy/Nginx: indirizzo reale del visitatore e schema https
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    archivio = Archivio(cfg.cartella_dati / "ospiti.sqlite")
    tabelle = Tabelle(cfg.cartella_dati / "tabelle")
    stato_client: dict = {"client": client}

    def servizio():
        if stato_client["client"] is None:
            if cfg.reale:
                stato_client["client"] = ClientAlloggiati(
                    cfg.alloggiati_utente, cfg.alloggiati_password, cfg.alloggiati_wskey, cfg.alloggiati_url)
            else:
                stato_client["client"] = SimulatoreAlloggiati()
        return stato_client["client"]

    app.extensions["gestionale"] = {"cfg": cfg, "archivio": archivio, "tabelle": tabelle}

    # ---- sicurezza ---------------------------------------------------------

    SOLO_AMMINISTRATORE = {"pagina_copie", "scarica_copia", "pagina_tabelle", "impostazioni"}
    tentativi: dict[str, list[float]] = {}  # indirizzo -> orari dei tentativi falliti
    MAX_TENTATIVI, FINESTRA = 5, 15 * 60

    def bloccato(indirizzo: str) -> bool:
        recenti = [t for t in tentativi.get(indirizzo, []) if time.time() - t < FINESTRA]
        tentativi[indirizzo] = recenti
        return len(recenti) >= MAX_TENTATIVI

    def utente_corrente() -> str:
        return session.get("utente", "") if cfg.accesso_protetto else ""

    def amministratore() -> bool:
        return not cfg.accesso_protetto or session.get("ruolo") == "amministratore"

    def token_csrf() -> str:
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        return session["csrf"]

    @app.context_processor
    def contesto():
        return {
            "cfg": cfg, "csrf": token_csrf, "STATI": STATI_SOGGIORNO, "TIPI": TIPI_ALLOGGIATO,
            "etichetta": tabelle.etichetta, "oggi": date.today(),
            "accesso_protetto": cfg.accesso_protetto, "utente": utente_corrente(),
            "amministratore": amministratore(),
        }

    @app.before_request
    def controlli():
        if cfg.accesso_protetto and request.endpoint not in ("accesso", "static"):
            nome = session.get("utente")
            if not nome or nome not in cfg.utenti or cfg.utenti[nome][0] != session.get("ruolo"):
                session.clear()
                return redirect(url_for("accesso", poi=request.path))
            if request.endpoint in SOLO_AMMINISTRATORE and not amministratore():
                abort(403)
        if request.method == "POST":
            inviato = request.form.get("csrf", "")
            if not inviato or not secrets.compare_digest(inviato, session.get("csrf", "")):
                abort(400, "Sessione scaduta: ricarica la pagina e riprova.")

    @app.after_request
    def intestazioni(risposta):
        risposta.headers.setdefault("X-Content-Type-Options", "nosniff")
        risposta.headers.setdefault("X-Frame-Options", "DENY")
        risposta.headers.setdefault("Referrer-Policy", "no-referrer")
        risposta.headers.setdefault("X-Robots-Tag", "noindex, nofollow")
        risposta.headers.setdefault("Cache-Control", "no-store")
        return risposta

    @app.route("/accesso", methods=["GET", "POST"])
    def accesso():
        if not cfg.accesso_protetto:
            return redirect(url_for("home"))
        if request.method == "POST":
            indirizzo = request.remote_addr or "?"
            if bloccato(indirizzo):
                flash("Troppi tentativi sbagliati: riprova tra 15 minuti.", "errore")
                return render_template("accesso.html"), 429
            nome = request.form.get("utente", "").strip().lower()
            password = request.form.get("password", "")
            ruolo, impronta = cfg.utenti.get(nome, ("", ""))
            if impronta and check_password_hash(impronta, password):
                tentativi.pop(indirizzo, None)
                session.clear()
                session.permanent = True
                session["utente"], session["ruolo"] = nome, ruolo
                app.logger.info("Accesso di %s", nome)
                poi = request.args.get("poi", "/")
                return redirect(poi if poi.startswith("/") and not poi.startswith("//") else "/")
            tentativi.setdefault(indirizzo, []).append(time.time())
            app.logger.warning("Accesso non riuscito per %r da %s", nome, indirizzo)
            flash("Nome utente o password non corretti.", "errore")
        return render_template("accesso.html")

    @app.post("/esci")
    def esci():
        session.clear()
        return redirect(url_for("accesso") if cfg.accesso_protetto else url_for("home"))

    # ---- soggiorni ---------------------------------------------------------

    @app.get("/")
    def home():
        soggiorni = archivio.elenco_soggiorni()
        for s in soggiorni:
            s["partenza"] = data_partenza(s["data_arrivo"], s["giorni"])
        da_inviare = [s for s in soggiorni if s["stato"] not in ("inviato",)]
        return render_template("home.html", soggiorni=soggiorni, da_inviare=da_inviare,
                               tabelle_ok=tabelle.disponibili)

    def leggi_soggiorno(form) -> tuple[dict, list[str]]:
        errori = []
        dati = {
            "data_arrivo": form.get("data_arrivo", ""),
            "riferimento": form.get("riferimento", "").strip()[:80],
            "canale_prenotazione": form.get("canale_prenotazione") if form.get("canale_prenotazione") in ross1000.CANALI_PRENOTAZIONE else "Non specificato",
            "tipo_turismo": form.get("tipo_turismo") if form.get("tipo_turismo") in TIPI_TURISMO else "Non specificato",
            "mezzo_trasporto": form.get("mezzo_trasporto") if form.get("mezzo_trasporto") in MEZZI_TRASPORTO else "Non specificato",
            "note": form.get("note", "").strip()[:500],
        }
        try:
            date.fromisoformat(dati["data_arrivo"])
        except ValueError:
            errori.append("Data di arrivo non valida.")
        try:
            dati["giorni"] = int(form.get("giorni", ""))
            if not 1 <= dati["giorni"] <= MAX_GIORNI:
                errori.append(f"I giorni di permanenza devono essere tra 1 e {MAX_GIORNI}.")
        except ValueError:
            errori.append("Numero di notti non valido.")
        try:
            dati["camere"] = max(1, int(form.get("camere", "1") or 1))
        except ValueError:
            errori.append("Numero di camere non valido.")
        return dati, errori

    def opzioni_soggiorno():
        return {"canali": ross1000.CANALI_PRENOTAZIONE, "turismi": TIPI_TURISMO, "mezzi": MEZZI_TRASPORTO,
                "max_giorni": MAX_GIORNI}

    @app.route("/soggiorni/nuovo", methods=["GET", "POST"])
    def nuovo_soggiorno():
        if request.method == "POST":
            dati, errori = leggi_soggiorno(request.form)
            if not errori:
                sid = archivio.crea_soggiorno(dati, utente_corrente())
                flash("Soggiorno creato. Ora inserisci gli ospiti, iniziando da chi presenta il documento.", "ok")
                return redirect(url_for("nuovo_ospite", sid=sid))
            for e in errori:
                flash(e, "errore")
            return render_template("soggiorno_modulo.html", s=dati, **opzioni_soggiorno())
        return render_template("soggiorno_modulo.html",
                               s={"data_arrivo": date.today().isoformat(), "giorni": 1, "camere": 1},
                               **opzioni_soggiorno())

    def soggiorno_o_404(sid: int) -> dict:
        s = archivio.soggiorno(sid)
        if not s:
            abort(404)
        return s

    @app.route("/soggiorni/<int:sid>/modifica", methods=["GET", "POST"])
    def modifica_soggiorno(sid):
        s = soggiorno_o_404(sid)
        if s["stato"] in ("inviato", "inviato_parziale"):
            flash("Il soggiorno è già stato inviato: le correzioni vanno fatte sul portale Alloggiati Web.", "errore")
            return redirect(url_for("soggiorno", sid=sid))
        if request.method == "POST":
            dati, errori = leggi_soggiorno(request.form)
            if not errori:
                archivio.aggiorna_soggiorno(sid, dati)
                flash("Soggiorno aggiornato.", "ok")
                return redirect(url_for("soggiorno", sid=sid))
            for e in errori:
                flash(e, "errore")
            s.update(dati)
        return render_template("soggiorno_modulo.html", s=s, **opzioni_soggiorno())

    @app.post("/soggiorni/<int:sid>/elimina")
    def elimina_soggiorno(sid):
        s = soggiorno_o_404(sid)
        if s["stato"] in ("inviato", "inviato_parziale"):
            flash("Un soggiorno già inviato non si può eliminare: resta nell'archivio.", "errore")
            return redirect(url_for("soggiorno", sid=sid))
        archivio.elimina_soggiorno(sid)
        flash("Soggiorno eliminato.", "ok")
        return redirect(url_for("home"))

    @app.get("/soggiorni/<int:sid>")
    def soggiorno(sid):
        s = soggiorno_o_404(sid)
        ospiti = archivio.ospiti_del_soggiorno(sid)
        problemi = valida_soggiorno(s, ospiti) if s["stato"] != "inviato" else []
        per_ospite = {o["id"]: valida_ospite(o, tabelle) for o in ospiti}
        return render_template("soggiorno.html", s=s, ospiti=ospiti, problemi=problemi, per_ospite=per_ospite,
                               partenza=data_partenza(s["data_arrivo"], s["giorni"]),
                               invii=archivio.invii_del_soggiorno(sid))

    # ---- ospiti ------------------------------------------------------------

    def leggi_ospite(form) -> dict:
        stato_nascita = tabelle.risolvi(form.get("stato_nascita", ""), "stati")
        comune_nascita = tabelle.risolvi(form.get("comune_nascita", ""), "comuni") if stato_nascita == ITALIA else ""
        provincia = ""
        if comune_nascita:
            luogo = tabelle.luogo(comune_nascita)
            provincia = luogo.provincia if luogo else form.get("provincia_nascita", "").strip().upper()[:2]
        tipo = form.get("tipo_alloggiato", "")
        stato_residenza = tabelle.risolvi(form.get("stato_residenza", ""), "stati")
        return {
            "tipo_alloggiato": tipo,
            "cognome": form.get("cognome", "").strip()[:60],
            "nome": form.get("nome", "").strip()[:40],
            "sesso": form.get("sesso", ""),
            "data_nascita": form.get("data_nascita", ""),
            "stato_nascita": stato_nascita,
            "comune_nascita": comune_nascita,
            "provincia_nascita": provincia,
            "cittadinanza": tabelle.risolvi(form.get("cittadinanza", ""), "stati"),
            "tipo_documento": form.get("tipo_documento", "").strip().upper() if tipo in TIPI_CON_DOCUMENTO else "",
            "numero_documento": form.get("numero_documento", "").strip()[:30] if tipo in TIPI_CON_DOCUMENTO else "",
            "luogo_rilascio": tabelle.risolvi(form.get("luogo_rilascio", "")) if tipo in TIPI_CON_DOCUMENTO else "",
            "stato_residenza": stato_residenza,
            "comune_residenza": tabelle.risolvi(form.get("comune_residenza", ""), "comuni") if stato_residenza == ITALIA else "",
        }

    def modulo_ospite(s, o, nuovo):
        return render_template("ospite_modulo.html", s=s, o=o, nuovo=nuovo, documenti=tabelle.documenti(),
                               tabelle_ok=tabelle.disponibili, ITALIA=ITALIA)

    @app.route("/soggiorni/<int:sid>/ospiti/nuovo", methods=["GET", "POST"])
    def nuovo_ospite(sid):
        s = soggiorno_o_404(sid)
        if s["stato"] in ("inviato",):
            flash("Il soggiorno è già stato inviato: per un nuovo ospite crea un nuovo soggiorno.", "errore")
            return redirect(url_for("soggiorno", sid=sid))
        if request.method == "POST":
            dati = leggi_ospite(request.form)
            errori = valida_ospite(dati, tabelle)
            if not errori or request.form.get("salva_comunque"):
                archivio.aggiungi_ospite(sid, dati, utente_corrente())
                flash(f"{dati['cognome']} {dati['nome']} aggiunto.", "ok")
                if request.form.get("poi") == "altro":
                    return redirect(url_for("nuovo_ospite", sid=sid))
                return redirect(url_for("soggiorno", sid=sid))
            for e in errori:
                flash(e, "errore")
            return modulo_ospite(s, dati, True)
        ospiti = archivio.ospiti_del_soggiorno(sid)
        predefinito = {"tipo_alloggiato": "16" if not ospiti else "19", "stato_nascita": "", "cittadinanza": ""}
        if ospiti:  # proponi lo stesso stato di residenza del primo ospite
            predefinito["stato_residenza"] = ospiti[0].get("stato_residenza", "")
            predefinito["comune_residenza"] = ospiti[0].get("comune_residenza", "")
        return modulo_ospite(s, predefinito, True)

    def ospite_o_404(oid: int) -> tuple[dict, dict]:
        o = archivio.ospite(oid)
        if not o:
            abort(404)
        return o, archivio.soggiorno(o["soggiorno_id"])

    @app.route("/ospiti/<int:oid>/modifica", methods=["GET", "POST"])
    def modifica_ospite(oid):
        o, s = ospite_o_404(oid)
        if o["inviata"]:
            flash("Questa schedina è già stata acquisita dal portale: le correzioni vanno fatte su Alloggiati Web.", "errore")
            return redirect(url_for("soggiorno", sid=s["id"]))
        if request.method == "POST":
            dati = leggi_ospite(request.form)
            errori = valida_ospite(dati, tabelle)
            if not errori or request.form.get("salva_comunque"):
                archivio.aggiorna_ospite(oid, dati, utente_corrente())
                flash("Dati aggiornati.", "ok")
                return redirect(url_for("soggiorno", sid=s["id"]))
            for e in errori:
                flash(e, "errore")
            dati["id"] = oid
            return modulo_ospite(s, dati, False)
        return modulo_ospite(s, o, False)

    @app.post("/ospiti/<int:oid>/elimina")
    def elimina_ospite(oid):
        o, s = ospite_o_404(oid)
        if o["inviata"]:
            flash("Una schedina già acquisita dal portale non si può eliminare.", "errore")
        else:
            archivio.elimina_ospite(oid)
            flash("Ospite eliminato.", "ok")
        return redirect(url_for("soggiorno", sid=s["id"]))

    @app.get("/api/luoghi")
    def api_luoghi():
        tipo = request.args.get("tipo", "tutti")
        risultati = tabelle.cerca(request.args.get("q", ""), tipo if tipo in ("stati", "comuni", "tutti") else "tutti")
        return jsonify([l.etichetta() for l in risultati])

    # ---- controllo e invio --------------------------------------------------

    def salva_tracciato(sid: int, operazione: str, righe: list[str], esito) -> str:
        ora = datetime.now()
        cartella = cfg.cartella_dati / "invii" / f"{ora:%Y}" / f"{ora:%m}"
        cartella.mkdir(parents=True, exist_ok=True)
        base = f"{ora:%Y%m%d_%H%M%S}_soggiorno{sid}_{operazione}_{cfg.modalita}"
        (cartella / f"{base}.txt").write_bytes("\r\n".join(righe).encode("utf-8"))
        (cartella / f"{base}.esito.json").write_text(json.dumps({
            "operazione": operazione, "modalita": cfg.modalita, "utente": utente_corrente(), "eseguito_il": ora.isoformat(timespec="seconds"),
            "esito_generale": esito.generale.testo(), "schedine": len(righe), "valide": esito.valide,
            "dettaglio": [e.testo() for e in esito.dettaglio],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        return str((cartella / f"{base}.txt").relative_to(cfg.cartella_dati))

    def esegui(sid: int, operazione: str):
        s = soggiorno_o_404(sid)
        tutti = archivio.ospiti_del_soggiorno(sid)
        ospiti = [o for o in tutti if not o["inviata"]]
        if not ospiti:
            flash("Tutte le schedine di questo soggiorno sono già state inviate.", "ok")
            return redirect(url_for("soggiorno", sid=sid))
        errori = valida_soggiorno(s, tutti)
        for o in ospiti:
            errori += [f"{o['cognome']} {o['nome']}: {e}" for e in valida_ospite(o, tabelle)]
        if errori:
            for e in errori:
                flash(e, "errore")
            return redirect(url_for("soggiorno", sid=sid))
        ordinati, righe = righe_soggiorno(s, ospiti)
        try:
            client = servizio()
            esito = client.controlla(righe) if operazione == "controllo" else client.invia(righe)
        except (ErroreServizio, ValueError) as e:
            flash(str(e), "errore")
            return redirect(url_for("soggiorno", sid=sid))

        file = salva_tracciato(sid, operazione, righe, esito)
        archivio.registra_invio(soggiorno_id=sid, operazione=operazione, modalita=cfg.modalita,
                                schedine=len(righe), valide=esito.valide,
                                esito_generale=esito.generale.testo(), file_tracciato=file,
                                utente=utente_corrente())
        if not esito.generale.esito:
            flash(f"Il portale ha risposto con un errore: {esito.generale.testo()}", "errore")
            return redirect(url_for("soggiorno", sid=sid))

        acquisite = operazione == "invio" and cfg.reale
        esiti = {}
        for i, o in enumerate(ordinati):
            dettaglio = esito.dettaglio[i] if i < len(esito.dettaglio) else None
            corretta = dettaglio.esito if dettaglio else False
            prefisso = {"controllo": "Controllo", "invio": "Invio" if cfg.reale else "Invio di prova"}[operazione]
            testo = f"{prefisso}: " + (dettaglio.testo() if dettaglio else "nessun esito ricevuto")
            esiti[o["id"]] = (testo, acquisite and corretta)
        archivio.registra_esiti_ospiti(esiti)

        tutte_ok = esito.valide == len(righe)
        if operazione == "controllo":
            archivio.imposta_stato_soggiorno(sid, "controllato" if tutte_ok else "bozza")
            flash(f"Controllo completato: {esito.valide} schedine corrette su {len(righe)}.", "ok" if tutte_ok else "errore")
        elif not cfg.reale:
            archivio.imposta_stato_soggiorno(sid, "simulato")
            flash(f"Modalità prova: nessun dato inviato alla Questura. Schedine corrette: {esito.valide} su {len(righe)}.", "ok")
        else:
            gia_inviate = len(tutti) - len(ospiti)
            if tutte_ok:
                stato = "inviato"
            elif esito.valide + gia_inviate > 0:
                stato = "inviato_parziale"
            else:
                stato = "bozza"
            archivio.imposta_stato_soggiorno(sid, stato, inviato=esito.valide > 0)
            flash(f"Invio completato: {esito.valide} schedine acquisite su {len(righe)}.", "ok" if tutte_ok else "errore")
            if esito.valide > 0 and cfg.vps_copia_automatica:
                copia = copie.crea_copia_locale(archivio, cfg.cartella_dati, cfg.copie_locali_da_conservare)
                riuscito, messaggio = copie.copia_su_vps(cfg, copia)
                flash(messaggio, "ok" if riuscito else "errore")
        return redirect(url_for("soggiorno", sid=sid))

    @app.post("/soggiorni/<int:sid>/controlla")
    def controlla(sid):
        return esegui(sid, "controllo")

    @app.post("/soggiorni/<int:sid>/invia")
    def invia(sid):
        if request.form.get("conferma") != "si":
            flash("Conferma l'invio spuntando la casella.", "errore")
            return redirect(url_for("soggiorno", sid=sid))
        return esegui(sid, "invio")

    # ---- ricevute ---------------------------------------------------------

    @app.route("/ricevute", methods=["GET", "POST"])
    def ricevute():
        ieri = date.today() - timedelta(days=1)
        if request.method == "POST":
            try:
                giorno = date.fromisoformat(request.form.get("data", ""))
            except ValueError:
                giorno = None
            if not giorno or not (date.today() - timedelta(days=30) <= giorno <= ieri):
                flash("La ricevuta si scarica per un giorno degli ultimi 30, escluso oggi.", "errore")
            else:
                try:
                    esito, pdf = servizio().ricevuta(giorno)
                except (ErroreServizio, ValueError) as e:
                    esito, pdf = None, None
                    flash(str(e), "errore")
                if esito is not None and pdf:
                    cartella = cfg.cartella_dati / "ricevute" / f"{giorno:%Y}"
                    cartella.mkdir(parents=True, exist_ok=True)
                    nome = f"Ricevuta_{giorno:%Y%m%d}.pdf"
                    (cartella / nome).write_bytes(pdf)
                    archivio.registra_ricevuta(giorno.isoformat(), f"{giorno:%Y}/{nome}")
                    flash(f"Ricevuta del {giorno:%d/%m/%Y} salvata.", "ok")
                elif esito is not None:
                    flash(f"Ricevuta non disponibile: {esito.testo()}", "errore")
            return redirect(url_for("ricevute"))
        return render_template("ricevute.html", ricevute=archivio.elenco_ricevute(), ieri=ieri,
                               minimo=date.today() - timedelta(days=30))

    @app.get("/ricevute/<int:anno>/<nome>")
    def scarica_ricevuta(anno, nome):
        return send_from_directory(cfg.cartella_dati / "ricevute" / str(anno), nome, as_attachment=False)

    # ---- ISTAT ROSS 1000 ----------------------------------------------------

    @app.route("/istat", methods=["GET", "POST"])
    def istat():
        cartella = cfg.cartella_dati / "ross1000"
        if request.method == "POST":
            try:
                inizio = date.fromisoformat(request.form.get("inizio", ""))
                fine = date.fromisoformat(request.form.get("fine", ""))
                soggiorni = archivio.soggiorni_nel_periodo(inizio.isoformat(), fine.isoformat())
                ospiti = {s["id"]: archivio.ospiti_del_soggiorno(s["id"]) for s in soggiorni}
                xml, avvisi = ross1000.genera_xml(cfg, inizio, fine, soggiorni, ospiti)
            except (ValueError, ross1000.ErroreRoss) as e:
                flash(str(e) or "Date non valide.", "errore")
                return redirect(url_for("istat"))
            cartella.mkdir(parents=True, exist_ok=True)
            nome = f"ROSS1000_{cfg.ross_codice}_{inizio:%Y%m%d}_{fine:%Y%m%d}.xml"
            (cartella / nome).write_text(xml, encoding="utf-8")
            flash(f"File {nome} creato con {len(soggiorni)} soggiorni.", "ok")
            for a in avvisi:
                flash(a, "avviso")
            return redirect(url_for("istat"))
        primo = date.today().replace(day=1)
        fine_mese_prec = primo - timedelta(days=1)
        files = sorted((f.name for f in cartella.glob("*.xml")), reverse=True) if cartella.exists() else []
        return render_template("istat.html", files=files, inizio=fine_mese_prec.replace(day=1), fine=fine_mese_prec)

    @app.get("/istat/<nome>")
    def scarica_istat(nome):
        return send_from_directory(cfg.cartella_dati / "ross1000", nome, as_attachment=True)

    # ---- copie di sicurezza ---------------------------------------------------

    @app.route("/copie", methods=["GET", "POST"])
    def pagina_copie():
        if request.method == "POST":
            azione = request.form.get("azione")
            if azione == "crea":
                copia = copie.crea_copia_locale(archivio, cfg.cartella_dati, cfg.copie_locali_da_conservare)
                flash(f"Copia locale creata: {copia.name}", "ok")
                if request.form.get("anche_vps") and cfg.vps_configurato:
                    riuscito, messaggio = copie.copia_su_vps(cfg, copia)
                    flash(messaggio, "ok" if riuscito else "errore")
            elif azione == "vps":
                nome = Path(request.form.get("nome", "")).name
                file = cfg.cartella_dati / "copie" / nome
                if not nome.startswith("copia_") or not file.exists():
                    flash("Copia non trovata.", "errore")
                else:
                    riuscito, messaggio = copie.copia_su_vps(cfg, file)
                    flash(messaggio, "ok" if riuscito else "errore")
            return redirect(url_for("pagina_copie"))
        return render_template("copie.html", copie=copie.elenco_copie(cfg.cartella_dati),
                               cartella=cfg.cartella_dati)

    @app.get("/copie/<nome>")
    def scarica_copia(nome):
        if not nome.startswith("copia_"):
            abort(404)
        return send_from_directory(cfg.cartella_dati / "copie", nome, as_attachment=True)

    # ---- tabelle e impostazioni --------------------------------------------

    @app.route("/tabelle", methods=["GET", "POST"])
    def pagina_tabelle():
        if request.method == "POST":
            if request.form.get("azione") == "scarica":
                for nome in ("Luoghi", "Tipi_Documento", "Tipi_Alloggiato"):
                    try:
                        esito, contenuto = servizio().tabella(nome)
                        if not esito.esito:
                            flash(f"{nome}: {esito.testo()}", "errore")
                            continue
                        flash(f"{nome}: {tabelle.salva(nome, contenuto)} righe aggiornate.", "ok")
                    except (ErroreServizio, ValueError) as e:
                        flash(f"{nome}: {e}", "errore")
            elif request.form.get("azione") == "carica":
                nome = request.form.get("nome")
                file = request.files.get("file")
                if nome not in ("Luoghi", "Tipi_Documento", "Tipi_Alloggiato") or not file:
                    flash("Scegli la tabella e il file CSV.", "errore")
                else:
                    grezzo = file.read()
                    try:
                        testo = grezzo.decode("utf-8-sig")
                    except UnicodeDecodeError:
                        testo = grezzo.decode("cp1252", errors="replace")
                    try:
                        flash(f"{nome}: {tabelle.salva(nome, testo)} righe caricate.", "ok")
                    except ValueError as e:
                        flash(str(e), "errore")
            return redirect(url_for("pagina_tabelle"))
        return render_template("tabelle.html", stato=tabelle.stato_tabelle(), disponibili=tabelle.disponibili)

    @app.route("/impostazioni", methods=["GET", "POST"])
    def impostazioni():
        if request.method == "POST":
            try:
                esito = servizio().autentica()
                flash("Connessione al portale riuscita." if esito.esito else f"Connessione non riuscita: {esito.testo()}",
                      "ok" if esito.esito else "errore")
            except (ErroreServizio, ValueError) as e:
                flash(str(e), "errore")
            return redirect(url_for("impostazioni"))
        return render_template("impostazioni.html")

    @app.errorhandler(400)
    def richiesta_non_valida(e):
        return render_template("errore.html", messaggio=getattr(e, "description", "Richiesta non valida.")), 400

    @app.errorhandler(403)
    def vietato(e):
        return render_template("errore.html", messaggio="Questa sezione è riservata all'amministratore."), 403

    @app.errorhandler(404)
    def non_trovato(e):
        return render_template("errore.html", messaggio="Pagina non trovata."), 404

    return app
