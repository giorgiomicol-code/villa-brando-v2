"""Esportazione dei movimenti turistici ISTAT in formato XML ROSS 1000.

Un elemento <movimento> per ogni giorno del periodo, con i dati della struttura
(camere occupate/disponibili, letti disponibili), gli arrivi e le partenze del giorno.

ATTENZIONE: il tracciato ROSS 1000 è gestito dalle singole Regioni e può variare
(valori ammessi di tipo turismo, mezzo di trasporto, canale, residenza estera).
Prima dell'uso reale confrontare il file con il tracciato ufficiale della propria
Regione e fare una prova di caricamento sul portale ROSS 1000.
"""

from __future__ import annotations

from datetime import date, timedelta
from xml.sax.saxutils import escape

from .tracciato import ITALIA, TIPI_MEMBRO, TIPI_CAPO, data_partenza, da_iso, normalizza_nome

CANALI_PRENOTAZIONE = [
    "Non specificato", "Diretta tradizionale", "Diretta web",
    "Indiretta tradizionale", "Indiretta web", "Altro canale",
]


class ErroreRoss(ValueError):
    pass


def _ymd(giorno: date) -> str:
    return giorno.strftime("%Y%m%d")


def id_ospite(ospite: dict) -> str:
    """Identificativo stabile dell'ospite nel gestionale (campo idswh)."""
    return f"VB{int(ospite['id']):08d}"


def _giorni(inizio: date, fine: date):
    g = inizio
    while g <= fine:
        yield g
        g += timedelta(days=1)


def genera_xml(cfg, inizio: date, fine: date, soggiorni: list[dict], ospiti_per_soggiorno: dict[int, list[dict]],
               prodotto: str = "GestionaleOspiti") -> tuple[str, list[str]]:
    """Restituisce (xml, avvisi)."""
    if not cfg.ross_codice:
        raise ErroreRoss("Manca il codice struttura ROSS 1000 in config.ini (sezione [struttura]).")
    if cfg.ross_camere_disponibili is None or cfg.ross_letti_disponibili is None:
        raise ErroreRoss("Mancano camere e letti disponibili in config.ini (sezione [struttura]).")
    if inizio > fine:
        raise ErroreRoss("La data di inizio deve precedere la data di fine.")

    avvisi: list[str] = []
    arrivi: dict[date, list[tuple]] = {}
    partenze: dict[date, list[tuple]] = {}
    occupate: dict[date, int] = {g: 0 for g in _giorni(inizio, fine)}

    for s in soggiorni:
        arrivo = da_iso(s["data_arrivo"])
        partenza = data_partenza(s["data_arrivo"], s["giorni"])
        for g in _giorni(max(arrivo, inizio), min(partenza - timedelta(days=1), fine)):
            occupate[g] += int(s.get("camere") or 1)
        ospiti = ospiti_per_soggiorno.get(s["id"], [])
        if not ospiti:
            avvisi.append(f"Soggiorno del {arrivo:%d/%m/%Y} ({s.get('riferimento') or 'senza riferimento'}) senza ospiti.")
        capo = next((o for o in ospiti if o["tipo_alloggiato"] in TIPI_CAPO), None)
        for o in ospiti:
            if not o.get("stato_residenza"):
                avvisi.append(f"{o['cognome']} {o['nome']}: manca lo stato di residenza (richiesto dall'ISTAT).")
            elif o["stato_residenza"] == ITALIA and not o.get("comune_residenza"):
                avvisi.append(f"{o['cognome']} {o['nome']}: manca il comune di residenza (residente in Italia).")
            arrivi.setdefault(arrivo, []).append((s, o, capo))
            partenze.setdefault(partenza, []).append((s, o, capo))

    righe = ['<?xml version="1.0" encoding="UTF-8"?>', "<movimenti>",
             f"  <codice>{escape(cfg.ross_codice)}</codice>",
             f"  <prodotto>{escape(prodotto)}</prodotto>"]
    for g in _giorni(inizio, fine):
        righe += ["  <movimento>", f"    <data>{_ymd(g)}</data>",
                  "    <struttura>",
                  "      <apertura>SI</apertura>",
                  f"      <camereoccupate>{occupate[g]}</camereoccupate>",
                  f"      <cameredisponibili>{cfg.ross_camere_disponibili}</cameredisponibili>",
                  f"      <lettidisponibili>{cfg.ross_letti_disponibili}</lettidisponibili>",
                  "    </struttura>"]
        if g in arrivi:
            righe.append("    <arrivi>")
            for s, o, capo in arrivi[g]:
                idcapo = id_ospite(capo) if capo and o["tipo_alloggiato"] in TIPI_MEMBRO else ""
                nato_it = o["stato_nascita"] == ITALIA
                res_it = o.get("stato_residenza") == ITALIA
                righe += [
                    "      <arrivo>",
                    f"        <idswh>{id_ospite(o)}</idswh>",
                    f"        <tipoalloggiato>{o['tipo_alloggiato']}</tipoalloggiato>",
                    f"        <idcapo>{idcapo}</idcapo>",
                    f"        <cognome>{escape(normalizza_nome(o['cognome']))}</cognome>",
                    f"        <nome>{escape(normalizza_nome(o['nome']))}</nome>",
                    f"        <sesso>{o['sesso']}</sesso>",
                    f"        <cittadinanza>{o['cittadinanza']}</cittadinanza>",
                    f"        <statoresidenza>{o.get('stato_residenza', '')}</statoresidenza>",
                    f"        <luogoresidenza>{o.get('comune_residenza', '') if res_it else ''}</luogoresidenza>",
                    f"        <datanascita>{_ymd(da_iso(o['data_nascita']))}</datanascita>",
                    f"        <statonascita>{o['stato_nascita']}</statonascita>",
                    f"        <comunenascita>{o.get('comune_nascita', '') if nato_it else ''}</comunenascita>",
                    f"        <tipoturismo>{escape(s.get('tipo_turismo') or 'Non specificato')}</tipoturismo>",
                    f"        <mezzotrasporto>{escape(s.get('mezzo_trasporto') or 'Non specificato')}</mezzotrasporto>",
                    f"        <canaleprenotazione>{escape(s.get('canale_prenotazione') or 'Non specificato')}</canaleprenotazione>",
                    "        <titolostudio></titolostudio>",
                    "        <professione></professione>",
                    "        <esenzioneimposta></esenzioneimposta>",
                    "      </arrivo>",
                ]
            righe.append("    </arrivi>")
        if g in partenze:
            righe.append("    <partenze>")
            for s, o, _ in partenze[g]:
                righe += [
                    "      <partenza>",
                    f"        <idswh>{id_ospite(o)}</idswh>",
                    f"        <tipoalloggiato>{o['tipo_alloggiato']}</tipoalloggiato>",
                    f"        <arrivo>{_ymd(da_iso(s['data_arrivo']))}</arrivo>",
                    "      </partenza>",
                ]
            righe.append("    </partenze>")
        righe.append("  </movimento>")
    righe.append("</movimenti>")

    for g, n in occupate.items():
        if n > cfg.ross_camere_disponibili:
            avvisi.append(f"{g:%d/%m/%Y}: camere occupate ({n}) superiori alle disponibili ({cfg.ross_camere_disponibili}).")
    return "\n".join(righe) + "\n", sorted(set(avvisi))

