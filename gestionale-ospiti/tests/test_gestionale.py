"""Test automatici. Avvio: python -m unittest discover -s tests (dalla cartella gestionale-ospiti)."""

import base64
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from gestionale import copie, ross1000, tracciato  # noqa: E402
from gestionale.alloggiati_ws import (ClientAlloggiati, ErroreServizio, Esito, EsitoSchedine,  # noqa: E402
                                      SimulatoreAlloggiati)
from gestionale.app import create_app  # noqa: E402
from gestionale.config import Config  # noqa: E402
from gestionale.db import Archivio  # noqa: E402

# Codici di prova: NON sono codici reali del portale, tranne Italia (100000100).
ITALIA = "100000100"
COMUNE = "499000001"
STATO_ESTERO = "199000001"

IERI = (date.today() - timedelta(days=1)).isoformat()


def crea_tabelle(cartella: Path) -> None:
    cartella.mkdir(parents=True, exist_ok=True)
    righe = ["Codice;Descrizione;Provincia;DataFineVal", f"{ITALIA};ITALIA;ES;",
             f"{COMUNE};BORGO DI PROVA;RM;", f"{STATO_ESTERO};STATO DI PROVA;ES;"]
    righe += [f"4990{n:05d};COMUNE FITTIZIO {n};XX;" for n in range(2, 150)]
    (cartella / "Luoghi.csv").write_text("\r\n".join(righe), encoding="utf-8")
    (cartella / "Tipi_Documento.csv").write_text(
        "Codice;Descrizione\r\nIDENT;CARTA DI IDENTITA'\r\nPASOR;PASSAPORTO ORDINARIO", encoding="utf-8")


def ospite(**extra):
    base = {
        "id": 1, "tipo_alloggiato": "16", "cognome": "D'Amico", "nome": "José", "sesso": "M",
        "data_nascita": "1980-05-17", "stato_nascita": ITALIA, "comune_nascita": COMUNE,
        "provincia_nascita": "RM", "cittadinanza": ITALIA, "tipo_documento": "IDENT",
        "numero_documento": "ca 12345-ab", "luogo_rilascio": COMUNE,
        "stato_residenza": ITALIA, "comune_residenza": COMUNE,
    }
    base.update(extra)
    return base


class TestTracciato(unittest.TestCase):
    def test_riga_lunghezza_e_posizioni(self):
        s = {"data_arrivo": "2026-12-13", "giorni": 3}
        riga = tracciato.riga_schedina(s, ospite())
        self.assertEqual(len(riga), 168)
        self.assertEqual(riga[0:2], "16")
        self.assertEqual(riga[2:12], "13/12/2026")
        self.assertEqual(riga[12:14], "03")
        self.assertEqual(riga[14:64].rstrip(), "D'AMICO")
        self.assertEqual(riga[64:94].rstrip(), "JOSE")
        self.assertEqual(riga[94], "1")
        self.assertEqual(riga[95:105], "17/05/1980")
        self.assertEqual(riga[105:114], COMUNE)
        self.assertEqual(riga[114:116], "RM")
        self.assertEqual(riga[116:125], ITALIA)
        self.assertEqual(riga[125:134], ITALIA)
        self.assertEqual(riga[134:139], "IDENT")
        self.assertEqual(riga[139:159].rstrip(), "CA12345AB")
        self.assertEqual(riga[159:168], COMUNE)

    def test_familiare_senza_documento_e_nato_estero(self):
        s = {"data_arrivo": "2026-12-13", "giorni": 1}
        o = ospite(tipo_alloggiato="19", sesso="F", stato_nascita=STATO_ESTERO, comune_nascita=COMUNE)
        c = tracciato.leggi_riga(tracciato.riga_schedina(s, o))
        self.assertEqual(c["sesso"], "2")
        self.assertEqual(c["comune_nascita"], "")  # solo per nati in Italia
        self.assertEqual(c["provincia_nascita"], "")
        self.assertEqual(c["tipo_documento"] + c["numero_documento"] + c["luogo_rilascio"], "")

    def test_ordine_capo_prima_dei_familiari(self):
        lista = [ospite(id=1, tipo_alloggiato="19"), ospite(id=2, tipo_alloggiato="17"), ospite(id=3, tipo_alloggiato="19")]
        self.assertEqual([o["id"] for o in tracciato.ordina_ospiti(lista)], [2, 1, 3])

    def test_validazioni(self):
        s = {"data_arrivo": IERI, "giorni": 2}
        self.assertEqual(tracciato.valida_soggiorno(s, [ospite()]), [])
        self.assertTrue(tracciato.valida_soggiorno(s, [ospite(tipo_alloggiato="19")]))
        self.assertTrue(tracciato.valida_soggiorno({"data_arrivo": IERI, "giorni": 31}, [ospite()]))
        futuro = (date.today() + timedelta(days=2)).isoformat()
        self.assertTrue(tracciato.valida_soggiorno({"data_arrivo": futuro, "giorni": 1}, [ospite()]))
        self.assertEqual(tracciato.valida_ospite(ospite()), [])
        self.assertTrue(tracciato.valida_ospite(ospite(comune_nascita="")))
        self.assertTrue(tracciato.valida_ospite(ospite(numero_documento="")))
        self.assertEqual(tracciato.valida_ospite(ospite(tipo_alloggiato="19", numero_documento="")), [])


