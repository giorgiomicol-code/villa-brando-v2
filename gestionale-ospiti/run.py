"""Avvio del gestionale ospiti.

    python run.py                  avvia il programma (http://127.0.0.1:5050)
    python run.py --crea-password  genera l'impronta della password di accesso per config.ini
"""

import getpass
import sys
import webbrowser

from werkzeug.security import generate_password_hash

from gestionale.app import create_app
from gestionale.config import carica_config


def main() -> int:
    if "--crea-password" in sys.argv:
        password = getpass.getpass("Nuova password di accesso: ")
        if len(password) < 10:
            print("Usa almeno 10 caratteri.")
            return 1
        if password != getpass.getpass("Ripeti la password: "):
            print("Le password non coincidono.")
            return 1
        print("\nCopia questa riga nella sezione [generale] di config.ini:\n")
        print(f"password_accesso_hash = {generate_password_hash(password)}")
        return 0

    cfg = carica_config()
    if cfg.host not in ("127.0.0.1", "localhost") and not cfg.password_accesso_hash:
        print("Per rendere il programma raggiungibile dalla rete serve una password di accesso.")
        print("Esegui: python run.py --crea-password")
        return 1
    app = create_app(cfg)
    indirizzo = f"http://{cfg.host}:{cfg.porta}"
    print(f"Gestionale ospiti avviato su {indirizzo} (modalità {cfg.modalita}). Premi Ctrl+C per chiudere.")
    if "--senza-browser" not in sys.argv and cfg.host in ("127.0.0.1", "localhost"):
        webbrowser.open(indirizzo)
    try:
        from waitress import serve  # facoltativo, consigliato sul VPS
        serve(app, host=cfg.host, port=cfg.porta)
    except ImportError:
        app.run(host=cfg.host, port=cfg.porta, debug=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
