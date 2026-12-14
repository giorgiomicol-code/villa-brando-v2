"""Copie di sicurezza: copia locale (zip) e copia sul server VPS tramite SSH (scp).

La copia sul VPS usa il comando `scp`, presente su macOS, Linux e Windows 10/11 (OpenSSH).
L'accesso al VPS avviene con una chiave SSH: nessuna password viene salvata nel programma.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

SOTTOCARTELLE = ("invii", "ricevute", "ross1000", "tabelle")


def crea_copia_locale(archivio, cartella_dati: Path, da_conservare: int = 60) -> Path:
    """Crea `dati/copie/copia_AAAAMMGG_HHMMSS.zip` con database, invii, ricevute ed export ISTAT."""
    cartella_copie = cartella_dati / "copie"
    cartella_copie.mkdir(parents=True, exist_ok=True)
    nome = f"copia_{datetime.now():%Y%m%d_%H%M%S}.zip"
    destinazione = cartella_copie / nome
    with tempfile.TemporaryDirectory() as tmp:
        db_copia = Path(tmp) / "ospiti.sqlite"
        archivio.copia_coerente(db_copia)
        with zipfile.ZipFile(destinazione, "w", compression=zipfile.ZIP_DEFLATED) as z:
            z.write(db_copia, "ospiti.sqlite")
            for sotto in SOTTOCARTELLE:
                base = cartella_dati / sotto
                if base.exists():
                    for f in sorted(base.rglob("*")):
                        if f.is_file():
                            z.write(f, f.relative_to(cartella_dati).as_posix())
    _pulisci_vecchie(cartella_copie, da_conservare)
    return destinazione


def _pulisci_vecchie(cartella: Path, da_conservare: int) -> None:
    copie = sorted(cartella.glob("copia_*.zip"))
    for vecchia in copie[:-da_conservare] if da_conservare > 0 else []:
        vecchia.unlink(missing_ok=True)


def elenco_copie(cartella_dati: Path) -> list[dict]:
    cartella = cartella_dati / "copie"
    if not cartella.exists():
        return []
    return [
        {"nome": f.name, "dimensione_kb": max(1, f.stat().st_size // 1024),
         "data": datetime.fromtimestamp(f.stat().st_mtime).strftime("%d/%m/%Y %H:%M")}
        for f in sorted(cartella.glob("copia_*.zip"), reverse=True)
    ]


def comando_scp(cfg, file: Path) -> list[str]:
    comando = [
        "scp", "-q", "-P", str(cfg.vps_porta_ssh),
        "-o", "BatchMode=yes", "-o", "ConnectTimeout=20",
    ]
    if cfg.vps_chiave_ssh:
        comando += ["-i", str(Path(cfg.vps_chiave_ssh).expanduser())]
    destinazione = cfg.vps_destinazione.rstrip("/") + "/"
    return comando + [str(file), destinazione]


def copia_su_vps(cfg, file: Path, esegui=subprocess.run) -> tuple[bool, str]:
    """Invia il file zip al VPS. Restituisce (riuscito, messaggio)."""
    if not cfg.vps_configurato:
        return False, "Server VPS non configurato (sezione [vps] di config.ini)."
    if esegui is subprocess.run and shutil.which("scp") is None:
        return False, "Comando scp non trovato su questo computer: installa OpenSSH."
    try:
        risultato = esegui(comando_scp(cfg, file), capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return False, "Copia sul VPS interrotta: il server non ha risposto entro 5 minuti."
    except OSError as e:
        return False, f"Copia sul VPS non riuscita: {e}"
    if risultato.returncode != 0:
        dettaglio = (risultato.stderr or risultato.stdout or "").strip().splitlines()
        return False, "Copia sul VPS non riuscita: " + (dettaglio[-1] if dettaglio else f"codice {risultato.returncode}")
    return True, f"Copia {file.name} salvata sul VPS."
