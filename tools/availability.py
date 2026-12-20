#!/usr/bin/env python3
"""Villa Brando — notti occupate per il calendario del sito.

Legge il calendario iCal di Airbnb (indirizzo nel segreto AIRBNB_ICAL_URL, mai nel codice),
che contiene anche le prenotazioni arrivate da Booking e dirette tramite Little Hotelier,
e scrive un file JSON con l'elenco delle notti occupate:

    {"updated": "2026-12-20T01:30:00Z", "booked": ["2027-01-02", "2027-01-03", ...]}

Uso:  python3 availability.py <file di uscita> [<url del JSON pubblicato, per il confronto>]

Se Airbnb non risponde, riprende il file già pubblicato sul sito (così una pubblicazione
non cancella le date) e lo segnala. Scrive in GITHUB_OUTPUT changed=true|false
(true se le notti occupate sono diverse da quelle già pubblicate).
"""
import datetime as dt
import json
import os
import sys
import urllib.request

UA = {'User-Agent': 'VillaBrando-availability/1.0 (+https://www.villabrando.com)'}
DAYS_BACK, DAYS_AHEAD = 1, 550


def get(url, timeout=30):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode('utf-8', 'replace')


def parse_date(value):
    value = value.strip()[:8]
    return dt.date(int(value[:4]), int(value[4:6]), int(value[6:8]))


def booked_nights(ics_text):
    # "unfold": le righe che iniziano con spazio continuano la precedente
    lines = []
    for raw in ics_text.replace('\r\n', '\n').split('\n'):
        if raw.startswith((' ', '\t')) and lines:
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    today = dt.date.today()
    lo, hi = today - dt.timedelta(days=DAYS_BACK), today + dt.timedelta(days=DAYS_AHEAD)
    nights, start, end = set(), None, None
    for line in lines:
        if line == 'BEGIN:VEVENT':
            start = end = None
        elif line.startswith('DTSTART'):
            start = parse_date(line.split(':', 1)[1])
        elif line.startswith('DTEND'):
            end = parse_date(line.split(':', 1)[1])
        elif line == 'END:VEVENT' and start:
            end = end or start + dt.timedelta(days=1)
            d = start
            while d < end:  # la notte di partenza è libera
                if lo <= d <= hi:
                    nights.add(d.isoformat())
                d += dt.timedelta(days=1)
    return sorted(nights)


def set_output(changed):
    path = os.environ.get('GITHUB_OUTPUT')
    if path:
        with open(path, 'a') as f:
            f.write(f'changed={"true" if changed else "false"}\n')


def main():
    out = sys.argv[1]
    live_url = sys.argv[2] if len(sys.argv) > 2 else ''
    live = None
    if live_url:
        try:
            live = json.loads(get(live_url))
        except Exception as e:  # primo giro o sito non raggiungibile
            print(f'File pubblicato non letto ({type(e).__name__})')

    data = None
    url = os.environ.get('AIRBNB_ICAL_URL', '').strip()
    if url:
        try:
            booked = booked_nights(get(url))
            data = {'updated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'booked': booked}
            print(f'Calendario Airbnb letto: {len(booked)} notti occupate')
        except Exception as e:
            print(f'::warning::Calendario Airbnb non letto ({type(e).__name__}): uso il file già pubblicato')
    else:
        print('::warning::Segreto AIRBNB_ICAL_URL mancante: uso il file già pubblicato')

    if data is None:
        if live is None:
            set_output(False)
            return
        data = live

    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    with open(out, 'w') as f:
        json.dump(data, f, separators=(',', ':'))
    changed = live is None or live.get('booked') != data.get('booked')
    print('Notti occupate cambiate' if changed else 'Nessuna variazione')
    set_output(changed)


if __name__ == '__main__':
    main()
