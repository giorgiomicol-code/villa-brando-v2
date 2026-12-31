# Piano di migrazione — Villa Brando V2

Questa tabella governa la sostituzione progressiva delle pagine. Compilarla prima di sviluppare ciascuna nuova pagina.

| Priorità | Pagina | URL attuale | URL nuovo | Azione URL | Stato | Title e meta acquisiti | Contenuti verificati | Mobile verificato | Redirect 301 | Approvazione |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | Da definire |  |  | Mantenere / Redirect | Da analizzare | No | No | No | N/A | No |

## Stati ammessi

- **Da analizzare**
- **In progettazione**
- **In sviluppo**
- **In revisione**
- **Approvata**
- **Pubblicata**
- **Monitoraggio**
- **Completata**

## Scheda da compilare per ogni pagina

### Pagina

- Nome:
- URL attuale:
- URL previsto:
- Obiettivo principale:
- Pubblico:
- Chiamata all'azione:
- Dipendenze:
- Data acquisizione contenuti attuali:

### Preservazione SEO

- Title attuale:
- Meta description attuale:
- H1 attuale:
- URL indicizzato:
- Canonical:
- Dati strutturati:
- Link interni in ingresso:
- Redirect necessario:
- Note Search Console:

### Verifiche prima della pubblicazione

- [ ] Contenuti approvati
- [ ] Resa mobile verificata
- [ ] Resa desktop verificata
- [ ] Accessibilità verificata
- [ ] Prestazioni verificate
- [ ] Link e pulsanti verificati
- [ ] Form verificati
- [ ] Title e meta description verificati
- [ ] Canonical verificato
- [ ] Redirect predisposto, se necessario
- [ ] Sitemap aggiornata
- [ ] Procedura di rollback disponibile

## Regola di rilascio

Nessuna pagina sostituisce la versione pubblica prima dell'approvazione esplicita di Giorgio. Dopo il rilascio, controllare errori 404, redirect, indicizzazione e comportamento mobile.

## Registro modifiche pubblicate

