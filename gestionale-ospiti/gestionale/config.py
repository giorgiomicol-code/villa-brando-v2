"""Lettura della configurazione.

La configurazione sta in `config.ini` (mai nel repository: vedi `config.example.ini`).
Le credenziali di Alloggiati Web possono arrivare anche da variabili d'ambiente,
che hanno la precedenza sul file:

    ALLOGGIATI_UTENTE, ALLOGGIATI_PASSWORD, ALLOGGIATI_WSKEY
"""

from __future__ import annotations

import configparser
import os
from dataclasses import dataclass, field
from pathlib import Path

CARTELLA_PROGRAMMA = Path(__file__).resolve().parent.parent
RUOLI = ("amministratore", "operatore")


@dataclass
class Config:
    modalita: str = "prova"  # "prova" (simulazione) oppure "reale"
    cartella_dati: Path = CARTELLA_PROGRAMMA / "dati"
    host: str = "127.0.0.1"
    porta: int = 5050
    chiave_sessione: str = ""
    password_accesso_hash: str = ""
    # nome utente -> (ruolo, impronta password). Ruoli: amministratore, operatore
    utenti: dict[str, tuple[str, str]] = field(default_factory=dict)
    dietro_proxy_https: bool = False

    alloggiati_utente: str = ""
    alloggiati_password: str = ""
    alloggiati_wskey: str = ""
    alloggiati_url: str = "https://alloggiatiweb.poliziadistato.it/service/service.asmx"

    struttura_nome: str = ""
    ross_codice: str = ""
    ross_camere_disponibili: int | None = None
    ross_letti_disponibili: int | None = None

    vps_destinazione: str = ""
    vps_porta_ssh: int = 22
    vps_chiave_ssh: str = ""
    vps_copia_automatica: bool = False
    copie_locali_da_conservare: int = 60

    percorso_file: Path | None = None
    avvisi: list[str] = field(default_factory=list)

    @property
    def accesso_protetto(self) -> bool:
        return bool(self.utenti)

    @property
    def reale(self) -> bool:
        return self.modalita == "reale"

    @property
    def credenziali_complete(self) -> bool:
        return bool(self.alloggiati_utente and self.alloggiati_password and self.alloggiati_wskey)

    @property
    def vps_configurato(self) -> bool:
        return bool(self.vps_destinazione)


def _intero(valore: str) -> int | None:
    valore = (valore or "").strip()
    return int(valore) if valore.isdigit() else None


def carica_config(percorso: str | os.PathLike | None = None) -> Config:
    percorso = Path(percorso or os.environ.get("GESTIONALE_CONFIG") or CARTELLA_PROGRAMMA / "config.ini")
    cfg = Config()
    ini = configparser.ConfigParser(interpolation=None)
    if percorso.exists():
        ini.read(percorso, encoding="utf-8")
        cfg.percorso_file = percorso
    else:
        cfg.avvisi.append(
            f"File di configurazione non trovato ({percorso.name}): uso i valori predefiniti in modalità prova."
        )

    g = ini["generale"] if ini.has_section("generale") else {}
    a = ini["alloggiati"] if ini.has_section("alloggiati") else {}
    s = ini["struttura"] if ini.has_section("struttura") else {}
    v = ini["vps"] if ini.has_section("vps") else {}

    modalita = (g.get("modalita", "prova") or "prova").strip().lower()
    cfg.modalita = "reale" if modalita == "reale" else "prova"
    cartella = (g.get("cartella_dati", "") or "").strip()
    if cartella:
        p = Path(cartella).expanduser()
        cfg.cartella_dati = p if p.is_absolute() else CARTELLA_PROGRAMMA / p
    cfg.host = (g.get("host", cfg.host) or cfg.host).strip()
    cfg.porta = _intero(g.get("porta", "")) or cfg.porta
    cfg.chiave_sessione = (os.environ.get("GESTIONALE_CHIAVE_SESSIONE") or g.get("chiave_sessione", "") or "").strip()
    cfg.password_accesso_hash = (g.get("password_accesso_hash", "") or "").strip()
    cfg.dietro_proxy_https = (g.get("dietro_proxy_https", "no") or "no").strip().lower() in ("si", "sì", "yes", "true", "1")
    if ini.has_section("utenti"):
        for nome, valore in ini["utenti"].items():
            ruolo, _, impronta = (valore or "").strip().partition(":")
            ruolo = ruolo.strip().lower()
            if ruolo in RUOLI and impronta.strip():
                cfg.utenti[nome.strip().lower()] = (ruolo, impronta.strip())
            else:
                cfg.avvisi.append(f"Utente {nome!r} ignorato: formato atteso  nome = ruolo:impronta  (vedi README).")
    if cfg.password_accesso_hash and "amministratore" not in cfg.utenti:
        cfg.utenti["amministratore"] = ("amministratore", cfg.password_accesso_hash)

    cfg.alloggiati_utente = (os.environ.get("ALLOGGIATI_UTENTE") or a.get("utente", "") or "").strip()
    cfg.alloggiati_password = (os.environ.get("ALLOGGIATI_PASSWORD") or a.get("password", "") or "").strip()
    cfg.alloggiati_wskey = (os.environ.get("ALLOGGIATI_WSKEY") or a.get("wskey", "") or "").strip()
    cfg.alloggiati_url = (a.get("url", "") or cfg.alloggiati_url).strip()

    cfg.struttura_nome = (s.get("nome", "") or "").strip()
    cfg.ross_codice = (s.get("codice_ross1000", "") or "").strip()
    cfg.ross_camere_disponibili = _intero(s.get("camere_disponibili", ""))
    cfg.ross_letti_disponibili = _intero(s.get("letti_disponibili", ""))

    cfg.vps_destinazione = (v.get("destinazione", "") or "").strip()
    cfg.vps_porta_ssh = _intero(v.get("porta_ssh", "")) or 22
    cfg.vps_chiave_ssh = (v.get("chiave_ssh", "") or "").strip()
    cfg.vps_copia_automatica = (v.get("copia_automatica", "no") or "no").strip().lower() in ("si", "sì", "yes", "true", "1")
    cfg.copie_locali_da_conservare = _intero(v.get("copie_locali_da_conservare", "")) or 60

    if cfg.reale and not cfg.credenziali_complete:
        cfg.avvisi.append(
            "Modalità reale attiva ma credenziali Alloggiati Web incomplete: "
            "compila utente, password e WSKey in config.ini o nelle variabili d'ambiente."
        )
    if (cfg.host not in ("127.0.0.1", "localhost") or cfg.dietro_proxy_https) and not cfg.utenti:
        cfg.avvisi.append(
            "Il programma è raggiungibile dalla rete ma non ha utenti con password: "
            "crea gli utenti con  python run.py --crea-utente  (vedi README)."
        )
    return cfg
