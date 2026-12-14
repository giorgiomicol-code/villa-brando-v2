"""Tabelle di riferimento di Alloggiati Web (Luoghi, Tipi_Documento, Tipi_Alloggiato).

Le tabelle complete si scaricano dal portale con il pulsante "Aggiorna tabelle"
(metodo Tabella del servizio web) e vengono salvate in `dati/tabelle/*.csv`.
In alternativa si possono copiare a mano i CSV scaricati dal portale nella stessa cartella.

Formato (separatore ';'):
  Luoghi.csv          Codice;Descrizione;Provincia;DataFineVal   (gli stati hanno Provincia = ES)
  Tipi_Documento.csv  Codice;Descrizione
  Tipi_Alloggiato.csv Codice;Descrizione
"""

from __future__ import annotations

import csv
import io
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .tracciato import ITALIA, TIPI_ALLOGGIATO

# Valori minimi usati finché le tabelle complete non sono state scaricate.
DOCUMENTI_PRINCIPALI = {
    "IDENT": "CARTA DI IDENTITA'",
    "IDELE": "CARTA IDENTITA' ELETTRONICA",
    "PASOR": "PASSAPORTO ORDINARIO",
    "PATEN": "PATENTE DI GUIDA",
}


@dataclass(frozen=True)
class Luogo:
    codice: str
    descrizione: str
    provincia: str
    attivo: bool

    @property
    def stato_estero(self) -> bool:
        return self.provincia == "ES"

    def etichetta(self) -> str:
        if self.stato_estero:
            return f"{self.descrizione} · {self.codice}"
        return f"{self.descrizione} ({self.provincia}) · {self.codice}"


def _piega(testo: str) -> str:
    testo = unicodedata.normalize("NFKD", testo or "")
    return "".join(c for c in testo if not unicodedata.combining(c)).upper().strip()


def _leggi_csv(testo: str) -> list[dict]:
    testo = testo.lstrip("﻿")
    return [
        {(k or "").strip(): (v or "").strip() for k, v in riga.items()}
        for riga in csv.DictReader(io.StringIO(testo), delimiter=";")
    ]


class Tabelle:
    def __init__(self, cartella: Path):
        self.cartella = Path(cartella)
        self.cartella.mkdir(parents=True, exist_ok=True)
        self.ricarica()

    # ---- caricamento ------------------------------------------------------

    def _testo(self, nome: str) -> str | None:
        percorso = self.cartella / f"{nome}.csv"
        if not percorso.exists():
            return None
        grezzo = percorso.read_bytes()
        for codifica in ("utf-8-sig", "cp1252", "latin-1"):
            try:
                return grezzo.decode(codifica)
            except UnicodeDecodeError:
                continue
        return None

    def ricarica(self) -> None:
        # Italia è sempre disponibile, anche prima di scaricare la tabella completa.
        self._luoghi: dict[str, Luogo] = {ITALIA: Luogo(ITALIA, "ITALIA", "ES", True)}
        testo = self._testo("Luoghi")
        if testo:
            for r in _leggi_csv(testo):
                codice = r.get("Codice", "")
                if re.fullmatch(r"\d{9}", codice):
                    self._luoghi[codice] = Luogo(
                        codice, r.get("Descrizione", "").upper(), r.get("Provincia", "").upper(),
                        not r.get("DataFineVal", ""),
                    )
        self._documenti = dict(DOCUMENTI_PRINCIPALI)
        testo = self._testo("Tipi_Documento")
        if testo:
            self._documenti = {r["Codice"]: r.get("Descrizione", "") for r in _leggi_csv(testo) if r.get("Codice")}
        self._tipi = dict((k, v.upper()) for k, v in TIPI_ALLOGGIATO.items())

    def salva(self, nome: str, contenuto: str) -> int:
        """Salva il CSV scaricato e restituisce il numero di righe di dati."""
        righe = _leggi_csv(contenuto)
        if not righe or "Codice" not in righe[0]:
            raise ValueError(f"Contenuto inatteso per la tabella {nome}.")
        (self.cartella / f"{nome}.csv").write_text(contenuto.lstrip("﻿"), encoding="utf-8")
        self.ricarica()
        return len(righe)

    # ---- consultazione ----------------------------------------------------

    @property
    def disponibili(self) -> bool:
        """True se la tabella completa dei luoghi è stata caricata."""
        return len(self._luoghi) > 100

    def stato_tabelle(self) -> dict[str, int]:
        return {
            "Luoghi": len(self._luoghi),
            "Tipi_Documento": len(self._documenti),
            "Tipi_Alloggiato": len(self._tipi),
        }

    def luogo(self, codice: str) -> Luogo | None:
        return self._luoghi.get(codice or "")

    def stato(self, codice: str) -> Luogo | None:
        luogo = self.luogo(codice)
        return luogo if luogo and luogo.stato_estero else None

    def documento(self, codice: str) -> str | None:
        return self._documenti.get(codice or "")

    def documenti(self) -> list[tuple[str, str]]:
        principali = [(k, self._documenti[k]) for k in DOCUMENTI_PRINCIPALI if k in self._documenti]
        altri = sorted(((k, v) for k, v in self._documenti.items() if k not in DOCUMENTI_PRINCIPALI), key=lambda x: x[1])
        return principali + altri

    def cerca(self, testo: str, tipo: str = "tutti", limite: int = 15) -> list[Luogo]:
        """tipo: 'stati', 'comuni' (solo italiani) o 'tutti'. Solo luoghi ancora validi."""
        chiave = _piega(testo)
        if len(chiave) < 2:
            return []
        risultati = []
        for luogo in self._luoghi.values():
            if not luogo.attivo:
                continue
            if tipo == "stati" and not luogo.stato_estero:
                continue
            if tipo == "comuni" and luogo.stato_estero:
                continue
            if luogo.codice == chiave or _piega(luogo.descrizione).startswith(chiave):
                risultati.append(luogo)
        risultati.sort(key=lambda l: (l.descrizione != chiave, l.codice != ITALIA, l.descrizione))
        return risultati[:limite]

    def risolvi(self, valore: str, tipo: str = "tutti") -> str:
        """Codice di 9 cifre dal campo del modulo; accetta anche il solo nome esatto (es. "Italia")."""
        codice = codice_da_campo(valore)
        if codice or not (valore or "").strip():
            return codice
        chiave = _piega(valore)
        esatti = [l for l in self.cerca(valore, tipo, limite=50) if _piega(l.descrizione) == chiave]
        return esatti[0].codice if len(esatti) == 1 else ""

    def etichetta(self, codice: str) -> str:
        luogo = self.luogo(codice)
        return luogo.etichetta() if luogo else (codice or "")


def codice_da_campo(valore: str) -> str:
    """Estrae il codice di 9 cifre da un campo del modulo (es. 'ROMA (RM) · 412058091')."""
    trovati = re.findall(r"\d{9}", valore or "")
    return trovati[-1] if trovati else ""