- **25/11/2026 — Villa intera in uso esclusivo (IT/EN).** Menu "Camere" → "Zona notte" / "Rooms" → "Bedrooms" (URL invariati); Home, Camere, Villa, Prenota e Info chiariscono che la villa si affitta per intero a un solo gruppo e che le camere vengono preparate in base al numero di ospiti; title, meta description e dati strutturati iniziano con "Villa intera". Sorgente: branch `villa-brando-v38` (`elegance/`), generato con `tools/build_live.py` nel branch `gh-pages`. La pubblicazione parte con il workflow "Publish Villa Brando Version E" (push su `main` o avvio manuale). Rollback: ripristinare su `gh-pages` il commit precedente (`ed9d9ab`) e rilanciare il workflow.
- **25/11/2026 — Blocco "Prenota in diretta" nelle pagine di prenotazione (IT/EN).** Scheda con i vantaggi della prenotazione diretta (prezzo più basso, colazione di benvenuto, una giornata di biciclette, check-in tardivo e check-out posticipato, buono 12 mesi), chiusa su telefono; su telefono il modulo precede il contatto; badge Airbnb/Booking spostati in fondo come "Presenti anche su" con link alle recensioni. Sorgente: branch `villa-brando-v38` (commit `6cea276`), pubblicato su `gh-pages` (commit `882f4a5`). Rollback: ripristinare su `gh-pages` il commit `633a5a9` e rilanciare il workflow.
- **25/11/2026 — Home senza badge "Prenota anche su" (IT/EN).** Nel riquadro di ricerca della Home sono stati tolti "Prenota anche su" e i loghi Airbnb/Booking; restano i contatti (WhatsApp, telefono, email). Le OTA restano nella pagina di prenotazione ("Presenti anche su", loghi grigi, link alle recensioni) e nei dati strutturati. Sorgente: branch `villa-brando-v38`. Rollback: ripristinare su `gh-pages` il commit `882f4a5` e rilanciare il workflow.
- **26/11/2026 — Avviso cantiere nella pagina Info (IT/EN).** Aggiunto l'avviso sul cantiere edile di terzi nelle immediate vicinanze, come ultima voce di "Informazioni essenziali" e come "Nota importante" nella scheda "Prenotazione diretta". Sorgente: branch `villa-brando-v38` (commit `fb1bd08`), pubblicato su `gh-pages` (commit `8b72a39`). Rollback: ripristinare su `gh-pages` il commit `e6761aa` e rilanciare il workflow.
- **26/11/2026 — Avviso cantiere nella pagina Prenota (IT/EN).** Aggiunto l'avviso sul cantiere come ultima voce delle condizioni accanto al modulo di prenotazione (pulizie, cauzione). Sorgente: branch `villa-brando-v38`; pubblicato su `gh-pages`. Rollback: rimuovere la voce e rilanciare il workflow.
- **26/11/2026 — Avviso cantiere rimosso dalla pagina Prenota (IT/EN).** Su richiesta di Giorgio l'avviso resta solo nella pagina Info (Informazioni essenziali e Prenotazione diretta).
- **26/11/2026 — Avviso cantiere solo in "Informazioni essenziali" (IT/EN).** Rimossa la nota dalla scheda "Prenotazione diretta" della pagina Info; l'avviso resta solo come ultima voce di "Informazioni essenziali".
- **29/11/2026 — Info: testo sui lavori edili vicini (IT/EN).** Sostituito l'avviso cantiere in Informazioni essenziali con: "Su un lotto vicino alla villa sono in corso lavori edili di terzi, indipendenti da noi. Per qualsiasi esigenza durante il soggiorno, scriveteci pure: siamo sempre a vostra disposizione" (EN equivalente). Rollback: commit `ba96733` su `gh-pages`.
- **29/11/2026 — Prenota: loghi Airbnb/Booking non cliccabili (IT/EN).** I loghi grigi in "Presenti anche su" sono solo immagini; i link restano sulle parole "Airbnb" e "Booking.com" della frase sulle recensioni. Rollback: commit `45126ff` su `gh-pages`.
- **01/12/2026 — Info: hero con il vialetto fiorito (IT/EN).** Immagine di apertura della pagina Info sostituita con `garden-path-flowers.webp` (alt aggiornato, `data-photo-code="I1"` e og:image invariati). Rollback: commit `4137878` su `gh-pages`.
- **01/12/2026 — Prova: hero della Home con il vialetto fiorito (IT/EN).** Home: `garden-path-flowers.webp` (H1, inquadratura dedicata nel CSS); Info: torna `hero-terrace-garden.jpeg` (I1). og:image e dati strutturati invariati. Rollback: commit `e1b7c1e` su `gh-pages`.
- **01/12/2026 — Hero Home: terrazza su telefono, vialetto fiorito da computer (IT/EN).** `<picture>` con `garden-path-flowers.webp` da 761 px in su e `hero-terrace-garden.jpeg` sotto. Rollback: commit `98c5d3e` (o `e1b7c1e` per la situazione originale) su `gh-pages`.
- **01/12/2026 — Cover Flow Home: prima foto diversa tra computer e telefono (IT/EN).** Da 761 px in su apre con "Vista esterna con patio e giardino" (attributo `data-desktop-first`, gestito in `site.js`); da telefono resta "Il vialetto fiorito". Rollback: commit `28371e5` su `gh-pages`.
- **01/12/2026 — Cover Flow Home: da computer apre con "Patio ombreggiato con fiori" (IT/EN).** `data-desktop-first` spostato da "Vista esterna con patio e giardino" a "Patio ombreggiato con fiori"; da telefono resta "Il vialetto fiorito". Rollback: commit `1d93d32` su `gh-pages`.
- **01/12/2026 — La villa: foto "Salotto sul patio" (V16) seconda nel Cover Flow (IT/EN).** Nuovo file `assets/official/living-sofa-patio.webp`. Rollback: commit `ccd74df` su `gh-pages`.
- **06/12/2026 — Nuova pagina FAQ (IT/EN).** `/it/faq/` e `/en/faq/`: 14 domande e risposte ricavate dai punti forti delle recensioni Airbnb e Booking (gruppi e famiglie, mare, Roma, negozi, aria condizionata, bambini, carattere della villa, accoglienza, lavoro, soggiorni lunghi, servizi inclusi, animali, soggiorno minimo, riprese). Dati strutturati `FAQPage`, canonical e hreflang; link "Domande frequenti"/"FAQ" nel footer di tutte le pagine e scheda nella pagina Info; sitemap aggiornata. Modifica fatta direttamente su `gh-pages` (commit `90ce635`), non nel branch sorgente `villa-brando-v38`. Rollback: commit `8a8a55a` su `gh-pages` e rilanciare il workflow.
- **06/12/2026 — Dati strutturati Home (IT/EN).** Schema `LodgingBusiness` completato: descrizione con distanze, 14 servizi, check-out 10:00, animali ammessi, 4 camere, `containsPlace` House (450 mq, 4 camere, 4 bagni, max 9 ospiti), email, collegamento alla pagina FAQ; Instagram corretto in `villabrando.holidayhome`. Coordinate GPS non inserite (da fornire). Commit `d2e6d4d` su `gh-pages`. Rollback: commit `90ce635` su `gh-pages` e rilanciare il workflow.
- **06/12/2026 — Menu con voce FAQ e hero Home ripristinata (IT/EN).** Aggiunta "FAQ" nel menu principale dopo "Info" in tutte le pagine. Hero della Home riportata alla versione precedente al 01/12: `hero-terrace-garden.jpeg` su telefono e computer, senza inquadratura dedicata nel CSS (`object-position` di base `center 58%`). Commit `64e22fc` su `gh-pages`. Rollback: commit `d2e6d4d` su `gh-pages` e rilanciare il workflow.
- **06/12/2026 — Hero Home ripristinata (IT/EN).** Di nuovo `<picture>`: vialetto fiorito da 761 px in su, terrazza su telefono; FAQ mantenute. Sorgente `villa-brando-v38` riallineato alle modifiche pubblicate solo su `gh-pages` (FAQ, schema.org, Instagram): da ora le modifiche vanno fatte nel sorgente e rigenerate con `tools/build_live.py`. Rollback: commit `64e22fc` su `gh-pages`.
- **06/12/2026 — Hero Home: inquadratura da computer spostata in alto (center 25%) per mostrare il tetto anche su schermi larghi.** Rollback: commit `20f506f` su `gh-pages`.
- **06/12/2026 — Hero Home da computer più alta su schermi larghi (altezza min(larghezza/2,1; schermo−110 px), inquadratura center 60%).** Rollback: commit `9ea66d2` su `gh-pages`.
- **06/12/2026 — Hero Home riportata a ieri mattina (CSS identico al commit `8a8a55a`), FAQ mantenute.**
- **06/12/2026 — Hero Home widescreen: da 2000 px di larghezza inquadratura `center 25%` (tetto e cielo); sotto i 2000 px invariata.** Rollback: commit `fb505f1` su `gh-pages`.
- **06/12/2026 — Hero Home da computer: +100 px di spazio sotto "Non una villa qualunque" (padding-bottom 144 px).** Rollback: commit `213f217` su `gh-pages`.
- **06/12/2026 — Hero Home da computer: +200 px totali sotto "Non una villa qualunque" (padding-bottom 244 px).** Rollback: commit `db33042` su `gh-pages`.
- **12/12/2026 — Nuova pagina Richieste speciali (/it/richieste/, /en/requests/).** Due moduli (set foto/video/cinema; soggiorni di più di 2 settimane ed eventi privati), invio via Web3Forms a villabrando.italy@gmail.com e giorgiomicol@gmail.com con pulsante WhatsApp; link da Info, FAQ, Prenota e footer; una frase in più nell'informativa privacy. Script `assets/requests.js`. Rollback: commit `679472e` su `gh-pages`.
- **12/12/2026 — Home: il pulsante "Film ed eventi" / "Film and events" porta a Richieste speciali invece che a WhatsApp (IT/EN).** Rollback: commit `2829a53` su `gh-pages`.
- **12/12/2026 — Frase sulle camere: "preparate in base al numero e alla composizione degli ospiti; per esigenze particolari scriveteci prima dell'arrivo" (Zona notte, Prenota, Info; IT/EN).** Rollback: commit `8c6d733` su `gh-pages`.
- **19/12/2026 — Prenotazione semplificata (IT/EN).** "Cerca" della Home porta direttamente a Direct-book con date e ospiti; calendario del sito con preavviso di 2 giorni (arrivo da dopodomani) e soggiorno minimo 3 notti; frase "Al passo successivo vedi subito se le date sono libere" sotto Cerca e nella pagina Prenota. JS v37. Rollback: commit `0148028` su `gh-pages`.
- 2026-12-20 — Calendario con le notti già prenotate (da Airbnb, data/availability.json aggiornato ogni 30 minuti dal workflow). Rollback: gh-pages e5fc984, main prima di 14958c5.
- 2026-12-20 — Calendario: barrate solo le notti prenotate; giorni liberi ma troppo corti con nota al tocco. Rollback: gh-pages a618332.
- 2026-12-20 — Calendario: primo giorno occupato con mezza casella beige, valido come partenza. Rollback: gh-pages 3f9aadc.
- 2026-12-27 — Giochi & bici: foto 4 del Cover Flow sostituita con l'angolo bambini (S4). Rollback: gh-pages cf92c50.
- 2026-12-27 — Nuova offerta Villa Brando Business Stay: /it/business-stay/, /en/business-stay/ (indicizzate, in sitemap); /it/business-stay/preventivo/, /en/business-stay/quote/ (Google Ads, noindex, canonical alla pagina principale). Voce "Business Stay" nel menu e nel footer di tutte le pagine; modulo preventivo aziendale (Web3Forms); evento GA4 generate_lead all'invio dei moduli. Nessuna pagina esistente cambia URL, nessun redirect. Generatore: tools/make_business.py (branch villa-brando-v38). Rollback: gh-pages acd4257.
- 2026-12-28 — Biciclette gratuite da 7 notti (FAQ, Prenota, Business Stay); riquadro Business Stay in Home e link dalla FAQ sul lavoro (IT/EN). Rollback: gh-pages ba0e14d.
- 2026-12-30 — Business Stay: nuovi title e meta description IT/EN. Rollback: gh-pages 4f706d8.
- 2026-12-30 — Nuove pagine /it/famiglie/, /en/families/, /de/, /nl/ (in sitemap, hreflang reciproci con le Home); Business Stay: sezione di posizionamento, scheda Sermoneta, nessun nome di azienda; link Famiglie nel footer e nelle FAQ; rimando /villa-brando -> /it/; banner cookie in inglese su DE/NL. Generatore: tools/make_extra.py. Rollback: gh-pages 28171a9.
- 2026-12-30 — Selettore lingue IT/EN/DE/NL su tutte le pagine (pagina equivalente se esiste, altrimenti Home della lingua); footer con Prenota direttamente / Booking.com / Airbnb (annunci ufficiali verificati) su tutte le pagine IT/EN/DE/NL. Esclusa la pagina storica /tour-eventi/ (grafica e selettore propri). Rollback: gh-pages e213154.
- 2026-12-30 — Business Stay (4 pagine): pulsante principale Verifica disponibilità e prezzi con motore Direct-book, preventivo aziendale facoltativo, tolte le schede 7/14/28 notti e i riferimenti al preventivo obbligatorio; FAQ su festività, compleanni, eventi privati e preventivo aziendale (FAQ IT/EN, Business Stay, Famiglie, DE, NL, con FAQPage); note su eventi con invitati esterni in Info e Richieste speciali; riquadro Home aggiornato. Sorgente 3c1fa03. Rollback: gh-pages 097e482.
- 2026-12-31 — Menu tra 761 e 1040 px (telefoni in orizzontale, tablet): tendina compatta a destra come sul telefono in verticale, non più a tutto schermo; selettore lingue e pulsante menu allineati a destra. PC (≥1041 px) e telefono verticale invariati. Sorgente 7bfa2fc. Rollback: gh-pages 22c1929.
- 2026-12-31 — Cover Flow 3D grande a tutta larghezza su Home, La Villa, Camere (camere e bagni), Giardino, Giochi & bici (IT/EN); telefono in orizzontale invariato. Solo CSS (elegance-pages.css v70). Sorgente 6f10418. Rollback: gh-pages 1319e60.
- 2026-12-31 — Prova: Cover Flow su PC (≥1041 px) con foto in 16:9; reinquadrate G6 (Fronte villa) e G9 (Cipressi e sdraio) su tutti gli schermi. elegance-pages.css v71. Sorgente 0985fc3. Rollback: gh-pages 948e9cb = grande, non 16:9; gh-pages 1319e60 = carosello piccolo originale.
- 2026-12-31 — Cover Flow raccolto al centro con bianco ai lati su PC e tablet (ingombro 63% su schermo da 2460 px), foto 16:9; telefono invariato. elegance-pages.css v72. Sorgente e59c090. Rollback: gh-pages d551999 = 16:9 a tutta larghezza; 948e9cb = grande non 16:9; 1319e60 = carosello piccolo originale.
- 2026-12-31 — Camere/Rooms: tolta la frase sopra il Cover Flow dei bagni (rimandava a pulsanti B01–B04 non più presenti). Sorgente 3d457d3. Rollback: gh-pages e6f3d2a.
- 2026-12-31 — Ripristinato il Cover Flow originale su tutte le pagine e gli schermi (su iPhone la versione grande era troppo piena in verticale e, segnalato da Giorgio, rotta in orizzontale). elegance-pages.css v73 = contenuto della v69. Resta tolta la frase sui bagni. Sorgente 2a5eb64. Versione raccolta al centro recuperabile da gh-pages e3b83d0.
- 2026-12-31 — Foto di apertura: tolto il filtro scuro (Business Stay, Famiglie, DE, NL), ombra solo dietro al testo; La villa riempie tutta la fascia (niente bordi sfocati); DE/NL con la foto del vialetto fiorito; voce Home (-> /en/) nei menu DE/NL. elegance-pages.css v74. Sorgente a724522. Rollback: gh-pages f215f2e.
- 2026-12-31 — Foto di apertura: Famiglie IT/EN, DE, NL = foto 3 della Home da PC (home-teaser-exterior-1); Business Stay e preventivo IT/EN = foto di La villa; stessa sfumatura della Home, fasce alte 600 px su PC (+80 px su telefono); La villa a tutta larghezza. elegance-pages.css v75. Sorgente 2bb3c32. La v74 (gh-pages bb3d521) non era andata online per un errore di GitHub Actions. Rollback: gh-pages f215f2e.
- 2026-12-31 — Foto di apertura più alte (548 px su PC, 434 px su telefono) in La villa, Zona notte, Giardino, Giochi & bici, Esperienze, Info, FAQ (IT/EN), classe cv-hero-tall. elegance-pages.css v76. Sorgente 4ebc594. Rollback: gh-pages e6f9875.
- 2026-12-31 — Foto di apertura: altezza originale sul telefono (anche in orizzontale), maggiore solo su PC e tablet. elegance-pages.css v77. Sorgente 664fee3. Rollback: gh-pages 43725d0.
- 2026-12-31 — Telefono: pulsante del menu sempre visibile (schermo ingrandito, in orizzontale a destra), testata fissa durante lo scorrimento fino a 760 px, Cover Flow in orizzontale con foto laterali accostate. elegance-pages.css v78. Sorgente dcad284. Rollback: gh-pages 39be10f.
