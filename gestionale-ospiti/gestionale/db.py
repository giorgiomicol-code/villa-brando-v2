"""Archivio locale (SQLite) di soggiorni, ospiti, invii e ricevute.

Il file del database vive nella cartella dati (predefinita: `dati/ospiti.sqlite`),
che non va mai inserita nel repository.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS soggiorni (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data_arrivo TEXT NOT NULL,              -- AAAA-MM-GG
    giorni INTEGER NOT NULL,                -- notti di permanenza (1-30)
    riferimento TEXT NOT NULL DEFAULT '',   -- es. camera o nome prenotazione
    camere INTEGER NOT NULL DEFAULT 1,      -- camere occupate (per ISTAT)
    canale_prenotazione TEXT NOT NULL DEFAULT 'Non specificato',
    tipo_turismo TEXT NOT NULL DEFAULT 'Non specificato',
    mezzo_trasporto TEXT NOT NULL DEFAULT 'Non specificato',
    note TEXT NOT NULL DEFAULT '',
    stato TEXT NOT NULL DEFAULT 'bozza',    -- bozza | controllato | inviato | inviato_parziale
    inviato_il TEXT,
    creato_il TEXT NOT NULL,
    aggiornato_il TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ospiti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    soggiorno_id INTEGER NOT NULL REFERENCES soggiorni(id) ON DELETE CASCADE,
    tipo_alloggiato TEXT NOT NULL,          -- 16..20
    cognome TEXT NOT NULL,
    nome TEXT NOT NULL,
    sesso TEXT NOT NULL,                    -- M | F
    data_nascita TEXT NOT NULL,             -- AAAA-MM-GG
    stato_nascita TEXT NOT NULL,            -- codice tabella Luoghi (stati)
    comune_nascita TEXT NOT NULL DEFAULT '',
    provincia_nascita TEXT NOT NULL DEFAULT '',
    cittadinanza TEXT NOT NULL,
    tipo_documento TEXT NOT NULL DEFAULT '',
    numero_documento TEXT NOT NULL DEFAULT '',
    luogo_rilascio TEXT NOT NULL DEFAULT '',
    stato_residenza TEXT NOT NULL DEFAULT '',
    comune_residenza TEXT NOT NULL DEFAULT '',
    esito TEXT NOT NULL DEFAULT '',         -- ultimo esito dal portale
    inviata INTEGER NOT NULL DEFAULT 0,
    creato_il TEXT NOT NULL,
    aggiornato_il TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS invii (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    soggiorno_id INTEGER REFERENCES soggiorni(id) ON DELETE SET NULL,
    operazione TEXT NOT NULL,               -- controllo | invio
    modalita TEXT NOT NULL,                 -- prova | reale
    eseguito_il TEXT NOT NULL,
    schedine INTEGER NOT NULL,
    valide INTEGER NOT NULL,
    esito_generale TEXT NOT NULL,
    file_tracciato TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS ricevute (
    data TEXT PRIMARY KEY,                  -- AAAA-MM-GG
    file TEXT NOT NULL,
    scaricata_il TEXT NOT NULL
);
"""


def adesso() -> str:
    return datetime.now().isoformat(timespec="seconds")