def risposta(operazione: str, interno: str) -> bytes:
    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope"><soap:Body>'
        f'<{operazione}Response xmlns="AlloggiatiService">{interno}</{operazione}Response>'
        "</soap:Body></soap:Envelope>"
    ).encode()


OK = "<esito>true</esito><ErroreCod/><ErroreDes/><ErroreDettaglio/>"


class PortaleFinto:
    """Trasporto finto che risponde come il portale e registra le richieste."""

    def __init__(self):
        self.richieste = []

    def __call__(self, url, operazione, corpo):
        self.richieste.append((operazione, corpo.decode()))
        if operazione == "GenerateToken":
            return risposta(operazione, "<GenerateTokenResult><issued>2026-12-14T10:00:00</issued>"
                                        "<expires>2099-01-01T10:00:00.1540692+01:00</expires><token>TOK</token>"
                                        f"</GenerateTokenResult><result>{OK}</result>")
        if operazione in ("Test", "Send"):
            n = corpo.decode().count("<all:string>")
            dettagli = f"<EsitoOperazioneServizio>{OK}</EsitoOperazioneServizio>" * (n - 1)
            dettagli += ("<EsitoOperazioneServizio><esito>false</esito><ErroreCod>12</ErroreCod>"
                         "<ErroreDes>SCHEDINA_CAMPO_NON_CORRETTO</ErroreDes>"
                         "<ErroreDettaglio>Data di Arrivo Errata</ErroreDettaglio></EsitoOperazioneServizio>")
            return risposta(operazione, f"<{operazione}Result>{OK}</{operazione}Result>"
                                        f"<result><SchedineValide>{n - 1}</SchedineValide><Dettaglio>{dettagli}</Dettaglio></result>")
        if operazione == "Ricevuta":
            pdf = base64.b64encode(b"%PDF-1.4 prova").decode()
            return risposta(operazione, f"<RicevutaResult>{OK}</RicevutaResult><PDF>{pdf}</PDF>")
        if operazione == "Authentication_Test":
            return risposta(operazione, f"<Authentication_TestResult>{OK}</Authentication_TestResult>")
        if operazione == "Tabella":
            return risposta(operazione, f"<TabellaResult>{OK}</TabellaResult><CSV>Codice;Descrizione\nIDENT;CARTA</CSV>")
        raise AssertionError(operazione)


