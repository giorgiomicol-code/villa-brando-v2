"""Tracciato record delle schedine Alloggiati Web (struttura ricettiva, 168 caratteri).

Fonte: "WS_ALLOGGIATI – Documento di Descrizione", Rev. 01 del 24/01/2022,
Centro Elettronico Nazionale della Polizia di Stato, capitolo 4 "Tracciati record", tabella 1.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import date, timedelta

ITALIA = "100000100"
TIPI_ALLOGGIATO = {
    "16": "Ospite singolo",
    "17": "Capo famiglia",
    "18": "Capo gruppo",
    "19": "Familiare",
    "20": "Membro gruppo",
}
TIPI_CAPO = {"17", "18"}
TIPI_MEMBRO = {"19", "20"}
TIPI_CON_DOCUMENTO = {"16", "17", "18"}
MAX_GIORNI = 30

# (campo, lunghezza) nell'ordine del tracciato
LAYOUT: list[tuple[str, int]] = [
    ("tipo_alloggiato", 2),
    ("data_arrivo", 10),
    ("giorni", 2),
    ("cognome", 50),
    ("nome", 30),
    ("sesso", 1),
    ("data_nascita", 10),
    ("comune_nascita", 9),
    ("provincia_nascita", 2),
    ("stato_nascita", 9),
    ("cittadinanza", 9),
    ("tipo_documento", 5),
    ("numero_documento", 20),
    ("luogo_rilascio", 9),
]
LUNGHEZZA_RIGA = sum(n for _, n in LAYOUT)  # 168

_CARATTERI_NOME = re.compile(r"[^A-Z' \-]")
_CARATTERI_DOCUMENTO = re.compile(r"[^A-Z0-9]")


def normalizza_nome(testo: str) -> str:
    """Maiuscolo, senza accenti e senza caratteri non ammessi (es. "D'Amico Müller" -> "D'AMICO MULLER")."""
    testo = unicodedata.normalize("NFKD", testo or "")
    testo = "".join(c for c in testo if not unicodedata.combining(c))
    testo = testo.replace("’", "'").replace("`", "'").upper()
    testo = _CARATTERI_NOME.sub(" ", testo)
    return re.sub(r"\s+", " ", testo).strip()


def normalizza_documento(testo: str) -> str:
    return _CARATTERI_DOCUMENTO.sub("", (testo or "").upper())


def da_iso(valore: str) -> date:
    return date.fromisoformat(valore)


def gg_mm_aaaa(valore: str) -> str:
    return da_iso(valore).strftime("%d/%m/%Y")


def data_partenza(data_arrivo: str, giorni: int) -> date:
    return da_iso(data_arrivo) + timedelta(days=int(giorni))


def _campo(valore: str, lunghezza: int) -> str:
    return (valore or "").ljust(lunghezza)[:lunghezza]


def ordina_ospiti(ospiti: list[dict]) -> list[dict]:
    """Il capo famiglia / capo gruppo deve precedere i suoi componenti."""
    capi = [o for o in ospiti if o["tipo_alloggiato"] in TIPI_CAPO]
    singoli = [o for o in ospiti if o["tipo_alloggiato"] == "16"]
    membri = [o for o in ospiti if o["tipo_alloggiato"] in TIPI_MEMBRO]
    return singoli + capi + membri


def valida_soggiorno(soggiorno: dict, ospiti: list[dict]) -> list[str]:
    errori: list[str] = []
    try:
        arrivo = da_iso(soggiorno["data_arrivo"])
    except (ValueError, TypeError, KeyError):
        errori.append("Data di arrivo mancante o non valida.")
        arrivo = None
    try:
        giorni = int(soggiorno.get("giorni"))
        if not 1 <= giorni <= MAX_GIORNI:
            errori.append(f"I giorni di permanenza devono essere tra 1 e {MAX_GIORNI}.")
    except (TypeError, ValueError):
        errori.append("Numero di giorni di permanenza non valido.")
    if arrivo and arrivo > date.today():
        errori.append("La data di arrivo è nel futuro: la schedina si invia all'arrivo dell'ospite.")

    if not ospiti:
        errori.append("Nessun ospite inserito.")
        return errori
    tipi = [o["tipo_alloggiato"] for o in ospiti]
    capi = [t for t in tipi if t in TIPI_CAPO]
    membri = [t for t in tipi if t in TIPI_MEMBRO]
    if membri and len(capi) != 1:
        errori.append("Familiari e membri di gruppo richiedono esattamente un capo famiglia o capo gruppo nel soggiorno.")
    if len(capi) > 1:
        errori.append("In un soggiorno può esserci un solo capo famiglia o capo gruppo: crea soggiorni separati.")
    if ("17" in capi and "20" in membri) or ("18" in capi and "19" in membri):
        errori.append("Non mescolare familiari (19) con capo gruppo (18) o membri di gruppo (20) con capo famiglia (17).")
    return errori


def valida_ospite(o: dict, tabelle=None) -> list[str]:
    """Controlli locali prima dell'invio. `tabelle` (facoltativo) verifica l'esistenza dei codici."""
    errori: list[str] = []
    tipo = o.get("tipo_alloggiato", "")
    if tipo not in TIPI_ALLOGGIATO:
        errori.append("Tipo alloggiato non valido.")
    if not normalizza_nome(o.get("cognome", "")):
        errori.append("Cognome obbligatorio.")
    if not normalizza_nome(o.get("nome", "")):
        errori.append("Nome obbligatorio.")
    if o.get("sesso") not in ("M", "F"):
        errori.append("Sesso obbligatorio (M o F).")
    try:
        nascita = da_iso(o.get("data_nascita", ""))
        if nascita > date.today():
            errori.append("La data di nascita è nel futuro.")
    except ValueError:
        errori.append("Data di nascita non valida.")

    stato = o.get("stato_nascita", "")
    if not re.fullmatch(r"\d{9}", stato or ""):
        errori.append("Stato di nascita obbligatorio.")
    elif stato == ITALIA:
        if not re.fullmatch(r"\d{9}", o.get("comune_nascita", "") or ""):
            errori.append("Per i nati in Italia il comune di nascita è obbligatorio.")
        if not re.fullmatch(r"[A-Z]{2}", o.get("provincia_nascita", "") or ""):
            errori.append("Per i nati in Italia la provincia di nascita è obbligatoria.")
    if not re.fullmatch(r"\d{9}", o.get("cittadinanza", "") or ""):
        errori.append("Cittadinanza obbligatoria.")

    if tipo in TIPI_CON_DOCUMENTO:
        if not re.fullmatch(r"[A-Z0-9]{5}", o.get("tipo_documento", "") or ""):
            errori.append("Tipo di documento obbligatorio per ospite singolo, capo famiglia e capo gruppo.")
        if not normalizza_documento(o.get("numero_documento", "")):
            errori.append("Numero del documento obbligatorio.")
        elif len(normalizza_documento(o.get("numero_documento", ""))) > 20:
            errori.append("Numero del documento troppo lungo (massimo 20 caratteri).")
        if not re.fullmatch(r"\d{9}", o.get("luogo_rilascio", "") or ""):
            errori.append("Luogo di rilascio del documento obbligatorio (comune italiano o stato estero).")

    if len(normalizza_nome(o.get("cognome", ""))) > 50:
        errori.append("Cognome troppo lungo (massimo 50 caratteri).")
    if len(normalizza_nome(o.get("nome", ""))) > 30:
        errori.append("Nome troppo lungo (massimo 30 caratteri).")

    if tabelle is not None and tabelle.disponibili:
        for campo, etichetta in (
            ("stato_nascita", "Stato di nascita"),
            ("cittadinanza", "Cittadinanza"),
        ):
            if o.get(campo) and not tabelle.stato(o[campo]):
                errori.append(f"{etichetta}: codice {o[campo]} non presente nella tabella degli stati.")
        if o.get("stato_nascita") == ITALIA and o.get("comune_nascita") and not tabelle.luogo(o["comune_nascita"]):
            errori.append(f"Comune di nascita: codice {o['comune_nascita']} non presente nella tabella dei comuni.")
        if tipo in TIPI_CON_DOCUMENTO:
            if o.get("tipo_documento") and not tabelle.documento(o["tipo_documento"]):
                errori.append(f"Tipo di documento {o['tipo_documento']} non presente nella tabella dei documenti.")
            if o.get("luogo_rilascio") and not tabelle.luogo(o["luogo_rilascio"]):
                errori.append(f"Luogo di rilascio: codice {o['luogo_rilascio']} non presente nella tabella dei luoghi.")
    return errori


def riga_schedina(soggiorno: dict, o: dict) -> str:
    """Costruisce la riga di 168 caratteri per un ospite."""
    tipo = o["tipo_alloggiato"]
    nato_in_italia = o["stato_nascita"] == ITALIA
    con_documento = tipo in TIPI_CON_DOCUMENTO
    valori = {
        "tipo_alloggiato": tipo,
        "data_arrivo": gg_mm_aaaa(soggiorno["data_arrivo"]),
        "giorni": f"{int(soggiorno['giorni']):02d}",
        "cognome": normalizza_nome(o["cognome"]),
        "nome": normalizza_nome(o["nome"]),
        "sesso": "1" if o["sesso"] == "M" else "2",
        "data_nascita": gg_mm_aaaa(o["data_nascita"]),
        "comune_nascita": o.get("comune_nascita", "") if nato_in_italia else "",
        "provincia_nascita": o.get("provincia_nascita", "") if nato_in_italia else "",
        "stato_nascita": o["stato_nascita"],
        "cittadinanza": o["cittadinanza"],
        "tipo_documento": o.get("tipo_documento", "") if con_documento else "",
        "numero_documento": normalizza_documento(o.get("numero_documento", "")) if con_documento else "",
        "luogo_rilascio": o.get("luogo_rilascio", "") if con_documento else "",
    }
    riga = "".join(_campo(valori[nome], n) for nome, n in LAYOUT)
    assert len(riga) == LUNGHEZZA_RIGA
    return riga


def righe_soggiorno(soggiorno: dict, ospiti: list[dict]) -> tuple[list[dict], list[str]]:
    """Restituisce (ospiti nell'ordine di invio, righe del tracciato)."""
    ordinati = ordina_ospiti(ospiti)
    return ordinati, [riga_schedina(soggiorno, o) for o in ordinati]


def leggi_riga(riga: str) -> dict:
    """Scompone una riga del tracciato (utile per controlli e per i test)."""
    risultato, pos = {}, 0
    for nome, n in LAYOUT:
        risultato[nome] = riga[pos:pos + n].rstrip()
        pos += n
    return risultato
