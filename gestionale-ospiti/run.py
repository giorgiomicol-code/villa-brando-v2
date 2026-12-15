"""Avvio del gestionale ospiti.

    python run.py                         avvia il programma (http://127.0.0.1:5050)
    python run.py --crea-utente NOME RUOLO crea la riga per un utente (ruolo: amministratore o operatore)
                                          con --scrivi la salva direttamente in config.ini
                                          con --genera crea una password casuale e la mostra una volta
    python run.py --copia                 crea una copia di sicurezza (usato ogni notte sul server)
"""

import getpass
import logging
import os
import re
import secrets
import sys
from pathlib import Path
import webbrowser

from werkzeug.security import generate_password_hash

from gestionale.config import CARTELLA_PROGRAMMA, RUOLI, carica_config


def scrivi_utente(riga: str, nome: str) -> Path:
    """Inserisce o sostituisce l'utente nella sezione [utenti] di config.ini, senza toccare il resto."""
    percorso = Path(os.environ.get("GESTIONALE_CONFIG") or CARTELLA_PROGRAMMA / "config.ini")
    righe = percorso.read_text(encoding="utf-8").splitlines() if percorso.exists() else []
    risultato, sezione, inserita = [], "", False
    for r in righe:
        intestazione = re.fullmatch(r"\s*\[([^\]]+)\]\s*", r)
        if intestazione:
            sezione = intestazione.group(1).strip().lower()
            risultato.append(r)
            if sezione == "utenti":
                risultato.append(riga)
                inserita = True
            continue
        if sezione == "utenti" and re.match(rf"\s*{re.escape(nome)}\s*=", r, re.IGNORECASE):
            continue  # vecchia password dello stesso utente
        risultato.append(r)
    if not inserita:
        risultato += ["", "[utenti]", riga]
    percorso.write_text("\n".join(risultato) + "\n", encoding="utf-8")
    try:
        os.chmod(percorso, 0o640)
    except OSError:
        pass
    return percorso


def crea_utente(argomenti: list[str]) -> int:
    scrivi = "--scrivi" in argomenti
    genera = "--genera" in argomenti
    argomenti = [a for a in argomenti if not a.startswith("--")]
    if len(argomenti) != 2 or argomenti[1] not in RUOLI or not argomenti[0].isalnum():
        print("Uso: python run.py --crea-utente NOME RUOLO")
        print("     NOME solo lettere e numeri (es. giorgio), RUOLO = amministratore oppure operatore")
        return 1
    nome, ruolo = argomenti[0].lower(), argomenti[1]
    if genera:
        alfabeto = "abcdefghjkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        password = "-".join("".join(secrets.choice(alfabeto) for _ in range(5)) for _ in range(4))
    else:
        password = getpass.getpass(f"Password per {nome} (almeno 12 caratteri): ")
        if len(password) < 12:
            print("Password troppo corta: usa almeno 12 caratteri.")
            return 1
        if password != getpass.getpass("Ripeti la password: "):
            print("Le password non coincidono.")
            return 1
    riga = f"{nome} = {ruolo}:{generate_password_hash(password)}"
    if genera:
        print(f"Password di {nome}: {password}")
        print("Annotala adesso: non verrà più mostrata.")
    if scrivi:
        print(f"Utente {nome} ({ruolo}) salvato in {scrivi_utente(riga, nome)}. Riavvia il programma.")
    else:
        print("\nCopia questa riga nella sezione [utenti] di config.ini, poi riavvia il programma:\n")
        print(riga)
    return 0


def copia() -> int:
    from gestionale import copie
    from gestionale.db import Archivio

    cfg = carica_config()
    archivio = Archivio(cfg.cartella_dati / "ospiti.sqlite")
    file = copie.crea_copia_locale(archivio, cfg.cartella_dati, cfg.copie_locali_da_conservare)
    print(f"Copia creata: {file}")
    if cfg.vps_configurato:
        riuscito, messaggio = copie.copia_su_vps(cfg, file)
        print(messaggio)
        return 0 if riuscito else 1
    return 0


def main() -> int:
    if "--crea-utente" in sys.argv:
        return crea_utente(sys.argv[sys.argv.index("--crea-utente") + 1:])
    if "--copia" in sys.argv:
        return copia()

    from gestionale.app import create_app

    cfg = carica_config()
    in_rete = cfg.host not in ("127.0.0.1", "localhost") or cfg.dietro_proxy_https
    if in_rete and not cfg.accesso_protetto:
        print("Il programma è raggiungibile da Internet: prima crea almeno un utente.")
        print("Esegui: python run.py --crea-utente giorgio amministratore")
        return 1
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app = create_app(cfg)
    indirizzo = f"http://{cfg.host}:{cfg.porta}"
    print(f"Gestionale ospiti avviato su {indirizzo} (modalità {cfg.modalita}). Premi Ctrl+C per chiudere.")
    if "--senza-browser" not in sys.argv and not in_rete:
        webbrowser.open(indirizzo)
    try:
        from waitress import serve  # consigliato, usato sul server
        serve(app, host=cfg.host, port=cfg.porta, threads=4)
    except ImportError:
        app.run(host=cfg.host, port=cfg.porta, debug=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
