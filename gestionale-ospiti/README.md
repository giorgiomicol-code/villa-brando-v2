# Gestionale ospiti — Alloggiati Web e ISTAT ROSS 1000

Programma per Villa Brando che permette di:

1. **registrare gli ospiti** (soggiorno → ospiti, con ricerca di comuni e stati);
2. **controllare e inviare le schedine** alla Questura tramite il **servizio web ufficiale** di Alloggiati Web;
3. **scaricare le ricevute** PDF degli invii;
4. **conservare una copia sul computer** (database, tracciati inviati, esiti, ricevute);
5. **inviare una copia al server VPS** (manuale o automatica dopo ogni invio);
6. **creare il file XML ISTAT in formato ROSS 1000** (arrivi, partenze, camere occupate).

> Questo programma è separato dal sito web: non viene pubblicato su GitHub Pages e non contiene dati degli ospiti.
> I dati restano nella cartella `dati/` e la configurazione in `config.ini`, entrambi esclusi dal repository.

## Come funziona l'invio

Il programma usa i metodi documentati nel manuale ufficiale *WS_ALLOGGIATI – Documento di Descrizione Rev. 01 (24/01/2022)*
della Polizia di Stato: `GenerateToken` → `Test` (controllo) → `Send` (invio) → `Ricevuta`, più `Tabella` per scaricare
comuni, stati e documenti. Ogni schedina è una riga di 168 caratteri secondo il tracciato ufficiale.

- Il capo famiglia / capo gruppo viene inviato sempre prima dei familiari / membri del gruppo.
- Prima dell'invio c'è un **controllo** sul portale che non registra nulla.
- Per l'invio bisogna spuntare la conferma di aver verificato i dati con i documenti.
- Le schedine acquisite non sono più modificabili qui: correzioni e annullamenti si fanno sul portale.
- Ogni controllo e invio salva il tracciato `.txt` e l'esito `.json` in `dati/invii/AAAA/MM/`.

## Modalità prova e modalità reale

Il programma parte in **modalità prova**: tutto funziona, ma nessun dato viene inviato (le risposte sono simulate).
Per gli invii veri imposta `modalita = reale` in `config.ini` e inserisci le credenziali.

## Installazione sul computer

Serve Python 3.10 o successivo (https://www.python.org).

1. Copia `config.example.ini` come `config.ini` e compilalo.
2. Avvia:
   - **Windows**: doppio clic su `avvia.bat`
   - **Mac / Linux**: `./avvia.sh`
3. Si apre il browser su `http://127.0.0.1:5050`.

Alla prima esecuzione vengono installate le dipendenze (Flask, waitress) in una cartella `.venv`.

### Credenziali Alloggiati Web

Nel portale Alloggiati Web, nella sezione dei servizi web, genera la **WSKey**. Poi in `config.ini`:

```ini
[generale]
modalita = reale

[alloggiati]
utente = ...
password = ...
wskey = ...
```

In alternativa usa le variabili d'ambiente `ALLOGGIATI_UTENTE`, `ALLOGGIATI_PASSWORD`, `ALLOGGIATI_WSKEY`.
Poi vai in **Impostazioni → Prova la connessione al portale** e in **Tabelle → Aggiorna tabelle**.

Attenzione: quando cambi la password del portale (scade periodicamente) va aggiornata anche qui.

## Copia sul server VPS

La copia è un file zip con tutti i dati, inviato con `scp` (OpenSSH, già presente su Mac, Linux e Windows 10/11).
L'accesso usa una **chiave SSH**, così nel programma non c'è nessuna password del server.

1. Sul computer crea una chiave (una sola volta): `ssh-keygen -t ed25519 -f ~/.ssh/villabrando_backup`
2. Sul VPS crea un utente e una cartella riservata, ad esempio `/home/backup/ospiti` con permessi `700`,
   e aggiungi la chiave pubblica (`~/.ssh/villabrando_backup.pub`) a `~/.ssh/authorized_keys` di quell'utente.
3. In `config.ini`:

```ini
[vps]
destinazione = backup@INDIRIZZO-DEL-VPS:/home/backup/ospiti
porta_ssh = 22
chiave_ssh = ~/.ssh/villabrando_backup
copia_automatica = si
```

Con `copia_automatica = si`, dopo ogni invio reale riuscito viene creata una copia e mandata al VPS.
Dalla pagina **Copie** si può creare e inviare una copia in qualsiasi momento.

### Usare il programma direttamente sul VPS (facoltativo)

È possibile anche far girare il programma sul VPS e usarlo dal browser. In questo caso:

1. genera la password di accesso con `python run.py --crea-password` e copia la riga in `config.ini`;
2. lascia `host = 127.0.0.1` e pubblicalo **solo** dietro un proxy HTTPS (es. Caddy o Nginx con certificato);
3. il programma si rifiuta di partire su un indirizzo di rete senza password di accesso.

## ISTAT — ROSS 1000

In `config.ini`, sezione `[struttura]`, inserisci il codice struttura ROSS 1000, le camere e i letti disponibili.
Nella pagina **ISTAT** scegli il periodo e crea il file XML, da caricare sul portale ROSS 1000 della Regione.

Per ogni ospite servono anche **stato e comune di residenza** (non vanno alla Questura, solo all'ISTAT).
Per ogni soggiorno si possono indicare canale di prenotazione, tipo di turismo e mezzo di trasporto.

> **Da verificare prima dell'uso reale**: il tracciato ROSS 1000 è gestito dalle Regioni e può variare
> (valori ammessi per tipo di turismo, mezzo di trasporto, canale, residenza estera, campo `idcapo`).
> Confronta il file con il tracciato ufficiale della tua Regione e fai una prova di caricamento.

## Privacy e conservazione

I dati degli ospiti sono dati personali. Conservali solo sui dispositivi della struttura e sul VPS con accesso riservato,
e cancella le copie non più necessarie secondo le tue regole di conservazione. Le ricevute di Alloggiati Web
vanno conservate secondo le indicazioni della Questura.

## Test automatici

```sh
python -m unittest discover -s tests
```

I test usano un portale simulato e codici di luogo fittizi: non contattano mai Alloggiati Web.

## Scelte tecniche

- **Python + Flask + SQLite**: funziona su Windows, Mac, Linux e VPS, senza database esterni;
  il client SOAP usa solo la libreria standard di Python.
- Il programma è stato scritto da zero sulla base del manuale ufficiale. Come riferimento è stato studiato
  il progetto `SergioArc69/invio_schedine-alloggiatiweb` (C#, licenza GPL-3.0), senza copiarne il codice.

## Struttura

```
gestionale/
  alloggiati_ws.py  client del servizio web + simulatore per la modalità prova
  tracciato.py      tracciato record da 168 caratteri e controlli
  tabelle.py        comuni, stati, documenti
  ross1000.py       export XML ISTAT
  copie.py          copia locale e copia sul VPS
  db.py             archivio SQLite
  app.py            interfaccia web
tests/              test automatici
```
