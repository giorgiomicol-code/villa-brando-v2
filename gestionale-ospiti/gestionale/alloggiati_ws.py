"""Client del servizio web ufficiale di Alloggiati Web (SOAP 1.2).

Metodi usati (manuale WS_ALLOGGIATI Rev. 01, 24/01/2022):
  GenerateToken, Authentication_Test, Test, Send, Ricevuta, Tabella.

Il client usa solo la libreria standard di Python. Le credenziali restano in memoria
e non vengono mai scritte nei file di registro.
"""

from __future__ import annotations

import base64
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from xml.sax.saxutils import escape

NS_SOAP = "http://www.w3.org/2003/05/soap-envelope"
NS_ALL = "AlloggiatiService"
_N = {"soap": NS_SOAP, "a": NS_ALL}

TABELLE = ("Luoghi", "Tipi_Documento", "Tipi_Alloggiato", "TipoErrore", "ListaAppartamenti")


class ErroreServizio(Exception):
    """Errore di comunicazione con il portale (rete, risposta non valida, SOAP Fault)."""


@dataclass
class Esito:
    esito: bool
    codice: str = ""
    descrizione: str = ""
    dettaglio: str = ""

    def testo(self) -> str:
        if self.esito:
            return "OK"
        parti = [p for p in (self.codice, self.descrizione, self.dettaglio) if p]
        return " - ".join(parti) or "Errore non specificato"


@dataclass
class EsitoSchedine:
    generale: Esito
    valide: int = 0
    dettaglio: list[Esito] = field(default_factory=list)


def _testo(elemento, percorso: str) -> str:
    trovato = elemento.find(percorso, _N) if elemento is not None else None
    return (trovato.text or "").strip() if trovato is not None and trovato.text else ""


def _leggi_esito(elemento) -> Esito:
    if elemento is None:
        return Esito(False, descrizione="Risposta senza esito")
    valore = _testo(elemento, "a:esito").lower()
    codice = _testo(elemento, "a:ErroreCod") or _testo(elemento, "a:errorCod")
    descr = _testo(elemento, "a:ErroreDes") or _testo(elemento, "a:errorDes")
    dett = _testo(elemento, "a:ErroreDettaglio") or _testo(elemento, "a:erroreDettaglio")
    return Esito(valore == "true", codice, descr, dett)


def _busta(operazione: str, campi: list[tuple[str, object]]) -> bytes:
    corpo = []
    for nome, valore in campi:
        if isinstance(valore, list):
            stringhe = "".join(f"<all:string>{escape(v)}</all:string>" for v in valore)
            corpo.append(f"<all:{nome}>{stringhe}</all:{nome}>")
        else:
            corpo.append(f"<all:{nome}>{escape(str(valore))}</all:{nome}>")
    xml = (
        '<?xml version="1.0" encoding="utf-8"?>'
        f'<soap:Envelope xmlns:soap="{NS_SOAP}" xmlns:all="{NS_ALL}">'
        "<soap:Header/><soap:Body>"
        f"<all:{operazione}>{''.join(corpo)}</all:{operazione}>"
        "</soap:Body></soap:Envelope>"
    )
    return xml.encode("utf-8")