class Archivio:
    def __init__(self, percorso: Path):
        self.percorso = Path(percorso)
        self.percorso.parent.mkdir(parents=True, exist_ok=True)
        with self._connessione() as con:
            con.executescript(SCHEMA)
            self._aggiorna_schema(con)

    @staticmethod
    def _aggiorna_schema(con) -> None:
        """Aggiunge le colonne introdotte dopo la prima versione (archivi già esistenti)."""
        nuove = {
            "soggiorni": [("creato_da", "TEXT NOT NULL DEFAULT ''")],
            "ospiti": [("creato_da", "TEXT NOT NULL DEFAULT ''"), ("modificato_da", "TEXT NOT NULL DEFAULT ''")],
            "invii": [("utente", "TEXT NOT NULL DEFAULT ''")],
        }
        for tabella, colonne in nuove.items():
            esistenti = {r["name"] for r in con.execute(f"PRAGMA table_info({tabella})")}
            for nome, tipo in colonne:
                if nome not in esistenti:
                    con.execute(f"ALTER TABLE {tabella} ADD COLUMN {nome} {tipo}")

    @contextmanager
    def _connessione(self):
        """Connessione con commit automatico (o rollback in caso di errore) e chiusura."""
        con = sqlite3.connect(self.percorso)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            with con:
                yield con
        finally:
            con.close()

    # ---- soggiorni -------------------------------------------------------

    CAMPI_SOGGIORNO = (
        "data_arrivo", "giorni", "riferimento", "camere",
        "canale_prenotazione", "tipo_turismo", "mezzo_trasporto", "note",
    )

    def crea_soggiorno(self, dati: dict, utente: str = "") -> int:
        valori = {k: dati[k] for k in self.CAMPI_SOGGIORNO if k in dati}
        valori["creato_da"] = utente
        valori["creato_il"] = valori["aggiornato_il"] = adesso()
        colonne = ", ".join(valori)
        segnaposto = ", ".join("?" for _ in valori)
        with self._connessione() as con:
            cur = con.execute(f"INSERT INTO soggiorni ({colonne}) VALUES ({segnaposto})", tuple(valori.values()))
            return int(cur.lastrowid)

    def aggiorna_soggiorno(self, sid: int, dati: dict) -> None:
        valori = {k: dati[k] for k in self.CAMPI_SOGGIORNO if k in dati}
        valori["aggiornato_il"] = adesso()
        valori["stato"] = "bozza"
        assegnazioni = ", ".join(f"{k} = ?" for k in valori)
        with self._connessione() as con:
            con.execute(f"UPDATE soggiorni SET {assegnazioni} WHERE id = ?", (*valori.values(), sid))

    def soggiorno(self, sid: int) -> dict | None:
        with self._connessione() as con:
            r = con.execute("SELECT * FROM soggiorni WHERE id = ?", (sid,)).fetchone()
            return dict(r) if r else None

    def elenco_soggiorni(self, limite: int = 200) -> list[dict]:
        with self._connessione() as con:
            righe = con.execute(
                """SELECT s.*, COUNT(o.id) AS num_ospiti,
                          MIN(CASE WHEN o.tipo_alloggiato IN ('16','17','18') THEN o.cognome || ' ' || o.nome END) AS intestatario
                   FROM soggiorni s LEFT JOIN ospiti o ON o.soggiorno_id = s.id
                   GROUP BY s.id ORDER BY s.data_arrivo DESC, s.id DESC LIMIT ?""",
                (limite,),
            ).fetchall()
            return [dict(r) for r in righe]

    def soggiorni_nel_periodo(self, inizio: str, fine: str) -> list[dict]:
        """Soggiorni che hanno almeno un giorno tra inizio e fine (incluse), date ISO."""
        with self._connessione() as con:
            righe = con.execute(
                """SELECT * FROM soggiorni
                   WHERE data_arrivo <= ? AND date(data_arrivo, '+' || giorni || ' days') >= ?
                   ORDER BY data_arrivo, id""",
                (fine, inizio),
            ).fetchall()
            return [dict(r) for r in righe]

    def imposta_stato_soggiorno(self, sid: int, stato: str, inviato: bool = False) -> None:
        with self._connessione() as con:
            if inviato:
                con.execute(
                    "UPDATE soggiorni SET stato = ?, inviato_il = ?, aggiornato_il = ? WHERE id = ?",
                    (stato, adesso(), adesso(), sid),
                )
            else:
                con.execute("UPDATE soggiorni SET stato = ?, aggiornato_il = ? WHERE id = ?", (stato, adesso(), sid))

    def elimina_soggiorno(self, sid: int) -> None:
        with self._connessione() as con:
            con.execute("DELETE FROM soggiorni WHERE id = ?", (sid,))

    # ---- ospiti ----------------------------------------------------------

    CAMPI_OSPITE = (
        "tipo_alloggiato", "cognome", "nome", "sesso", "data_nascita",
        "stato_nascita", "comune_nascita", "provincia_nascita", "cittadinanza",
        "tipo_documento", "numero_documento", "luogo_rilascio",
        "stato_residenza", "comune_residenza",
    )

    def aggiungi_ospite(self, sid: int, dati: dict, utente: str = "") -> int:
        valori = {k: dati.get(k, "") for k in self.CAMPI_OSPITE}
        valori["creato_da"] = valori["modificato_da"] = utente
        valori["soggiorno_id"] = sid
        valori["creato_il"] = valori["aggiornato_il"] = adesso()
        colonne = ", ".join(valori)
        segnaposto = ", ".join("?" for _ in valori)
        with self._connessione() as con:
            cur = con.execute(f"INSERT INTO ospiti ({colonne}) VALUES ({segnaposto})", tuple(valori.values()))
            con.execute("UPDATE soggiorni SET stato = 'bozza', aggiornato_il = ? WHERE id = ?", (adesso(), sid))
            return int(cur.lastrowid)

    def aggiorna_ospite(self, oid: int, dati: dict, utente: str = "") -> None:
        valori = {k: dati.get(k, "") for k in self.CAMPI_OSPITE}
        valori["modificato_da"] = utente
        valori["aggiornato_il"] = adesso()
        valori["esito"] = ""
        assegnazioni = ", ".join(f"{k} = ?" for k in valori)
        with self._connessione() as con:
            con.execute(f"UPDATE ospiti SET {assegnazioni} WHERE id = ?", (*valori.values(), oid))
            con.execute(
                "UPDATE soggiorni SET stato = 'bozza', aggiornato_il = ? "
                "WHERE id = (SELECT soggiorno_id FROM ospiti WHERE id = ?)",
                (adesso(), oid),
            )

    def ospite(self, oid: int) -> dict | None:
        with self._connessione() as con:
            r = con.execute("SELECT * FROM ospiti WHERE id = ?", (oid,)).fetchone()
            return dict(r) if r else None

    def ospiti_del_soggiorno(self, sid: int) -> list[dict]:
        with self._connessione() as con:
            righe = con.execute("SELECT * FROM ospiti WHERE soggiorno_id = ? ORDER BY id", (sid,)).fetchall()
            return [dict(r) for r in righe]

    def elimina_ospite(self, oid: int) -> None:
        with self._connessione() as con:
            con.execute(
                "UPDATE soggiorni SET stato = 'bozza', aggiornato_il = ? "
                "WHERE id = (SELECT soggiorno_id FROM ospiti WHERE id = ?)",
                (adesso(), oid),
            )
            con.execute("DELETE FROM ospiti WHERE id = ?", (oid,))

    def registra_esiti_ospiti(self, esiti: dict[int, tuple[str, bool]]) -> None:
        """esiti: id ospite -> (testo esito, inviata)."""
        with self._connessione() as con:
            for oid, (testo, inviata) in esiti.items():
                con.execute(
                    "UPDATE ospiti SET esito = ?, inviata = MAX(inviata, ?) WHERE id = ?",
                    (testo, 1 if inviata else 0, oid),
                )

    # ---- invii e ricevute -------------------------------------------------

    def registra_invio(self, **dati) -> int:
        dati.setdefault("eseguito_il", adesso())
        colonne = ", ".join(dati)
        segnaposto = ", ".join("?" for _ in dati)
        with self._connessione() as con:
            cur = con.execute(f"INSERT INTO invii ({colonne}) VALUES ({segnaposto})", tuple(dati.values()))
            return int(cur.lastrowid)

    def invii_del_soggiorno(self, sid: int) -> list[dict]:
        with self._connessione() as con:
            righe = con.execute(
                "SELECT * FROM invii WHERE soggiorno_id = ? ORDER BY id DESC", (sid,)
            ).fetchall()
            return [dict(r) for r in righe]

    def registra_ricevuta(self, data: str, file: str) -> None:
        with self._connessione() as con:
            con.execute(
                "INSERT INTO ricevute (data, file, scaricata_il) VALUES (?, ?, ?) "
                "ON CONFLICT(data) DO UPDATE SET file = excluded.file, scaricata_il = excluded.scaricata_il",
                (data, file, adesso()),
            )

    def elenco_ricevute(self) -> list[dict]:
        with self._connessione() as con:
            return [dict(r) for r in con.execute("SELECT * FROM ricevute ORDER BY data DESC").fetchall()]

    def copia_coerente(self, destinazione: Path) -> None:
        """Copia sicura del database anche mentre è in uso."""
        with self._connessione() as sorgente:
            dest = sqlite3.connect(destinazione)
            try:
                sorgente.backup(dest)
            finally:
                dest.close()
