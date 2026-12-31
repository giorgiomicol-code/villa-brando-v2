#!/usr/bin/env python3
"""Villa Brando — pagine "Famiglie e animali" (IT/EN) e pagine in tedesco (/de/) e olandese (/nl/).
Uso: python3 tools/make_extra.py
Scrive elegance/it/famiglie/, elegance/en/families/, elegance/de/, elegance/nl/ (index.html).
Intestazione e piè di pagina sono presi dalla pagina "Richieste speciali" / "Special requests".
Solo informazioni già approvate e presenti sul sito: nessun prezzo, nessuna recensione inventata.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = '/villa-brando-v2/elegance'
A = '/villa-brando-v2/assets'
DOMAIN = 'https://www.villabrando.com'
CSS_V = '69'
WA = 'https://wa.me/393519768732'
esc = lambda s: html.escape(s, quote=True)

def tmpl(lang):
    path = 'it/richieste' if lang == 'it' else 'en/requests'
    s = open(os.path.join(ROOT, 'elegance', path, 'index.html'), encoding='utf-8').read()
    head, foot = s[:s.find('<main')], s[s.find('</main>') + 7:]
    foot = re.sub(r'<script src="[^"]*requests\.js[^"]*" defer></script>', '', foot)
    return head, foot

def set_head(h, title, desc, canon, alts, lang_html, img, extra=''):
    h = re.sub(r'<html lang="[^"]*"', f'<html lang="{lang_html}"', h, count=1)
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', h)
    for prop, val in (('og:title', title), ('og:description', desc), ('og:url', canon), ('og:image', f'{DOMAIN}/assets/official/{img}')):
        h = re.sub(rf'<meta property="{prop}" content="[^"]*">', f'<meta property="{prop}" content="{esc(val)}">', h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', h)
    h = re.sub(r'<meta property="og:locale" content="[^"]*">', '', h)
    h = re.sub(r'elegance-pages\.css\?v=\d+', f'elegance-pages.css?v={CSS_V}', h)
    links = f'<link rel="canonical" href="{canon}">' + ''.join(f'<link rel="alternate" hreflang="{k}" href="{v}">' for k, v in alts)
    return h.replace('</head>', links + extra + '</head>')

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'

def faq_ld(lang, url, faq):
    return ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang, 'url': url,
               'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]})

def lodging_ld(lang, url, desc):
    return ld({'@context': 'https://schema.org', '@type': 'LodgingBusiness', 'name': 'Villa Brando', 'url': url, 'inLanguage': lang,
               'description': desc, 'telephone': '+39 351 976 8732', 'email': 'villabrando.italy@gmail.com',
               'image': f'{DOMAIN}/assets/official/garden-front.webp', 'numberOfRooms': 4, 'petsAllowed': True,
               'address': {'@type': 'PostalAddress', 'streetAddress': 'Via Torino 19', 'addressLocality': 'Latina', 'addressRegion': 'LT', 'postalCode': '04100', 'addressCountry': 'IT'}})

def hero(img, alt, kicker, h1, lead, actions):
    btns = ''.join(f'<a class="cv-button{" outline" if k else ""}" href="{h}"{" target=\"_blank\" rel=\"noopener\"" if h.startswith("http") else ""}>{t}</a>' for k, (t, h) in enumerate(actions))
    return (f'<section class="cv-page-hero cv-biz-hero"><img src="{A}/official/{img}" alt="{esc(alt)}" data-photo-code="F1" fetchpriority="high">'
            f'<div class="cv-wrap"><p class="cv-page-kicker">{kicker}</p><h1>{h1}</h1><p>{lead}</p><div class="cv-biz-hero-actions">{btns}</div></div></section>')

def editorial(eyebrow, h2, paras, items, img, alt, cream=False, flip=False):
    lis = ''.join(f'<li>{esc(x)}</li>' for x in items)
    ps = ''.join(f'<p>{p}</p>' for p in paras)
    media = f'<div class="cv-editorial-media"><img src="{A}/official/{img}" alt="{esc(alt)}" loading="lazy"></div>'
    copy = f'<div class="cv-editorial-copy"><p class="cv-eyebrow">{eyebrow}</p><h2 class="cv-heading">{h2}</h2>{ps}' + (f'<ul class="cv-amenities cv-biz-amenities">{lis}</ul>' if items else '') + '</div>'
    return f'<section class="cv-section{" cream" if cream else ""}"><div class="cv-wrap cv-editorial{" cv-editorial-flip" if flip else ""}">{media + copy if flip else copy + media}</div></section>'

def cards(eyebrow, h2, sub, items, cream=False):
    c = ''.join(f'<article class="cv-biz-card"><h3>{esc(t)}</h3><p>{d}</p></article>' for t, d in items)
    return (f'<section class="cv-section{" cream" if cream else ""}"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{eyebrow}</p><h2 class="cv-heading">{h2}</h2>'
            + (f'<p class="cv-biz-sub">{sub}</p>' if sub else '') + f'</div><div class="cv-biz-grid">{c}</div></div></section>')

def faq_sec(eyebrow, h2, faq, cream=True):
    items = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq)
    return f'<section class="cv-section{" cream" if cream else ""}"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{eyebrow}</p><h2 class="cv-heading">{h2}</h2></div><div class="cv-faq cv-biz-faq">{items}</div></div></section>'

def band(h2, p, label, href):
    return f'<section class="cv-cta-band"><div class="cv-wrap"><h2>{h2}</h2><p>{p}</p><a class="cv-button" href="{href}">{label}</a></div></section>'

# ---------------------------------------------------------------- Famiglie e animali (IT / EN)
FAM = {
 'it': dict(path='famiglie', other='families',
  title='Villa vacanze per famiglie e con cane nel Lazio | Villa Brando',
  desc='Villa intera a Latina per famiglie numerose o due famiglie insieme: 4 camere, 4 bagni, giardino privato, sala giochi e 8 biciclette. Animali ammessi. Tra Roma, Sabaudia e il Circeo.',
  kicker='Famiglie · Bambini · Animali · Bici', h1='Una villa per tutta la famiglia',
  lead='Villa Brando è una villa vacanze per famiglie nel Lazio: 450 m² a Latina riservati solo a voi, con 4 camere, 4 bagni e un giardino privato, tra Roma, Sabaudia e il Circeo.',
  actions=[('Verifica le date', f'{P}/it/prenota/'), ('Scrivi su WhatsApp', WA)],
  hero_alt='Vista esterna di Villa Brando con patio e giardino',
  two_eyebrow='Due famiglie, una villa', two_h='Villa per due famiglie vicino Roma',
  two_p=['Spazio per tutti, senza rinunciare alla privacy: 4 camere da letto e 4 bagni significano niente code al mattino, anche quando viaggiano insieme due famiglie o più generazioni.', 'Ci si ritrova nei saloni, nella grande sala da pranzo o in giardino, e la cucina attrezzata permette di cucinare per tutti. Le camere vengono preparate in base al numero e alla composizione del gruppo.'],
  two_items=['Villa intera di 450 m², fino a 9 ospiti', '4 letti matrimoniali, 2 letti singoli extra e 1 culla', '4 bagni, 2 con doccia idromassaggio', '3 saloni e una grande sala da pranzo', 'Cucina attrezzata e lavatrice', '2 posti auto'],
  two_img='villa-dining-room-bright.webp', two_alt='Sala da pranzo luminosa di Villa Brando',
  kids_eyebrow='Vacanze con bambini', kids_h='Giochi dentro e fuori casa',
  kids_p=['Una sala giochi tutta per voi, con tavolo da ping-pong, Nintendo Wii con Balance Board, bersaglio per freccette, lavagna e un angolo per i più piccoli.', 'In giardino ci sono altalena e scivolo; per i bambini piccoli sono disponibili una culla, due tappeti gioco e un tunnel.'],
  kids_img='leisure/games-room-kids-table.webp', kids_alt='Angolo per bambini con tavolino, sedie colorate e giochi',
  more_eyebrow='Animali, bici e territorio', more_h='Una vacanza da vivere all’aperto',
  more=[('Vacanze con il cane', 'Villa vacanze con cane nel Lazio: animali piccoli e ben educati sono ammessi, previa comunicazione e con un supplemento. Intorno alla villa ci sono passeggiate verso il mare e il Lago di Fogliano.'),
        ('In bicicletta', '8 biciclette a disposizione, gratuite per soggiorni di almeno 7 notti. Con la vicina pista ciclabile si raggiungono il mare e il Lago di Fogliano.'),
        ('Il mare', 'Il Lido di Latina è a circa 5 minuti d’auto; le spiagge di Sabaudia, San Felice Circeo e Terracina a circa 20 minuti: una casa vacanze con giardino vicino Sabaudia.'),
        ('Roma e i borghi', 'Roma si raggiunge in treno in circa 35 minuti dalla stazione di Latina, a circa 20 minuti d’auto dalla villa. Vicino ci sono il Giardino di Ninfa, Sermoneta e il Parco Nazionale del Circeo.')],
  faq_eyebrow='Domande frequenti', faq_h='Famiglie e animali: le risposte',
  faq=[('Villa Brando è adatta a due famiglie?', 'Sì. La villa è in uso esclusivo e ha 4 camere da letto e 4 bagni, ampi spazi comuni e un giardino privato: può ospitare fino a 9 persone.'),
       ('Cosa trovano i bambini?', 'Una sala giochi con ping-pong, Nintendo Wii e freccette, un angolo bambini, altalena e scivolo in giardino; per i più piccoli una culla, tappeti gioco e un tunnel.'),
       ('Sono ammessi cani e altri animali?', 'Sì, animali piccoli e ben educati sono ammessi previa comunicazione, con un supplemento.'),
       ('Le biciclette sono incluse?', 'La villa mette a disposizione 8 biciclette, gratuite per soggiorni di almeno 7 notti.'),
       ('È possibile soggiornare durante il Capodanno o altre festività?', 'Sì. Villa Brando è ideale per famiglie e gruppi di amici che desiderano trascorrere insieme festività e ricorrenze, nel rispetto della capienza autorizzata e delle regole della casa. Eventuali invitati esterni o eventi organizzati richiedono preventiva autorizzazione.'),
       ('Qual è il soggiorno minimo?', 'Il soggiorno minimo è di 3 notti; la villa si affitta sempre per intero.')],
  band_h='La vostra prossima vacanza insieme', band_p='Controllate le date libere e prenotate direttamente.', band_btn='Verifica le date', band_href=f'{P}/it/prenota/',
  faq_link_text='Famiglie e animali'),
 'en': dict(path='families', other='famiglie',
  title='Pet-friendly family holiday villa near Rome | Villa Brando',
  desc='A private four-bedroom holiday villa in Latina, Lazio, for large families or two families together: 4 bathrooms, private garden, games room, 8 bikes. Pets welcome. Between Rome and the coast.',
  kicker='Families · Children · Pets · Bikes', h1='A villa for the whole family',
  lead='Villa Brando is a private family holiday villa near Rome: 450 m² in Latina reserved for you alone, with 4 bedrooms, 4 bathrooms and a private garden, between Rome, Sabaudia and Circeo.',
  actions=[('Check availability', f'{P}/en/book/'), ('Message us on WhatsApp', WA)],
  hero_alt='Exterior view of Villa Brando with patio and garden',
  two_eyebrow='Two families, one villa', two_h='Holiday home for two families near Rome',
  two_p=['Room for everyone without giving up privacy: 4 bedrooms and 4 bathrooms mean no morning queues, even when two families or several generations travel together.', 'Everyone meets in the living rooms, the large dining room or the garden, and the equipped kitchen makes cooking for the whole group easy. Bedrooms are made up according to the number and make-up of the group.'],
  two_items=['Entire 450 m² villa, up to 9 guests', '4 double beds, 2 extra single beds and 1 cot', '4 bathrooms, 2 with hydromassage shower', '3 living rooms and a large dining room', 'Equipped kitchen and washing machine', '2 parking spaces'],
  two_img='villa-dining-room-bright.webp', two_alt='Bright dining room at Villa Brando',
  kids_eyebrow='Holidays with children', kids_h='Games indoors and out',
  kids_p=['A games room all to yourselves, with a table tennis table, Nintendo Wii with Balance Board, a dartboard, a blackboard and a corner for the little ones.', 'In the garden there is a swing and a slide; for small children there is a cot, two play mats and a play tunnel.'],
  kids_img='leisure/games-room-kids-table.webp', kids_alt='Kids’ corner with a small table, colourful chairs and toys',
  more_eyebrow='Pets, bikes and the area', more_h='A holiday spent outdoors',
  more=[('Holidays with your dog', 'A pet-friendly holiday villa in Lazio: small, well-behaved pets are welcome on prior notice, for an extra fee. Walks lead from the villa towards the sea and Lake Fogliano.'),
        ('By bike', '8 bicycles available, free for stays of 7 nights or more. The nearby cycle path takes you to the sea and Lake Fogliano.'),
        ('The coast', 'Lido di Latina is about a 5-minute drive; the beaches of Sabaudia, San Felice Circeo and Terracina about 20 minutes: a four-bedroom holiday villa near the Italian coast.'),
        ('Rome and the villages', 'Rome is about 35 minutes by train from Latina station, which is about 20 minutes by car from the villa. Nearby are the Garden of Ninfa, Sermoneta and Circeo National Park.')],
  faq_eyebrow='FAQ', faq_h='Families and pets: your questions',
  faq=[('Is Villa Brando suitable for two families?', 'Yes. The villa is for exclusive use and has 4 bedrooms and 4 bathrooms, generous living spaces and a private garden: it sleeps up to 9 people.'),
       ('What is there for children?', 'A games room with table tennis, Nintendo Wii and darts, a kids’ corner, a swing and slide in the garden; for little ones a cot, play mats and a play tunnel.'),
       ('Are dogs and other pets allowed?', 'Yes, small and well-behaved pets are welcome on prior notice, for an extra fee.'),
       ('Are the bikes included?', 'The villa provides 8 bicycles, free for stays of 7 nights or more.'),
       ('Can we stay over New Year’s Eve or other holidays?', 'Yes. Villa Brando is ideal for families and groups of friends who want to spend holidays and special occasions together, within the authorised capacity and the house rules. Outside guests or organised events require prior authorisation.'),
       ('What is the minimum stay?', 'The minimum stay is 3 nights; the villa is always rented as a whole.')],
  band_h='Your next holiday together', band_p='Check the free dates and book directly with us.', band_btn='Check availability', band_href=f'{P}/en/book/',
  faq_link_text='Families and pets'),
}

def family_page(lang):
    L = FAM[lang]; other = 'en' if lang == 'it' else 'it'
    head, foot = tmpl(lang)
    url = f'{DOMAIN}/{lang}/{L["path"]}/'
    alts = [(lang, url), (other, f'{DOMAIN}/{other}/{L["other"]}/'), ('x-default', f'{DOMAIN}/it/famiglie/')]
    h = set_head(head, L['title'], L['desc'], url, alts, lang, 'garden-front.webp', faq_ld(lang, url, L['faq']))
    h = re.sub(r'(<div class="cv-lang">.*?<a href=")[^"]*(")', lambda m: m.group(1) + f'{P}/{other}/{L["other"]}/' + m.group(2), h, count=1, flags=re.S)
    main = (hero('home-teaser-exterior-1.webp', L['hero_alt'], L['kicker'], L['h1'], L['lead'], L['actions'])
            + editorial(L['two_eyebrow'], L['two_h'], [esc(p) for p in L['two_p']], L['two_items'], L['two_img'], L['two_alt'], cream=True)
            + editorial(L['kids_eyebrow'], L['kids_h'], [esc(p) for p in L['kids_p']], [], L['kids_img'], L['kids_alt'])
            + cards(L['more_eyebrow'], L['more_h'], '', [(t, esc(d)) for t, d in L['more']], cream=True)
            + faq_sec(L['faq_eyebrow'], L['faq_h'], L['faq'], cream=False)
            + band(L['band_h'], L['band_p'], L['band_btn'], L['band_href']))
    return h + '<main class="cv-biz">' + main + '</main>' + foot

# ---------------------------------------------------------------- Tedesco e olandese (pagina unica per lingua)
INT = {
 'de': dict(title='Ferienvilla in Latium bei Rom – Villa Brando',
  desc='Private Ferienvilla in Latina zwischen Rom und der Küste: vier Schlafzimmer, vier Bäder, Garten, Spielzimmer und acht Fahrräder. Haustiere willkommen. Mindestaufenthalt 3 Nächte.',
  nav=[('/villa-brando-v2/elegance/en/', 'Home'), ('#villa', 'Die Villa'), ('#familien', 'Familien'), ('#lage', 'Lage'), ('#buchen', 'Buchen')], book='Verfügbarkeit',
  kicker='Latina · Rom · Sabaudia · Circeo', h1='Ferienvilla für Familien bei Rom',
  lead='Villa Brando ist eine großzügige private Ferienvilla in Latina, zwischen Rom und der Küste von Sabaudia und San Felice Circeo. Mit vier Schlafzimmern, vier Badezimmern, einem privaten Garten, einem Spielzimmer und acht Fahrrädern bietet sie viel Platz für Familien und gemeinsam reisende Freunde. Auch Haustiere sind willkommen. Die Villa steht den Gästen zur alleinigen Nutzung zur Verfügung.',
  cta=('Verfügbarkeit prüfen', 'WhatsApp'), hero_alt='Außenansicht der Villa Brando mit Terrasse und Garten',
  villa_eyebrow='Die Villa', villa_h='Ferienvilla für zwei Familien',
  villa_p=['450 m² nur für Ihre Gruppe: Wer mit zwei Familien oder mehreren Generationen reist, hat genug Raum für gemeinsame Momente und für Ruhe. Vier Bäder bedeuten keine Warteschlangen am Morgen.'],
  villa_items=['Ganze Villa mit 450 m², bis zu 9 Gäste', '4 Doppelbetten, 2 zusätzliche Einzelbetten, 1 Babybett', '4 Badezimmer, 2 davon mit Whirlpool-Dusche', '3 Wohnzimmer und ein großes Esszimmer', 'Ausgestattete Küche und Waschmaschine', 'WLAN, Klimaanlage, 2 Parkplätze'],
  villa_alt='Helles Esszimmer der Villa Brando',
  fam_eyebrow='Familien, Kinder und Hunde', fam_h='Ferienhaus mit Garten in Italien',
  fam=[('Für Kinder', 'Spielzimmer mit Tischtennisplatte, Nintendo Wii, Dartscheibe und Kinderecke; im Garten Schaukel und Rutsche, für die Kleinsten ein Babybett, Spielmatten und ein Spieltunnel.'),
       ('Ferienhaus mit Hund in Latium', 'Kleine, gut erzogene Haustiere sind nach vorheriger Absprache gegen Aufpreis willkommen.'),
       ('Mit dem Fahrrad', 'Acht Fahrräder stehen bereit, bei Aufenthalten ab 7 Nächten kostenlos. Über den nahen Radweg erreichen Sie das Meer und den Fogliano-See.'),
       ('Privater Garten', 'Ein privater Garten mit Terrassen, Sitzplätzen und Liegestühlen für entspannte Stunden im Freien.')],
  loc_eyebrow='Lage', loc_h='Zwischen Rom und dem Meer',
  loc=[('Meer', 'Lido di Latina liegt etwa 5 Autominuten entfernt, die Strände von Sabaudia, San Felice Circeo und Terracina etwa 20 Minuten.'),
       ('Rom', 'Mit dem Zug in etwa 35 Minuten vom Bahnhof Latina, der etwa 20 Autominuten von der Villa entfernt ist.'),
       ('Natur und Dörfer', 'Der Garten von Ninfa, Sermoneta und der Circeo-Nationalpark liegen in der Nähe.')],
  book_eyebrow='Buchen', book_h='Direkt buchen', book_p='Mindestaufenthalt 3 Nächte; die Villa wird immer vollständig vermietet. Freie Termine sehen Sie im Buchungssystem, Fragen beantworten wir per WhatsApp oder E-Mail.',
  faq_h='Häufige Fragen', faq=[('Können wir Silvester oder andere Feiertage in der Villa verbringen?', 'Ja. Die Villa Brando ist ideal für Familien und Freundesgruppen, die Feiertage und besondere Anlässe gemeinsam verbringen möchten – im Rahmen der zulässigen Gästezahl und der Hausregeln.'),
       ('Dürfen wir einen Geburtstag oder einen besonderen Anlass feiern?', 'Ja, wenn die Feier den gebuchten Gästen vorbehalten ist und die Hausregeln eingehalten werden. Externe Gäste oder organisierte Veranstaltungen bedürfen der vorherigen Genehmigung.'),
       ('Kann man eine private Veranstaltung oder Dreharbeiten organisieren?', 'Anfragen für private Veranstaltungen, Foto- und Filmproduktionen werden gesondert geprüft und sind nicht in einer normalen Buchung enthalten. Schreiben Sie uns, was Sie planen.')],
  book_btn='Freie Termine ansehen', mail='E-Mail schreiben', more='Mehr Fotos und Informationen auf Englisch', foot_text='Ganze Villa zur alleinigen Nutzung, mit Garten und Fahrrädern.', foot_h=('Kontakt', 'Mehr'), privacy='Datenschutz (Englisch)', chan=('Direkt buchen', 'Auf Booking.com buchen', 'Auf Airbnb buchen'), mobile=('WhatsApp', 'Buchen')),
 'nl': dict(title='Privé vakantievilla in Lazio nabij Rome – Villa Brando',
  desc='Ruime privévilla in Latina, tussen Rome en de kust: vier slaapkamers, vier badkamers, privétuin, speelkamer en acht fietsen. Huisdieren welkom. Minimaal verblijf 3 nachten.',
  nav=[('/villa-brando-v2/elegance/en/', 'Home'), ('#villa', 'De villa'), ('#gezinnen', 'Gezinnen'), ('#ligging', 'Ligging'), ('#boeken', 'Boeken')], book='Beschikbaarheid',
  kicker='Latina · Rome · Sabaudia · Circeo', h1='Vakantievilla voor gezinnen nabij Rome',
  lead='Villa Brando is een ruime privévakantievilla in Latina, tussen Rome en de kust van Sabaudia en San Felice Circeo. Met vier slaapkamers, vier badkamers, een privétuin, een speelkamer en acht fietsen is de villa geschikt voor grote gezinnen en twee gezinnen die samen op vakantie gaan. Huisdieren zijn welkom. De gasten beschikken exclusief over de gehele villa.',
  cta=('Beschikbaarheid bekijken', 'WhatsApp'), hero_alt='Buitenaanzicht van Villa Brando met terras en tuin',
  villa_eyebrow='De villa', villa_h='Vakantievilla voor twee gezinnen in Italië',
  villa_p=['450 m² alleen voor uw groep: wie met twee gezinnen of meerdere generaties reist, heeft ruimte om samen te zijn én om tot rust te komen. Vier badkamers betekenen geen wachtrijen in de ochtend.'],
  villa_items=['Hele villa van 450 m², tot 9 gasten', '4 tweepersoonsbedden, 2 extra eenpersoonsbedden, 1 babybedje', '4 badkamers, waarvan 2 met hydromassagedouche', '3 woonkamers en een grote eetkamer', 'Uitgeruste keuken en wasmachine', 'Wifi, airconditioning, 2 parkeerplaatsen'],
  villa_alt='Lichte eetkamer van Villa Brando',
  fam_eyebrow='Gezinnen, kinderen en honden', fam_h='Vakantiehuis met tuin nabij Rome',
  fam=[('Voor kinderen', 'Speelkamer met pingpongtafel, Nintendo Wii, dartbord en kinderhoek; in de tuin een schommel en glijbaan, voor de kleinsten een babybedje, speelkleden en een speeltunnel.'),
       ('Vakantiehuis met hond in Lazio', 'Kleine, goed opgevoede huisdieren zijn welkom na voorafgaand overleg, tegen een toeslag.'),
       ('Op de fiets', 'Acht fietsen staan klaar, gratis bij een verblijf van 7 nachten of langer. Via het nabije fietspad bereikt u de zee en het Fogliano-meer.'),
       ('Privétuin', 'Een privétuin met terrassen, zitjes en ligstoelen om buiten te ontspannen.')],
  loc_eyebrow='Ligging', loc_h='Tussen Rome en de zee',
  loc=[('Zee', 'Lido di Latina ligt op ongeveer 5 minuten rijden, de stranden van Sabaudia, San Felice Circeo en Terracina op ongeveer 20 minuten.'),
       ('Rome', 'Met de trein in ongeveer 35 minuten vanaf station Latina, dat op ongeveer 20 minuten rijden van de villa ligt.'),
       ('Natuur en dorpjes', 'De Tuin van Ninfa, Sermoneta en het Nationaal Park Circeo liggen dichtbij.')],
  book_eyebrow='Boeken', book_h='Rechtstreeks boeken', book_p='Minimaal verblijf 3 nachten; de villa wordt altijd in zijn geheel verhuurd. Vrije data ziet u in het boekingssysteem, vragen beantwoorden we via WhatsApp of e-mail.',
  faq_h='Veelgestelde vragen', faq=[('Kunnen we oud en nieuw of andere feestdagen in de villa doorbrengen?', 'Ja. Villa Brando is ideaal voor gezinnen en vriendengroepen die samen feestdagen en bijzondere gelegenheden willen doorbrengen, binnen het toegestane aantal gasten en de huisregels.'),
       ('Mogen we een verjaardag of bijzondere gelegenheid vieren?', 'Ja, als het feest voorbehouden is aan de gasten die de villa hebben geboekt en de huisregels worden nageleefd. Externe gasten of georganiseerde evenementen vereisen voorafgaande toestemming.'),
       ('Kan ik een privé-evenement of opnames organiseren?', 'Aanvragen voor privé-evenementen, foto- en filmproducties worden apart beoordeeld en zijn niet inbegrepen bij een normale boeking. Laat ons weten wat u van plan bent.')],
  book_btn='Vrije data bekijken', mail='E-mail sturen', more='Meer foto’s en informatie in het Engels', foot_text='Hele villa voor exclusief gebruik, met tuin en fietsen.', foot_h=('Contact', 'Meer'), privacy='Privacy (Engels)', chan=('Direct boeken', 'Boeken via Booking.com', 'Boeken via Airbnb'), mobile=('WhatsApp', 'Boeken')),
}
BOOK = 'https://direct-book.com/properties/villabrando?locale=en&currency=EUR'

def intl_page(lang):
    L = INT[lang]
    head, _ = tmpl('en')
    url = f'{DOMAIN}/{lang}/'
    alts = [('it', f'{DOMAIN}/it/'), ('en', f'{DOMAIN}/en/'), ('de', f'{DOMAIN}/de/'), ('nl', f'{DOMAIN}/nl/'), ('x-default', f'{DOMAIN}/')]
    h = set_head(head, L['title'], L['desc'], url, alts, lang, 'garden-front.webp', lodging_ld(lang, url, L['desc']) + faq_ld(lang, url, L['faq']))
    nav = ''.join(f'<a href="{href}">{t}</a>' for href, t in L['nav'])
    h = re.sub(r'<nav class="cv-links" data-menu[^>]*>.*?</nav>', f'<nav class="cv-links" data-menu>{nav}</nav>', h, flags=re.S)
    other = 'nl' if lang == 'de' else 'de'
    names = {'it': 'Italiano', 'en': 'English', 'de': 'Deutsch', 'nl': 'Nederlands'}
    sel = '<span>/</span>'.join(f'<strong>{l.upper()}</strong>' if l == lang else f'<a href="{P}/{l}/" hreflang="{l}" lang="{l}" title="{names[l]}">{l.upper()}</a>' for l in ['it', 'en', 'de', 'nl'])
    h = re.sub(r'<div class="cv-lang">.*?</div>', f'<div class="cv-lang">{sel}</div>', h, count=1, flags=re.S)
    h = re.sub(r'(<a class="cv-button" href=")[^"]*(">)[^<]*(</a><button class="cv-menu")', lambda m: m.group(1) + BOOK + '" target="_blank" rel="noopener' + m.group(2) + L['book'] + m.group(3), h, count=1)
    h = h.replace(f'<a href="{P}/en/"><img class="cv-brand-logo"', f'<a href="{P}/{lang}/"><img class="cv-brand-logo"', 1)
    ids = [x[0][1:] for x in L['nav'] if x[0].startswith('#')]
    villa = editorial(L['villa_eyebrow'], L['villa_h'], [esc(p) for p in L['villa_p']], L['villa_items'], 'villa-dining-room-bright.webp', L['villa_alt'], cream=True).replace('<section class="cv-section cream">', f'<section class="cv-section cream" id="{ids[0]}">', 1)
    fam = cards(L['fam_eyebrow'], L['fam_h'], '', [(t, esc(d)) for t, d in L['fam']]).replace('<section class="cv-section">', f'<section class="cv-section" id="{ids[1]}">', 1)
    loc = cards(L['loc_eyebrow'], L['loc_h'], '', [(t, esc(d)) for t, d in L['loc']], cream=True).replace('<section class="cv-section cream">', f'<section class="cv-section cream" id="{ids[2]}">', 1).replace('cv-biz-grid', 'cv-biz-grid cv-biz-grid-3')
    book = (f'<section class="cv-section" id="{ids[3]}"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["book_eyebrow"]}</p><h2 class="cv-heading">{L["book_h"]}</h2><p class="cv-biz-sub">{esc(L["book_p"])}</p>'
            f'<div class="cv-biz-hero-actions cv-biz-center"><a class="cv-button" href="{BOOK}" target="_blank" rel="noopener">{L["book_btn"]}</a><a class="cv-button outline cv-biz-dark" href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a class="cv-button outline cv-biz-dark" href="mailto:villabrando.italy@gmail.com">{L["mail"]}</a></div>'
            f'<p class="cv-biz-note"><a href="{P}/en/">{L["more"]}</a></p></div></div></section>')
    main = hero('home-teaser-exterior-1.webp', L['hero_alt'], L['kicker'], L['h1'], L['lead'], [(L['cta'][0], BOOK), (L['cta'][1], WA)]) + villa + fam + loc + book + faq_sec('FAQ', L['faq_h'], L['faq'])
    foot = (f'<footer class="cv-full-footer"><div class="cv-wrap"><div class="cv-footer-grid"><div><img class="cv-footer-logo" src="{A}/official/villa-brando-logo.png" alt="Villa Brando"><p>{L["foot_text"]}</p></div>'
            f'<div><h3>{L["foot_h"][0]}</h3><a href="tel:+393519768732">+39 351 976 8732</a><a href="mailto:villabrando.italy@gmail.com">E-mail</a><a href="{WA}">WhatsApp</a></div>'
            f'<div><h3>{L["book_eyebrow"]}</h3><a href="{BOOK}" target="_blank" rel="noopener">{L["chan"][0]}</a><a href="https://www.booking.com/hotel/it/villa-brando-luxury-holiday-home.{lang}.html" target="_blank" rel="noopener">{L["chan"][1]}</a><a href="https://www.airbnb.{lang}/rooms/51818212" target="_blank" rel="noopener">{L["chan"][2]}</a></div>'
            f'<div><h3>{L["foot_h"][1]}</h3><a href="{P}/en/">English</a><a href="{P}/it/">Italiano</a><a href="{P}/en/privacy/">{L["privacy"]}</a></div></div><div class="cv-legal">CIN IT059011C27L4KEECL</div></div></footer>'
            f'<div class="cv-mobile-bar"><a href="{WA}">{L["mobile"][0]}</a><a href="{BOOK}" target="_blank" rel="noopener">{L["mobile"][1]}</a></div>')
    _, en_foot = tmpl('en')
    scripts = en_foot[en_foot.find('<script'):]
    return h + '<main class="cv-biz">' + main + '</main>' + foot + scripts

out = {'it/famiglie': family_page('it'), 'en/families': family_page('en'), 'de': intl_page('de'), 'nl': intl_page('nl')}
for path, page in out.items():
    f = os.path.join(ROOT, 'elegance', path, 'index.html')
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(page)
    print('scritto', f)