class ClientAlloggiati:
    """Client reale. `trasporto` è sostituibile nei test: riceve (url, operazione, corpo) e restituisce bytes."""

    def __init__(self, utente: str, password: str, wskey: str,
                 url: str = "https://alloggiatiweb.poliziadistato.it/service/service.asmx",
                 timeout: int = 60, trasporto=None):
        if not (utente and password and wskey):
            raise ValueError("Credenziali Alloggiati Web incomplete (utente, password, WSKey).")
        self.utente = utente
        self._password = password
        self._wskey = wskey
        self.url = url
        self.timeout = timeout
        self._trasporto = trasporto or self._http
        self._token: str | None = None
        self._scadenza: datetime | None = None

    def __repr__(self) -> str:  # mai mostrare password o WSKey
        return f"<ClientAlloggiati utente={self.utente!r}>"

    # ---- trasporto -------------------------------------------------------

    def _http(self, url: str, operazione: str, corpo: bytes) -> bytes:
        richiesta = urllib.request.Request(
            url,
            data=corpo,
            method="POST",
            headers={
                "Content-Type": f'application/soap+xml; charset=utf-8; action="{NS_ALL}/{operazione}"',
                "User-Agent": "gestionale-ospiti/1.0",
            },
        )
        try:
            with urllib.request.urlopen(richiesta, timeout=self.timeout) as risposta:
                return risposta.read()
        except urllib.error.HTTPError as e:  # i SOAP Fault arrivano con HTTP 500
            contenuto = e.read()
            if contenuto:
                return contenuto
            raise ErroreServizio(f"Il portale ha risposto con errore HTTP {e.code}.") from e
        except OSError as e:
            raise ErroreServizio(f"Impossibile contattare il portale Alloggiati Web: {e}") from e

    def _chiama(self, operazione: str, campi: list[tuple[str, object]]):
        grezzo = self._trasporto(self.url, operazione, _busta(operazione, campi))
        try:
            radice = ET.fromstring(grezzo)
        except ET.ParseError as e:
            raise ErroreServizio("Risposta del portale non leggibile.") from e
        corpo = radice.find("soap:Body", _N)
        if corpo is None:
            raise ErroreServizio("Risposta del portale senza corpo SOAP.")
        fault = corpo.find("soap:Fault", _N)
        if fault is not None:
            motivo = " ".join(t.strip() for t in fault.itertext() if t.strip())
            raise ErroreServizio(f"Il portale ha restituito un errore: {motivo[:300]}")
        risposta = corpo.find(f"a:{operazione}Response", _N)
        if risposta is None:
            raise ErroreServizio(f"Risposta inattesa per {operazione}.")
        return risposta

    # ---- autenticazione ------------------------------------------------------

    def _token_valido(self) -> str:
        if self._token and self._scadenza and datetime.now() < self._scadenza - timedelta(minutes=5):
            return self._token
        r = self._chiama("GenerateToken", [
            ("Utente", self.utente), ("Password", self._password), ("WsKey", self._wskey),
        ])
        esito = _leggi_esito(r.find("a:result", _N))
        if not esito.esito:
            raise ErroreServizio(f"Accesso al portale non riuscito: {esito.testo()}")
        info = r.find("a:GenerateTokenResult", _N)
        token = _testo(info, "a:token")
        if not token:
            raise ErroreServizio("Il portale non ha restituito il token di accesso.")
        self._token = token
        self._scadenza = _leggi_data(_testo(info, "a:expires")) or datetime.now() + timedelta(minutes=30)
        return token

    def autentica(self) -> Esito:
        token = self._token_valido()
        r = self._chiama("Authentication_Test", [("Utente", self.utente), ("token", token)])
        return _leggi_esito(r.find("a:Authentication_TestResult", _N))

    # ---- schedine --------------------------------------------------------

    def _schedine(self, operazione: str, righe: list[str]) -> EsitoSchedine:
        token = self._token_valido()
        r = self._chiama(operazione, [("Utente", self.utente), ("token", token), ("ElencoSchedine", righe)])
        generale = _leggi_esito(r.find(f"a:{operazione}Result", _N))
        risultato = r.find("a:result", _N)
        valide = _testo(risultato, "a:SchedineValide")
        dettaglio = []
        if risultato is not None:
            contenitore = risultato.find("a:Dettaglio", _N)
            if contenitore is not None:
                dettaglio = [_leggi_esito(e) for e in contenitore.findall("a:EsitoOperazioneServizio", _N)]
        return EsitoSchedine(generale, int(valide) if valide.isdigit() else 0, dettaglio)

    def controlla(self, righe: list[str]) -> EsitoSchedine:
        """Metodo Test: solo controllo, nessun invio alla Questura."""
        return self._schedine("Test", righe)

    def invia(self, righe: list[str]) -> EsitoSchedine:
        """Metodo Send: controllo e invio. Solo le schedine corrette vengono acquisite."""
        return self._schedine("Send", righe)

    # ---- ricevute e tabelle ---------------------------------------------------

    def ricevuta(self, giorno: date) -> tuple[Esito, bytes | None]:
        token = self._token_valido()
        r = self._chiama("Ricevuta", [
            ("Utente", self.utente), ("token", token), ("Data", f"{giorno.isoformat()}T00:00:00"),
        ])
        esito = _leggi_esito(r.find("a:RicevutaResult", _N))
        pdf = _testo(r, "a:PDF")
        return esito, (base64.b64decode(pdf) if esito.esito and pdf else None)

    def tabella(self, nome: str) -> tuple[Esito, str]:
        if nome not in TABELLE:
            raise ValueError(f"Tabella sconosciuta: {nome}")
        token = self._token_valido()
        r = self._chiama("Tabella", [("Utente", self.utente), ("token", token), ("tipo", nome)])
        esito = _leggi_esito(r.find("a:TabellaResult", _N))
        csv = r.find("a:CSV", _N)
        return esito, (csv.text or "") if csv is not None else ""