class TestServizioWeb(unittest.TestCase):
    def test_token_invio_e_dettaglio(self):
        portale = PortaleFinto()
        client = ClientAlloggiati("UTENTE", "pass<&>", "KEY", trasporto=portale)
        esito = client.invia(["A" * 168, "B" * 168])
        self.assertTrue(esito.generale.esito)
        self.assertEqual(esito.valide, 1)
        self.assertEqual(len(esito.dettaglio), 2)
        self.assertFalse(esito.dettaglio[1].esito)
        self.assertIn("Data di Arrivo Errata", esito.dettaglio[1].testo())
        operazioni = [r[0] for r in portale.richieste]
        self.assertEqual(operazioni, ["GenerateToken", "Send"])
        self.assertIn("<all:Password>pass&lt;&amp;&gt;</all:Password>", portale.richieste[0][1])
        self.assertIn("<all:token>TOK</all:token>", portale.richieste[1][1])
        # il token viene riutilizzato finché è valido
        client.controlla(["A" * 168])
        self.assertEqual([r[0] for r in portale.richieste][-1], "Test")
        self.assertEqual([r[0] for r in portale.richieste].count("GenerateToken"), 1)
        self.assertNotIn("pass", repr(client))

    def test_ricevuta_e_tabella(self):
        client = ClientAlloggiati("U", "P", "K", trasporto=PortaleFinto())
        esito, pdf = client.ricevuta(date(2026, 12, 10))
        self.assertTrue(esito.esito)
        self.assertEqual(pdf, b"%PDF-1.4 prova")
        esito, csv = client.tabella("Tipi_Documento")
        self.assertIn("IDENT", csv)

    def test_errori(self):
        def fault(url, op, corpo):
            return (b'<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope"><soap:Body>'
                    b"<soap:Fault><soap:Reason><soap:Text>Server error</soap:Text></soap:Reason></soap:Fault>"
                    b"</soap:Body></soap:Envelope>")
        with self.assertRaises(ErroreServizio):
            ClientAlloggiati("U", "P", "K", trasporto=fault).autentica()

        def token_rifiutato(url, op, corpo):
            return risposta(op, "<GenerateTokenResult/><result><esito>false</esito><ErroreCod>5</ErroreCod>"
                                "<ErroreDes>WSKEY_NON_VALIDA</ErroreDes><ErroreDettaglio/></result>")
        with self.assertRaisesRegex(ErroreServizio, "WSKEY_NON_VALIDA"):
            ClientAlloggiati("U", "P", "K", trasporto=token_rifiutato).invia(["x"])
        with self.assertRaises(ValueError):
            ClientAlloggiati("U", "", "K")

    def test_simulatore(self):
        s = {"data_arrivo": "2026-12-13", "giorni": 1}
        esito = SimulatoreAlloggiati().invia([tracciato.riga_schedina(s, ospite()), "corta"])
        self.assertEqual(esito.valide, 1)
        self.assertFalse(esito.dettaglio[1].esito)


class TestRoss1000(unittest.TestCase):
    def test_movimenti(self):
        cfg = Config(ross_codice="RM000123", ross_camere_disponibili=5, ross_letti_disponibili=10)
        soggiorni = [{"id": 1, "data_arrivo": "2026-11-29", "giorni": 3, "camere": 1, "riferimento": "",
                      "canale_prenotazione": "Diretta web", "tipo_turismo": "Culturale", "mezzo_trasporto": "Auto"}]
        ospiti = {1: [ospite(id=7, tipo_alloggiato="17"),
                      ospite(id=8, tipo_alloggiato="19", stato_residenza=STATO_ESTERO, comune_residenza=COMUNE)]}
        xml, avvisi = ross1000.genera_xml(cfg, date(2026, 11, 28), date(2026, 12, 2), soggiorni, ospiti)
        radice = ET.fromstring(xml)
        self.assertEqual(radice.findtext("codice"), "RM000123")
        movimenti = {m.findtext("data"): m for m in radice.findall("movimento")}
        self.assertEqual(list(movimenti), ["20261128", "20261129", "20261130", "20261201", "20261202"])
        occupate = [m.findtext("struttura/camereoccupate") for m in movimenti.values()]
        self.assertEqual(occupate, ["0", "1", "1", "1", "0"])
        arrivi = movimenti["20261129"].findall("arrivi/arrivo")
        self.assertEqual(len(arrivi), 2)
        self.assertEqual(arrivi[0].findtext("idcapo"), "")
        self.assertEqual(arrivi[1].findtext("idcapo"), "VB00000007")
        self.assertEqual(arrivi[1].findtext("luogoresidenza"), "")  # residente all'estero
        self.assertEqual(arrivi[0].findtext("canaleprenotazione"), "Diretta web")
        partenze = movimenti["20261202"].findall("partenze/partenza")
        self.assertEqual([p.findtext("arrivo") for p in partenze], ["20261129", "20261129"])
        self.assertEqual(avvisi, [])

    def test_configurazione_mancante(self):
        with self.assertRaises(ross1000.ErroreRoss):
            ross1000.genera_xml(Config(), date(2026, 1, 1), date(2026, 1, 2), [], {})


