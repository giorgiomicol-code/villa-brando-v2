#!/usr/bin/env python3
"""Villa Brando — genera le pagine "Business Stay" (IT/EN) e le pagine di destinazione per Google Ads.
Uso: python3 tools/make_business.py
Scrive:
  elegance/it/business-stay/index.html              pagina principale (indicizzabile)
  elegance/en/business-stay/index.html
  elegance/it/business-stay/preventivo/index.html   pagina per Google Ads (noindex, canonical alla principale)
  elegance/en/business-stay/quote/index.html
Intestazione e piè di pagina sono presi dalla pagina "Richieste speciali", così restano identici al resto del sito.
Nessuna tariffa: solo preventivi. I testi usano soltanto informazioni approvate da Giorgio o già presenti sul sito.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = '/villa-brando-v2/elegance'
A = '/villa-brando-v2/assets'
DOMAIN = 'https://www.villabrando.com'
CSS_V = '67'
RQ_V = '3'

T = {
 'it': {
  'lang': 'it', 'other': 'en', 'locale': 'it_IT', 'tmpl': 'it/richieste', 'slug': 'business-stay', 'landing': 'business-stay/preventivo',
  'title': 'Alloggi per trasferte di lavoro a Latina | Villa Brando',
  'desc': 'Villa esclusiva per professionisti e team in trasferta a Latina. Quattro camere, quattro bagni, Wi-Fi, parcheggio e cucina. Preventivi per 7, 14 e 28 notti.',
  'l_title': 'Alloggio per trasferte aziendali a Latina | Villa Brando Business Stay',
  'l_desc': 'Villa privata di 450 m² a Latina, riservata al vostro team: 4 camere, 4 bagni, area ufficio, Wi-Fi, 2 posti auto. Soggiorni di 7, 14 e 28 notti: chiedi un preventivo.',
  'kicker': 'Trasferte aziendali · Soggiorni lunghi · Latina',
  'h1': 'Villa Brando Business Stay',
  'lead': 'Una residenza privata di 450 m² a Latina, riservata solo al vostro gruppo: per dirigenti, professionisti, tecnici specializzati, consulenti e team aziendali in trasferta.',
  'l_kicker': 'Villa Brando Business Stay · Latina',
  'l_h1': 'Alloggio per trasferte aziendali a Latina',
  'l_lead': 'Una villa privata di 450 m² riservata solo al vostro team, vicina alle aree produttive e ai poli farmaceutici del territorio. Soggiorni di 7, 14 e 28 notti su preventivo.',
  'cta': 'Richiedi un preventivo', 'wa': 'Scrivi su WhatsApp',
  'pos_h': 'Soggiorni aziendali a Latina – Quattro camere, una villa esclusiva per tutto il team', 'pos_p': 'Villa Brando offre una soluzione residenziale di livello superiore per ingegneri, consulenti, tecnici e professionisti in trasferta nel distretto industriale e farmaceutico pontino. Quattro camere, quattro bagni, cucina attrezzata, Wi‑Fi, parcheggio privato e ampi spazi comuni. Preventivi personalizzati per soggiorni di 7, 14 o 28 notti.',
  'why_eyebrow': 'Perché una villa', 'why_h': 'Più spazio, più privacy, più tempo per sé',
  'why_p': 'Dopo una giornata in stabilimento, in cantiere o in riunione, il vostro team rientra in una casa vera: ognuno ha il suo spazio, si lavora con calma e ci si ritrova a tavola. Nessuna hall, nessun corridoio condiviso con altri ospiti.',
  'why': [
    ('Uso esclusivo', 'La villa intera è riservata al vostro gruppo per tutto il soggiorno: nessun altro ospite, massima riservatezza.'),
    ('Spazi per lavorare', 'Area ufficio con stampante, Wi‑Fi gratuito, 3 saloni e una grande sala da pranzo per riunioni informali e cene di lavoro.'),
    ('Autonomia', 'Cucina completamente attrezzata e lavatrice: ideale per chi resta una o più settimane.'),
    ('Tempo libero', 'Giardino privato di 500 m², 8 biciclette e una sala giochi con ping‑pong per staccare a fine giornata.'),
  ],
  'feat_eyebrow': 'La villa', 'feat_h': 'Cosa trovate a Villa Brando',
  'feat': ['Villa intera di 450 m² su tre livelli', '4 camere matrimoniali e 4 bagni, fino a 9 ospiti', 'Giardino privato e recintato di 500 m²', 'Area ufficio con stampante', 'Wi‑Fi gratuito', 'Cucina completamente attrezzata e lavatrice', 'Aria condizionata nelle camere e nel salone', '2 posti auto', '8 biciclette, gratuite da 7 notti in su, e sala giochi', 'Lenzuola, asciugamani e kit bagno inclusi', 'Accoglienza di persona e assistenza su WhatsApp', 'Soggiorno minimo di 3 notti'],
  'rooms_note': 'Le camere vengono preparate in base al numero e alla composizione del gruppo.',
  'area_eyebrow': 'Il territorio', 'area_h': 'Vicina ai poli produttivi e farmaceutici',
  'area_p': 'La provincia di Latina è uno dei principali poli farmaceutici italiani, con stabilimenti tra Latina, Aprilia, Cisterna e Sermoneta. Villa Brando si trova a Latina, in un quartiere residenziale vicino al centro, e le principali aree produttive del territorio si raggiungono in auto.',
  'area': [
    ('Latina Scalo', 'Agglomerato industriale e stazione ferroviaria sulla linea Roma–Napoli, a circa 20 minuti in auto dalla villa. Qui ha sede BSP Pharmaceuticals, specializzata nello sviluppo e nella produzione di farmaci oncologici.'),
    ('Borgo San Michele', 'Stabilimento farmaceutico di Johnson & Johnson Innovative Medicine (Janssen), tra i più grandi del territorio.'),
    ('Campoverde di Aprilia', 'Polo produttivo di AbbVie, con impianti di produzione e confezionamento di farmaci e di sintesi chimica.'),
    ('Cisterna di Latina e Mazzocchio', 'Agglomerati industriali del Consorzio Industriale del Lazio, a nord e a sud-est di Latina.'),
    ('Sermoneta', 'Stabilimenti di chimica farmaceutica, tra cui quello di Alfasigma, ai piedi dei Monti Lepini.'),
    ('Borgo Sabotino', 'Ex centrale nucleare di Latina, in fase di smantellamento da parte di Sogin.'),
    ('Roma', 'In treno in circa 35 minuti dalla stazione di Latina, che dista circa 20 minuti in auto dalla villa.'),
  ],
  'area_note': 'Le aziende sono citate solo per indicare le aree produttive vicine: Villa Brando non ha rapporti commerciali con esse.',
  'dur_eyebrow': 'Soggiorni aziendali', 'dur_h': '7, 14 o 28 notti, su misura',
  'dur_p': 'Prepariamo un preventivo dedicato in base a durata, numero di persone e servizi richiesti. Sono possibili anche durate diverse, a partire da 3 notti.',
  'dur': [
    ('7 notti', 'Una settimana', 'Per sopralluoghi, avviamenti, audit e trasferte brevi.'),
    ('14 notti', 'Due settimane', 'Per progetti, formazione e squadre che si alternano.'),
    ('28 notti', 'Un mese', 'Per incarichi lunghi: pulizie intermedie e cambio biancheria si concordano nel preventivo.'),
  ],
  'dur_cta': 'Richiedi il preventivo',
  'how_eyebrow': 'Come funziona', 'how_h': 'Dal preventivo all’arrivo',
  'how': [
    ('Richiesta', 'Compilate il modulo con date, numero di persone e durata, oppure scriveteci su WhatsApp.'),
    ('Proposta', 'Vi rispondiamo con disponibilità e preventivo su misura per la vostra azienda.'),
    ('Arrivo', 'All’arrivo il team viene accolto di persona; durante il soggiorno siamo raggiungibili su WhatsApp.'),
  ],
  'form_eyebrow': 'Preventivo aziendale', 'form_h': 'Richiedi un preventivo',
  'form_intro': 'Indicateci le esigenze della vostra trasferta: vi rispondiamo con disponibilità e preventivo. Non pubblichiamo tariffe fisse, perché ogni soggiorno aziendale è diverso.',
  'f': {'company': 'Azienda', 'name': 'Referente', 'role': 'Ruolo', 'email': 'Email', 'phone': 'Telefono / WhatsApp', 'guests': 'Persone che soggiornano', 'duration': 'Durata', 'dur_opts': ['7 notti', '14 notti', '28 notti', 'Altra durata'], 'dates': 'Date', 'arrival': 'Arrivo', 'departure': 'Partenza', 'flex': 'Date flessibili', 'needs': 'Esigenze di lavoro e servizi', 'needs_ph': 'es. postazioni di lavoro, pulizie intermedie, cambio biancheria, parcheggio', 'notes': 'Note', 'optional': 'facoltativo', 'privacy': 'Ho letto l’<a href="%s/it/privacy/">informativa privacy</a> e acconsento all’uso dei dati per rispondere alla richiesta.' % P, 'send': 'Invia la richiesta', 'subject': 'Richiesta preventivo Business Stay'},
  'rq': {'send': 'Invia la richiesta', 'sending': 'Invio in corso…', 'ok_title': 'Grazie, richiesta inviata!', 'ok_text': 'Ti risponderemo al più presto con disponibilità e preventivo. Se vuoi, invia lo stesso riepilogo anche su WhatsApp: basta premere il pulsante e poi Invia.', 'err_text': 'Non è stato possibile inviare il modulo. Invia il riepilogo su WhatsApp o per email: è già scritto.', 'wa': 'Invia anche su WhatsApp', 'wa_only': 'Invia su WhatsApp'},
  'mail': 'Invia per email',
  'faq_eyebrow': 'Domande frequenti', 'faq_h': 'Business Stay: le risposte',
  'faq': [
    ('Villa Brando è adatta a soggiorni di lavoro?', 'Sì. La villa è in uso esclusivo e ha un’area ufficio con stampante, Wi‑Fi gratuito, 4 camere e 4 bagni: è pensata anche per dirigenti, professionisti, tecnici e team aziendali in trasferta nella zona di Latina.'),
    ('Quante persone può ospitare?', 'Fino a 9 ospiti, in 4 camere matrimoniali con 4 bagni. Le camere vengono preparate in base al numero e alla composizione del gruppo.'),
    ('Si possono prenotare soggiorni di 7, 14 o 28 notti?', 'Sì. Il soggiorno minimo è di 3 notti; per 7, 14 e 28 notti o per durate diverse prepariamo un preventivo su misura, con pulizie intermedie e cambio biancheria da concordare.'),
    ('La villa ha posti auto?', 'Sì, la villa dispone di 2 posti auto.'),
    ('Dove si trova rispetto alle aree industriali?', 'Villa Brando è a Latina, in Via Torino 19, in un quartiere residenziale vicino al centro. Le principali aree produttive del territorio, come Latina Scalo, Borgo San Michele, Cisterna di Latina, Campoverde di Aprilia e Mazzocchio, si raggiungono in auto.'),
    ('Quanto costa un soggiorno aziendale?', 'Non pubblichiamo tariffe fisse: il preventivo dipende da durata, numero di persone e servizi richiesti. Compilate il modulo o scriveteci su WhatsApp e vi rispondiamo con una proposta.'),
  ],
  'band_h': 'Il vostro team, a casa', 'band_p': 'Raccontateci la vostra trasferta: vi rispondiamo con disponibilità e preventivo.',
  'more': 'Scopri Villa Brando Business Stay',
  'crumb_home': 'Home',
  'service_type': 'Alloggio per trasferte aziendali e soggiorni lunghi',
 },
 'en': {
  'lang': 'en', 'other': 'it', 'locale': 'en_GB', 'tmpl': 'en/requests', 'slug': 'business-stay', 'landing': 'business-stay/quote',
  'title': 'Business Accommodation in Latina, Italy | Villa Brando',
  'desc': 'Private villa for business travellers and technical teams. Four bedrooms, four bathrooms, Wi-Fi, parking and kitchen. Tailored 7, 14 and 28-night stays.',
  'l_title': 'Corporate accommodation in Latina, Italy | Villa Brando Business Stay',
  'l_desc': 'A 450 m² private villa in Latina reserved for your team: 4 bedrooms, 4 bathrooms, office area, Wi-Fi, 2 parking spaces. Stays of 7, 14 and 28 nights: request a quote.',
  'kicker': 'Corporate travel · Long stays · Latina',
  'h1': 'Villa Brando Business Stay',
  'lead': 'A 450 m² private residence in Latina, reserved for your group only: for executives, professionals, specialised technicians, consultants and corporate teams on assignment.',
  'l_kicker': 'Villa Brando Business Stay · Latina',
  'l_h1': 'Corporate accommodation in Latina',
  'l_lead': 'A 450 m² private villa reserved for your team only, close to the area’s industrial and pharmaceutical hubs. Stays of 7, 14 and 28 nights on request.',
  'cta': 'Request a quote', 'wa': 'Message us on WhatsApp',
  'pos_h': 'Corporate accommodation in Latina – Four bedrooms, one exclusive villa for your entire team', 'pos_p': 'Villa Brando offers spacious private accommodation for engineers, consultants, project teams and professionals working in the Latina industrial and pharmaceutical district. Four bedrooms, four bathrooms, a fully equipped kitchen, Wi‑Fi, private parking and generous living spaces make it suitable for extended business stays. Tailored quotations are available for stays of 7, 14 or 28 nights.',
  'why_eyebrow': 'Why a villa', 'why_h': 'More space, more privacy, more time to yourself',
  'why_p': 'After a day at the plant, on site or in meetings, your team comes back to a real home: everyone has their own space, work is calm and the day ends around one table. No lobby, no corridors shared with other guests.',
  'why': [
    ('Exclusive use', 'The whole villa is reserved for your group for the entire stay: no other guests, complete privacy.'),
    ('Space to work', 'Office area with printer, free Wi‑Fi, 3 living rooms and a large dining room for informal meetings and working dinners.'),
    ('Independence', 'Fully equipped kitchen and washing machine: ideal for stays of one week or more.'),
    ('Downtime', 'A 500 m² private garden, 8 bicycles and a games room with table tennis to switch off after work.'),
  ],
  'feat_eyebrow': 'The villa', 'feat_h': 'What you’ll find at Villa Brando',
  'feat': ['Entire 450 m² villa on three levels', '4 double bedrooms and 4 bathrooms, up to 9 guests', '500 m² private, fenced garden', 'Office area with printer', 'Free Wi‑Fi', 'Fully equipped kitchen and washing machine', 'Air conditioning in the bedrooms and living room', '2 parking spaces', '8 bicycles, free for stays of 7 nights or more, and games room', 'Bed linen, towels and toiletries included', 'Personal welcome and WhatsApp assistance', 'Minimum stay of 3 nights'],
  'rooms_note': 'Bedrooms are made up according to the number and make-up of the group.',
  'area_eyebrow': 'The area', 'area_h': 'Close to industrial and pharmaceutical hubs',
  'area_p': 'The province of Latina is one of Italy’s main pharmaceutical hubs, with plants around Latina, Aprilia, Cisterna and Sermoneta. Villa Brando is in Latina, in a residential neighbourhood near the town centre, and the area’s main industrial zones are within reach by car.',
  'area': [
    ('Latina Scalo', 'Industrial area and railway station on the Rome–Naples line, about 20 minutes by car from the villa. Home to BSP Pharmaceuticals, specialised in developing and manufacturing oncology drugs.'),
    ('Borgo San Michele', 'Pharmaceutical plant of Johnson & Johnson Innovative Medicine (Janssen), one of the largest in the area.'),
    ('Campoverde di Aprilia', 'AbbVie production site, with pharmaceutical manufacturing, packaging and chemical synthesis plants.'),
    ('Cisterna di Latina and Mazzocchio', 'Industrial areas of the Consorzio Industriale del Lazio, north and south-east of Latina.'),
    ('Sermoneta', 'Pharmaceutical chemistry plants, including Alfasigma’s, at the foot of the Lepini mountains.'),
    ('Borgo Sabotino', 'The former Latina nuclear power plant, being decommissioned by Sogin.'),
    ('Rome', 'About 35 minutes by train from Latina station, which is about 20 minutes by car from the villa.'),
  ],
  'area_note': 'Companies are named only to show the nearby industrial areas: Villa Brando has no business relationship with them.',
  'dur_eyebrow': 'Corporate stays', 'dur_h': '7, 14 or 28 nights, tailored',
  'dur_p': 'We prepare a dedicated quote based on length of stay, number of people and services required. Other lengths are possible too, from 3 nights.',
  'dur': [
    ('7 nights', 'One week', 'For site visits, start-ups, audits and short assignments.'),
    ('14 nights', 'Two weeks', 'For projects, training and rotating teams.'),
    ('28 nights', 'One month', 'For long assignments: mid-stay cleaning and linen changes are agreed in the quote.'),
  ],
  'dur_cta': 'Request your quote',
  'how_eyebrow': 'How it works', 'how_h': 'From quote to arrival',
  'how': [
    ('Request', 'Fill in the form with dates, number of people and length of stay, or message us on WhatsApp.'),
    ('Proposal', 'We reply with availability and a quote tailored to your company.'),
    ('Arrival', 'Your team is welcomed in person on arrival; during the stay we are available on WhatsApp.'),
  ],
  'form_eyebrow': 'Corporate quote', 'form_h': 'Request a quote',
  'form_intro': 'Tell us what your trip needs and we’ll reply with availability and a quote. We don’t publish fixed rates, because every corporate stay is different.',
  'f': {'company': 'Company', 'name': 'Contact person', 'role': 'Role', 'email': 'Email', 'phone': 'Phone / WhatsApp', 'guests': 'People staying', 'duration': 'Length of stay', 'dur_opts': ['7 nights', '14 nights', '28 nights', 'Other length'], 'dates': 'Dates', 'arrival': 'Arrival', 'departure': 'Departure', 'flex': 'Flexible dates', 'needs': 'Work needs and services', 'needs_ph': 'e.g. workstations, mid-stay cleaning, linen changes, parking', 'notes': 'Notes', 'optional': 'optional', 'privacy': 'I have read the <a href="%s/en/privacy/">privacy notice</a> and agree to my data being used to answer this request.' % P, 'send': 'Send request', 'subject': 'Business Stay quote request'},
  'rq': {'send': 'Send request', 'sending': 'Sending…', 'ok_title': 'Thank you, request sent!', 'ok_text': 'We will reply as soon as possible with availability and a quote. If you like, send the same summary on WhatsApp too: just press the button and then Send.', 'err_text': 'The form could not be sent. Send the summary on WhatsApp or by email: it is already written.', 'wa': 'Also send on WhatsApp', 'wa_only': 'Send on WhatsApp'},
  'mail': 'Send by email',
  'faq_eyebrow': 'FAQ', 'faq_h': 'Business Stay: your questions',
  'faq': [
    ('Is Villa Brando suitable for business stays?', 'Yes. The villa is for exclusive use and has an office area with printer, free Wi‑Fi, 4 bedrooms and 4 bathrooms: it is designed for executives, professionals, technicians and corporate teams on assignment in the Latina area.'),
    ('How many people can stay?', 'Up to 9 guests, in 4 double bedrooms with 4 bathrooms. Bedrooms are made up according to the number and make-up of the group.'),
    ('Can we book stays of 7, 14 or 28 nights?', 'Yes. The minimum stay is 3 nights; for 7, 14 and 28 nights or other lengths we prepare a tailored quote, with mid-stay cleaning and linen changes to be agreed.'),
    ('Is there parking?', 'Yes, the villa has 2 parking spaces.'),
    ('Where is it in relation to the industrial areas?', 'Villa Brando is in Latina, at Via Torino 19, in a residential neighbourhood near the town centre. The area’s main industrial zones, such as Latina Scalo, Borgo San Michele, Cisterna di Latina, Campoverde di Aprilia and Mazzocchio, are within reach by car.'),
    ('How much does a corporate stay cost?', 'We don’t publish fixed rates: the quote depends on length of stay, number of people and services required. Fill in the form or message us on WhatsApp and we’ll reply with a proposal.'),
  ],
  'band_h': 'Your team, at home', 'band_p': 'Tell us about your trip: we’ll reply with availability and a quote.',
  'more': 'Discover Villa Brando Business Stay',
  'crumb_home': 'Home',
  'service_type': 'Corporate accommodation and long stays',
 },
}

def esc(s):
    return html.escape(s, quote=True)

def head_and_foot(L):
    src = open(os.path.join(ROOT, 'elegance', L['tmpl'], 'index.html'), encoding='utf-8').read()
    head = src[:src.find('<main')]
    foot = src[src.find('</main>') + len('</main>'):]
    # piè di pagina senza la seconda copia del link "Richieste speciali" e senza lo script dei moduli (lo aggiungiamo noi)
    foot = re.sub(r'<script src="[^"]*requests\.js[^"]*" defer></script>', '', foot)
    return head, foot

def build_head(L, head, kind):
    lang, other = L['lang'], L['other']
    if kind == 'main':
        path, title, desc = L['slug'], L['title'], L['desc']
        other_path = T[other]['slug']
        robots = ''
    else:
        path, title, desc = L['landing'], L['l_title'], L['l_desc']
        other_path = T[other]['landing']
        robots = '<meta name="robots" content="noindex,follow">'
    canon = f"{DOMAIN}/{lang}/{L['slug']}/"
    alt = (f'<link rel="canonical" href="{canon}">'
           + (f'<link rel="alternate" hreflang="{lang}" href="{DOMAIN}/{lang}/{L["slug"]}/"><link rel="alternate" hreflang="{other}" href="{DOMAIN}/{other}/{T[other]["slug"]}/"><link rel="alternate" hreflang="x-default" href="{DOMAIN}/it/business-stay/">' if kind == 'main' else ''))
    h = head
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', h)
    h = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{DOMAIN}/assets/official/villa-dining-room-bright.webp">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{canon}">', h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', h)
    h = re.sub(r'elegance-pages\.css\?v=\d+', f'elegance-pages.css?v={CSS_V}', h)
    h = h.replace('</head>', robots + alt + jsonld(L, kind) + '</head>')
    h = h.replace(f'<nav class="cv-links" data-menu><a href="{P}/{lang}/">', f'<nav class="cv-links" data-menu aria-label="{"Navigazione" if lang == "it" else "Navigation"}"><a href="{P}/{lang}/">', 1)
    h = h.replace(f'<a href="{P}/{lang}/business-stay/">Business Stay</a>', f'<a class="active" href="{P}/{lang}/business-stay/">Business Stay</a>', 1)
    # lingua: link all'altra versione
    h = re.sub(r'(<div class="cv-lang">.*?<a href=")[^"]*(">)', lambda m: m.group(1) + f'{P}/{other}/{other_path}/' + m.group(2), h, count=1, flags=re.S)
    return h

def jsonld(L, kind):
    lang = L['lang']
    url = f"{DOMAIN}/{lang}/{L['slug']}/"
    data = [{
        '@context': 'https://schema.org', '@type': 'Service', 'name': 'Villa Brando Business Stay',
        'serviceType': L['service_type'], 'description': L['desc'], 'url': url, 'inLanguage': lang,
        'areaServed': {'@type': 'AdministrativeArea', 'name': 'Provincia di Latina'},
        'provider': {'@type': 'LodgingBusiness', 'name': 'Villa Brando', 'url': f'{DOMAIN}/{lang}/', 'telephone': '+39 351 976 8732', 'email': 'villabrando.italy@gmail.com',
                     'address': {'@type': 'PostalAddress', 'streetAddress': 'Via Torino 19', 'addressLocality': 'Latina', 'addressRegion': 'LT', 'postalCode': '04100', 'addressCountry': 'IT'}},
        'audience': {'@type': 'BusinessAudience', 'audienceType': 'Dirigenti, professionisti, tecnici, consulenti e team aziendali' if lang == 'it' else 'Executives, professionals, technicians, consultants and corporate teams'},
    }]
    if kind == 'main':
        data.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang, 'url': url,
                     'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in L['faq']]})
        data.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': L['crumb_home'], 'item': f'{DOMAIN}/{lang}/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Business Stay', 'item': url}]})
    return ''.join('<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>' for d in data)

def form(L, sfx):
    f = L['f']; lang = L['lang']; i = lambda n: f'b-{n}-{lang}{sfx}'
    opt = f' <small>{f["optional"]}</small>'
    radios = ''.join(f'<label><input type="radio" name="duration" value="{esc(o)}"{" required" if k == 0 else ""}><span>{esc(o)}</span></label>' for k, o in enumerate(f['dur_opts']))
    rq = esc(json.dumps(L['rq'], ensure_ascii=False))
    return (f'<div class="cv-rq cv-biz-form" data-rq data-rq-strings="{rq}">'
      f'<form class="cv-rq-form" data-rq-form="business" data-subject="{esc(f["subject"])}">'
      f'<p class="cv-rq-intro">{esc(L["form_intro"])}</p>'
      f'<div class="cv-rq-grid">'
      f'<div class="cv-rq-field"><label for="{i("co")}">{f["company"]}</label><input id="{i("co")}" name="agency" type="text" required autocomplete="organization"></div>'
      f'<div class="cv-rq-field"><label for="{i("nm")}">{f["name"]}</label><input id="{i("nm")}" name="name" type="text" required autocomplete="name"></div>'
      f'<div class="cv-rq-field"><label for="{i("rl")}">{f["role"]}{opt}</label><input id="{i("rl")}" name="role" type="text" autocomplete="organization-title"></div>'
      f'<div class="cv-rq-field"><label for="{i("em")}">{f["email"]}</label><input id="{i("em")}" name="email" type="email" required autocomplete="email"></div>'
      f'<div class="cv-rq-field"><label for="{i("ph")}">{f["phone"]}</label><input id="{i("ph")}" name="phone" type="tel" required autocomplete="tel"></div>'
      f'<div class="cv-rq-field"><label for="{i("gu")}">{f["guests"]}</label><input id="{i("gu")}" name="guests" type="number" required min="1" max="9" inputmode="numeric"></div>'
      f'</div>'
      f'<fieldset class="cv-rq-set"><legend>{f["duration"]}</legend><div class="cv-rq-choice cv-rq-choice-wrap">{radios}</div></fieldset>'
      f'<fieldset class="cv-rq-set"><legend>{f["dates"]}</legend><div class="cv-rq-grid">'
      f'<div class="cv-rq-field"><label for="{i("ar")}">{f["arrival"]}</label><input id="{i("ar")}" name="arrival" type="date" required></div>'
      f'<div class="cv-rq-field"><label for="{i("de")}">{f["departure"]}{opt}</label><input id="{i("de")}" name="departure" type="date"></div>'
      f'</div><label class="cv-rq-check"><input type="checkbox" name="flexible" value="Sì"> <span>{f["flex"]}</span></label></fieldset>'
      f'<div class="cv-rq-field"><label for="{i("ne")}">{f["needs"]}{opt}</label><textarea id="{i("ne")}" name="needs" rows="3" placeholder="{esc(f["needs_ph"])}"></textarea></div>'
      f'<div class="cv-rq-field"><label for="{i("no")}">{f["notes"]}{opt}</label><textarea id="{i("no")}" name="notes" rows="3"></textarea></div>'
      f'<label class="cv-rq-privacy"><input type="checkbox" name="privacy" required> <span>{f["privacy"]}</span></label>'
      f'<input type="checkbox" name="botcheck" class="cv-rq-hp" tabindex="-1" autocomplete="off" aria-hidden="true">'
      f'<button class="cv-button" type="submit">{f["send"]}</button>'
      f'<div class="cv-rq-result" hidden role="status"><h3></h3><p></p><div class="cv-rq-actions"><a class="cv-button" data-rq-wa target="_blank" rel="noopener">{L["rq"]["wa"]}</a><a class="cv-rq-mail" data-rq-mail>{L["mail"]}</a></div></div>'
      f'</form></div>')

def hero(L, kind):
    k, h1, lead = (L['kicker'], L['h1'], L['lead']) if kind == 'main' else (L['l_kicker'], L['l_h1'], L['l_lead'])
    alt = 'Sala da pranzo luminosa di Villa Brando' if L['lang'] == 'it' else 'Bright dining room at Villa Brando'
    return (f'<section class="cv-page-hero cv-biz-hero"><img src="{A}/official/villa-dining-room-bright.webp" alt="{alt}" data-photo-code="B1" fetchpriority="high">'
            f'<div class="cv-wrap"><p class="cv-page-kicker">{k}</p><h1>{h1}</h1><p>{lead}</p>'
            f'<div class="cv-biz-hero-actions"><a class="cv-button" href="#preventivo">{L["cta"]}</a><a class="cv-button outline cv-biz-wa" href="https://wa.me/393519768732" target="_blank" rel="noopener">{L["wa"]}</a></div></div></section>')

def sec_why(L, cream=True):
    cards = ''.join(f'<article class="cv-biz-card"><h3>{esc(t)}</h3><p>{esc(d)}</p></article>' for t, d in L['why'])
    return (f'<section class="cv-section{" cream" if cream else ""}"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["why_eyebrow"]}</p><h2 class="cv-heading">{L["why_h"]}</h2><p class="cv-biz-sub">{esc(L["why_p"])}</p></div>'
            f'<div class="cv-biz-grid">{cards}</div></div></section>')

def sec_feat(L):
    lis = ''.join(f'<li>{esc(x)}</li>' for x in L['feat'])
    alt = 'Area ufficio con libreria e stampante' if L['lang'] == 'it' else 'Office area with bookcase and printer'
    return (f'<section class="cv-section"><div class="cv-wrap cv-editorial"><div class="cv-editorial-copy"><p class="cv-eyebrow">{L["feat_eyebrow"]}</p><h2 class="cv-heading">{L["feat_h"]}</h2>'
            f'<ul class="cv-amenities cv-biz-amenities">{lis}</ul><p class="cv-biz-note">{esc(L["rooms_note"])}</p></div>'
            f'<div class="cv-editorial-media"><img src="{A}/official/villa-study-library.webp" alt="{alt}" loading="lazy" data-photo-code="B2"></div></div></section>')

def sec_area(L, short=False):
    items = L['area'] if not short else L['area'][:5]
    lis = ''.join(f'<li><strong>{esc(t)}</strong><span>{esc(d)}</span></li>' for t, d in items)
    return (f'<section class="cv-section cream" id="territorio"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["area_eyebrow"]}</p><h2 class="cv-heading">{L["area_h"]}</h2><p class="cv-biz-sub">{esc(L["area_p"])}</p></div>'
            f'<ul class="cv-biz-area">{lis}</ul><p class="cv-biz-note cv-centered">{esc(L["area_note"])}</p></div></section>')

def sec_dur(L, cta=True):
    cards = ''.join(f'<article class="cv-biz-dur"><strong>{esc(n)}</strong><h3>{esc(t)}</h3><p>{esc(d)}</p></article>' for n, t, d in L['dur'])
    btn = f'<p class="cv-centered"><a class="cv-button" href="#preventivo">{L["dur_cta"]}</a></p>' if cta else ''
    return (f'<section class="cv-section"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["dur_eyebrow"]}</p><h2 class="cv-heading">{L["dur_h"]}</h2><p class="cv-biz-sub">{esc(L["dur_p"])}</p></div>'
            f'<div class="cv-biz-durs">{cards}</div>{btn}</div></section>')

def sec_how(L):
    steps = ''.join(f'<li><span class="cv-biz-step">{k}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>' for k, (t, d) in enumerate(L['how'], 1))
    return (f'<section class="cv-section cream"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["how_eyebrow"]}</p><h2 class="cv-heading">{L["how_h"]}</h2></div>'
            f'<ol class="cv-biz-steps">{steps}</ol></div></section>')

def sec_form(L, sfx, cream=False):
    return (f'<section class="cv-section{" cream" if cream else ""}" id="preventivo"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["form_eyebrow"]}</p><h2 class="cv-heading">{L["form_h"]}</h2></div>'
            f'{form(L, sfx)}</div></section>')

def sec_faq(L):
    items = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in L['faq'])
    return (f'<section class="cv-section cream"><div class="cv-wrap"><div class="cv-centered"><p class="cv-eyebrow">{L["faq_eyebrow"]}</p><h2 class="cv-heading">{L["faq_h"]}</h2></div>'
            f'<div class="cv-faq cv-biz-faq">{items}</div></div></section>')

def band(L, href, label):
    return f'<section class="cv-cta-band"><div class="cv-wrap"><h2>{L["band_h"]}</h2><p>{L["band_p"]}</p><a class="cv-button" href="{href}">{label}</a></div></section>'

def page(L, kind):
    head, foot = head_and_foot(L)
    h = build_head(L, head, kind)
    if kind == 'main':
        main = (hero(L, 'main') + f'<section class="cv-section"><div class="cv-wrap cv-biz-lead"><h2 class="cv-heading">{L["pos_h"]}</h2><p class="cv-biz-sub">{esc(L["pos_p"])}</p></div></section>' + sec_why(L) + sec_feat(L) + sec_area(L) + sec_dur(L) + sec_how(L) + sec_form(L, '') + sec_faq(L)
                + band(L, '#preventivo', L['cta']))
    else:
        main = (hero(L, 'landing') + sec_form(L, '-l', cream=True) + sec_why(L, cream=False) + sec_dur(L) + sec_area(L, short=True)
                + band(L, f'{P}/{L["lang"]}/{L["slug"]}/', L['more']))
    foot = foot.replace('</body>', f'<script src="{A}/requests.js?v={RQ_V}" defer></script></body>')
    return h + '<main class="cv-biz">' + main + '</main>' + foot

for lang, L in T.items():
    for kind, path in (('main', L['slug']), ('landing', L['landing'])):
        out = os.path.join(ROOT, 'elegance', lang, path, 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(page(L, kind))
        print('scritto', out)