def _leggi_data(testo: str) -> datetime | None:
    """Legge date come 2021-11-12T14:13:47.1540692+01:00 (ora locale del portale)."""
    try:
        return datetime.fromisoformat(testo[:19]) if testo else None
    except ValueError:
        return None


class SimulatoreAlloggiati:
    """Stessa interfaccia del client reale, senza contattare il portale (modalità prova).

    Controlla la lunghezza delle righe e i campi obbligatori del tracciato, così da poter
    provare tutto il flusso senza inviare nulla alla Questura.
    """

    utente = "PROVA"

    def autentica(self) -> Esito:
        return Esito(True)

    def _verifica(self, righe: list[str]) -> EsitoSchedine:
        from .tracciato import LUNGHEZZA_RIGA, leggi_riga, TIPI_CON_DOCUMENTO

        dettaglio = []
        for riga in righe:
            if len(riga) != LUNGHEZZA_RIGA:
                dettaglio.append(Esito(False, "11", "SCHEDINA_FORMATO_NON_CORRETTO", "Dimensione Riga errata"))
                continue
            c = leggi_riga(riga)
            mancanti = [k for k in ("tipo_alloggiato", "data_arrivo", "giorni", "cognome", "nome", "sesso",
                                    "data_nascita", "stato_nascita", "cittadinanza") if not c[k]]
            if c["tipo_alloggiato"] in TIPI_CON_DOCUMENTO:
                mancanti += [k for k in ("tipo_documento", "numero_documento", "luogo_rilascio") if not c[k]]
            if mancanti:
                dettaglio.append(Esito(False, "12", "SCHEDINA_CAMPO_NON_CORRETTO", "Campi mancanti: " + ", ".join(mancanti)))
            else:
                dettaglio.append(Esito(True))
        valide = sum(1 for e in dettaglio if e.esito)
        return EsitoSchedine(Esito(True), valide, dettaglio)

    def controlla(self, righe: list[str]) -> EsitoSchedine:
        return self._verifica(righe)

    def invia(self, righe: list[str]) -> EsitoSchedine:
        return self._verifica(righe)

    def ricevuta(self, giorno: date) -> tuple[Esito, bytes | None]:
        return Esito(False, "51", "ERRORE_RECUPERO_RICEVUTA", "Modalità prova: nessuna ricevuta reale disponibile"), None

    def tabella(self, nome: str) -> tuple[Esito, str]:
        return Esito(False, "50", "ERRORE_RECUPERO_TABELLA", "Modalità prova: tabelle non scaricabili"), ""