class TestCopie(unittest.TestCase):
    def test_copia_locale_e_vps(self):
        with tempfile.TemporaryDirectory() as tmp:
            dati = Path(tmp)
            archivio = Archivio(dati / "ospiti.sqlite")
            archivio.crea_soggiorno({"data_arrivo": IERI, "giorni": 1})
            (dati / "ricevute" / "2026").mkdir(parents=True)
            (dati / "ricevute" / "2026" / "Ricevuta_20261210.pdf").write_bytes(b"pdf")
            zip_path = copie.crea_copia_locale(archivio, dati, da_conservare=2)
            with zipfile.ZipFile(zip_path) as z:
                self.assertIn("ospiti.sqlite", z.namelist())
                self.assertIn("ricevute/2026/Ricevuta_20261210.pdf", z.namelist())

            cfg = Config(vps_destinazione="backup@203.0.113.10:/srv/ospiti", vps_porta_ssh=2222,
                         vps_chiave_ssh="/chiavi/id_ed25519")
            chiamate = []

            class Risultato:
                returncode, stdout, stderr = 0, "", ""

            def esegui(cmd, **kw):
                chiamate.append(cmd)
                return Risultato()
            ok, _ = copie.copia_su_vps(cfg, zip_path, esegui=esegui)
            self.assertTrue(ok)
            self.assertEqual(chiamate[0][:4], ["scp", "-q", "-P", "2222"])
            self.assertIn("/chiavi/id_ed25519", chiamate[0])
            self.assertEqual(chiamate[0][-1], "backup@203.0.113.10:/srv/ospiti/")
            ok, msg = copie.copia_su_vps(Config(), zip_path, esegui=esegui)
            self.assertFalse(ok)


class ClientFinto:
    """Client per i test dell'interfaccia, in modalità reale."""

    def __init__(self):
        self.inviate = []

    def autentica(self):
        return Esito(True)

    def controlla(self, righe):
        return EsitoSchedine(Esito(True), len(righe), [Esito(True) for _ in righe])

    def invia(self, righe):
        self.inviate.extend(righe)
        return EsitoSchedine(Esito(True), len(righe), [Esito(True) for _ in righe])

    def ricevuta(self, giorno):
        return Esito(True), b"%PDF-1.4"

    def tabella(self, nome):
        return Esito(False, "50", "ERRORE"), ""


