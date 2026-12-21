# Piano di migrazione — Villa Brando V2

Questa tabella governa la sostituzione progressiva delle pagine. Compilarla prima di sviluppare ciascuna nuova pagina.

| Priorità | Pagina | URL attuale | URL nuovo | Azione URL | Stato | Title e meta acquisiti | Contenuti verificati | Mobile verificato | Redirect 301 | Approvazione |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | Book Your Stay | `https://www.villabrando.com/book-your-stay` | `/book-your-stay` | Mantenere | In revisione | Sì | Sì | Sì, verifica statica 360/390/768/1440 | N/A | No |

## Stati ammessi

- **Da analizzare**
- **In progettazione**
- **In sviluppo**
- **In revisione**
- **Approvata**
- **Pubblicata**
- **Monitoraggio**
- **Completata**

## Scheda pagina — Book Your Stay

### Identificazione e obiettivo

- Nome: Book Your Stay
- URL attuale: `https://www.villabrando.com/book-your-stay`
- URL previsto: `/book-your-stay`
- Obiettivo principale: portare l'utente al motore ufficiale Direct Book senza redirect intermedi.
- Pubblico: potenziali ospiti italiani e internazionali.
- Chiamata all'azione: `CHECK AVAILABILITY` / `VERIFICA DISPONIBILITÀ`.
- Destinazione CTA nuova: `https://direct-book.com/properties/villabrando`.
- Dipendenze: motore esterno Direct Book; pagine non ancora migrate sul sito attuale.
- Data acquisizione contenuti attuali: 27 agosto 2026.

### Inventario della pagina attuale

- Title attuale: `Exclusive holiday home near Sabaudia and Pontine Beaches - Casa Vacanze Esclusiva vicino a Sabaudia e Spiagge pontine - BOOK YOUR STAY`.
- Meta description HTML: assente. Google Sites espone `og:description` e `itemprop="description"` con il testo `Make Your Reservation Here`.
- H1 attuale: assente; non sono presenti heading HTML semantici nella pagina acquisita.
- Testi visibili utili:
  - `Villa Brando Exclusive - "Not a typical villa, it's truly a unique experience."`
  - `Make Your Reservation Here`
  - `DIRECT BOOKING here`
  - `Book with us and Save`
  - `Exclusive Rates, Direct Discounts: Book Now and Save!`
  - `or click on the logo below :`
  - `For special rates or specific requests, feel free to contact us directly at: (+39) 351 976 873 2 and ask Giorgio`
- Pulsanti e CTA: `Offers Directly with Us` e `Book with us and Save`; entrambi passano da un URL di reindirizzamento Google.
- Destinazione finale della prenotazione attuale: `https://direct-book.com/properties/villabrando`.
- Contatto attuale: Giorgio, `(+39) 351 976 873 2` (normalizzato nella nuova pagina come `+39 351 976 8732`).
- Collegamenti di contenuto: Direct Book, Airbnb, Booking.com e homepage Villa Brando, tutti mediati da redirect Google.
- Collegamenti di navigazione inglesi: `/english`, `/english/gallery`, relative sottopagine gallery, `/english/excursions`, relative sottopagine escursioni, `/english/reviews`, `/english/contacts`, `/english/privacy`, `/book-your-stay`, `/house-rules`.
- Collegamenti di navigazione italiani: `/italiano`, `/italiano/gallery`, relative sottopagine gallery, `/italiano/escursioni`, relative sottopagine escursioni, `/italiano/recensioni`, `/italiano/contatti`, `/italiano/riservatezza`.
- Immagini attuali: logo del sito e cinque immagini di contenuto collegate rispettivamente a Direct Book, Airbnb, Direct Book, Booking.com e homepage. Tutte sono servite dall'infrastruttura Google Sites e non vengono riutilizzate né collegate direttamente nel nuovo progetto.

### Preservazione SEO

- URL indicizzato: `https://www.villabrando.com/book-your-stay`.
- Canonical attuale: nessun elemento `link rel="canonical"` rilevato; `og:url` e `itemprop="url"` riportano l'URL attuale.
- Open Graph attuale: title, type `website`, URL, description e immagine Google Sites presenti.
- Dati strutturati attuali: microdata generico `WebPage` sul documento; nessun JSON-LD specifico rilevato.
- Link interni in ingresso: da verificare con Search Console prima della pubblicazione.
- Redirect necessario: no, il percorso viene mantenuto.
- Note Search Console: nessuna attività eseguita; verificare query, impressioni e link interni prima del rilascio.

### Scelte della nuova pagina

- Title SEO: `Book Your Stay at Villa Brando | Direct Booking`.
- Meta description: descrizione bilingue orientata alla disponibilità, alla prenotazione ufficiale e all'assistenza personale.
- Canonical: configurabile tramite `PUBLIC_SITE_URL`; omesso se non configurato, così l'URL tecnico di anteprima non viene usato automaticamente.
- Indicizzazione: `noindex, nofollow` e blocco `robots.txt` per impostazione predefinita; attivazione soltanto con `PUBLIC_ALLOW_INDEXING=true`.
- Dati strutturati: non inseriti in questa fase perché mancano dati completi e verificati sufficienti per un'entità ricettiva.
- Immagini: placeholder grafico dichiarato. Prima dell'approvazione serve almeno una fotografia autentica e autorizzata, preferibilmente esterno o giardino in formato orizzontale.
- Rollback: finché la pagina resta in anteprima non è necessario intervenire sul sito pubblico. Dopo un futuro rilascio, il rollback consiste nel ripristinare il precedente artefatto di pubblicazione mantenendo invariato l'URL.

### Verifiche prima della pubblicazione

- [ ] Contenuti approvati
- [x] Resa mobile verificata staticamente a 360 px e 390 px
- [x] Resa tablet verificata staticamente a 768 px
- [x] Resa desktop verificata staticamente a 1440 px
- [x] Accessibilità strutturale verificata
- [x] Prestazioni verificate: pagina statica, nessuna libreria client, JavaScript minimo per la lingua
- [x] Link e pulsanti verificati
- [x] Form verificati: nessun form presente
- [x] Title e meta description verificati
- [x] Canonical configurabile verificato
- [x] Redirect non necessario
- [ ] Sitemap aggiornata al momento del rilascio complessivo
- [x] Procedura di rollback disponibile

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