class TestApplicazione(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dati = Path(self.tmp.name)
        crea_tabelle(self.dati / "tabelle")

    def tearDown(self):
        self.tmp.cleanup()

    def app(self, **kw):
        cfg = Config(cartella_dati=self.dati, chiave_sessione="test", **kw)
        self.client_finto = ClientFinto()
        app = create_app(cfg, client=self.client_finto if cfg.reale else None)
        return app.test_client()

    def csrf(self, c):
        pagina = c.get("/soggiorni/nuovo").get_data(as_text=True)
        return re.search(r'name="csrf" value="([^"]+)"', pagina).group(1)

    def crea_soggiorno_con_famiglia(self, c, token):
        r = c.post("/soggiorni/nuovo", data={"csrf": token, "data_arrivo": IERI, "giorni": "2", "camere": "1",
                                             "riferimento": "Camera 1"})
        self.assertEqual(r.status_code, 302)
        sid = int(re.search(r"/soggiorni/(\d+)/", r.headers["Location"]).group(1))
        capo = {"csrf": token, "tipo_alloggiato": "17", "cognome": "Rossi", "nome": "Anna", "sesso": "F",
                "data_nascita": "1985-03-02", "stato_nascita": "ITALIA", "comune_nascita": f"BORGO DI PROVA (RM) · {COMUNE}",
                "cittadinanza": f"ITALIA · {ITALIA}", "tipo_documento": "IDENT", "numero_documento": "AB123",
                "luogo_rilascio": COMUNE, "stato_residenza": "ITALIA", "comune_residenza": COMUNE, "poi": "altro"}
        r = c.post(f"/soggiorni/{sid}/ospiti/nuovo", data=capo)
        self.assertEqual(r.status_code, 302, r.get_data(as_text=True))
        figlio = dict(capo, tipo_alloggiato="19", nome="Luca", sesso="M", data_nascita="2015-07-09",
                      numero_documento="", tipo_documento="", poi="soggiorno")
        r = c.post(f"/soggiorni/{sid}/ospiti/nuovo", data=figlio)
        self.assertEqual(r.status_code, 302, r.get_data(as_text=True))
        return sid

    def test_flusso_modalita_prova(self):
        c = self.app()
        token = self.csrf(c)
        sid = self.crea_soggiorno_con_famiglia(c, token)
        pagina = c.get(f"/soggiorni/{sid}").get_data(as_text=True)
        self.assertIn("ROSSI ANNA", pagina)
        self.assertNotIn("Da sistemare", pagina)
        c.post(f"/soggiorni/{sid}/controlla", data={"csrf": token})
        r = c.post(f"/soggiorni/{sid}/invia", data={"csrf": token, "conferma": "si"}, follow_redirects=True)
        testo = r.get_data(as_text=True)
        self.assertIn("nessun dato inviato alla Questura", testo)
        self.assertIn("Provato (modalità prova)", testo)
        self.assertTrue(list((self.dati / "invii").rglob("*_invio_prova.txt")))
        # in prova gli ospiti restano modificabili
        self.assertIn("Modifica", testo)

    def test_flusso_modalita_reale(self):
        c = self.app(modalita="reale", ross_codice="RM1", ross_camere_disponibili=4, ross_letti_disponibili=8)
        token = self.csrf(c)
        sid = self.crea_soggiorno_con_famiglia(c, token)
        r = c.post(f"/soggiorni/{sid}/invia", data={"csrf": token}, follow_redirects=True)
        self.assertIn("Conferma l&#39;invio", r.get_data(as_text=True))
        self.assertEqual(self.client_finto.inviate, [])
        r = c.post(f"/soggiorni/{sid}/invia", data={"csrf": token, "conferma": "si"}, follow_redirects=True)
        testo = r.get_data(as_text=True)
        self.assertIn("2 schedine acquisite su 2", testo)
        self.assertEqual(len(self.client_finto.inviate), 2)
        self.assertEqual(self.client_finto.inviate[0][0:2], "17")  # il capo famiglia va per primo
        self.assertEqual(self.client_finto.inviate[1][0:2], "19")
        # dopo l'invio non si modifica e non si reinvia
        oid = 1  # primo ospite inserito
        r = c.get(f"/ospiti/{oid}/modifica", follow_redirects=True)
        self.assertIn("già stata acquisita", r.get_data(as_text=True))
        c.post(f"/soggiorni/{sid}/invia", data={"csrf": token, "conferma": "si"})
        self.assertEqual(len(self.client_finto.inviate), 2)

        r = c.post("/ricevute", data={"csrf": token, "data": IERI}, follow_redirects=True)
        self.assertIn("salvata", r.get_data(as_text=True))
        self.assertTrue(list((self.dati / "ricevute").rglob("*.pdf")))

        r = c.post("/istat", data={"csrf": token, "inizio": IERI, "fine": date.today().isoformat()}, follow_redirects=True)
        self.assertIn("creato con 1 soggiorni", r.get_data(as_text=True))
        xml_files = list((self.dati / "ross1000").glob("*.xml"))
        self.assertEqual(len(xml_files), 1)
        ET.parse(xml_files[0])

        r = c.post("/copie", data={"csrf": token, "azione": "crea"}, follow_redirects=True)
        self.assertIn("Copia locale creata", r.get_data(as_text=True))

    def test_sicurezza(self):
        c = self.app()
        r = c.post("/soggiorni/nuovo", data={"data_arrivo": IERI, "giorni": "1"})
        self.assertEqual(r.status_code, 400)  # senza token CSRF
        self.assertIn("noindex", c.get("/").headers["X-Robots-Tag"])
        r = c.get("/api/luoghi?tipo=comuni&q=borgo")
        self.assertEqual(r.get_json(), [f"BORGO DI PROVA (RM) · {COMUNE}"])

    def accedi(self, c, nome, password):
        pagina = c.get("/accesso").get_data(as_text=True)
        token = re.search(r'name="csrf" value="([^"]+)"', pagina).group(1)
        return token, c.post("/accesso?poi=/ricevute", data={"csrf": token, "utente": nome, "password": password})

    def test_utenti_e_ruoli(self):
        from werkzeug.security import generate_password_hash
        utenti = {"giorgio": ("amministratore", generate_password_hash("password-di-giorgio")),
                  "francesco": ("operatore", generate_password_hash("password-di-francesco"))}
        c = self.app(utenti=utenti, dietro_proxy_https=True)
        self.assertEqual(c.get("/").status_code, 302)
        _, r = self.accedi(c, "francesco", "sbagliata")
        self.assertIn("non corretti", r.get_data(as_text=True))
        _, r = self.accedi(c, "Francesco", "password-di-francesco")
        self.assertEqual(r.headers["Location"], "/ricevute")
        self.assertIn("Secure", r.headers["Set-Cookie"])
        token = self.csrf(c)  # dopo l'accesso la sessione viene rinnovata
        # l'operatore inserisce gli ospiti ma non vede copie, tabelle e impostazioni
        pagina = c.get("/").get_data(as_text=True)
        self.assertIn("Esci (Francesco)", pagina)
        self.assertNotIn("Impostazioni", pagina)
        for percorso in ("/copie", "/tabelle", "/impostazioni"):
            self.assertEqual(c.get(percorso).status_code, 403, percorso)
        sid = self.crea_soggiorno_con_famiglia(c, token)
        self.assertIn("Inserito da Francesco", c.get(f"/soggiorni/{sid}").get_data(as_text=True))
        c.post(f"/soggiorni/{sid}/controlla", data={"csrf": token})
        self.assertIn("<td>Francesco</td>", c.get(f"/soggiorni/{sid}").get_data(as_text=True))

        c2 = self.app(utenti=utenti)
        self.accedi(c2, "giorgio", "password-di-giorgio")
        self.assertEqual(c2.get("/copie").status_code, 200)

    def test_blocco_dopo_troppi_tentativi(self):
        from werkzeug.security import generate_password_hash
        c = self.app(utenti={"giorgio": ("amministratore", generate_password_hash("password-di-giorgio"))})
        for _ in range(5):
            self.accedi(c, "giorgio", "sbagliata")
        _, r = self.accedi(c, "giorgio", "password-di-giorgio")
        self.assertEqual(r.status_code, 429)

    def test_aggiornamento_archivio_esistente(self):
        import sqlite3
        vecchio = self.dati / "vecchio.sqlite"
        con = sqlite3.connect(vecchio)
        con.executescript("CREATE TABLE ospiti (id INTEGER PRIMARY KEY, soggiorno_id INTEGER);"
                          "CREATE TABLE soggiorni (id INTEGER PRIMARY KEY);"
                          "CREATE TABLE invii (id INTEGER PRIMARY KEY);")
        con.close()
        Archivio(vecchio)
        con = sqlite3.connect(vecchio)
        colonne = {r[1] for r in con.execute("PRAGMA table_info(ospiti)")}
        con.close()
        self.assertTrue({"creato_da", "modificato_da"} <= colonne)


if __name__ == "__main__":
    unittest.main()
