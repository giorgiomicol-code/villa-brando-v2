# Gestionale ospiti — Alloggiati Web e ISTAT ROSS 1000

Programma per Villa Brando che permette di:

1. **registrare gli ospiti** (soggiorno → ospiti, con ricerca di comuni e stati);
2. **controllare e inviare le schedine** alla Questura tramite il **servizio web ufficiale** di Alloggiati Web;
3. **scaricare le ricevute** PDF degli invii;
4. **funzionare sul server VPS**, con utenti separati (Giorgio amministratore, Francesco operatore);
5. **conservare le copie**: copia notturna sul server, da scaricare sul computer;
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

## Come è organizzato

Il programma gira sul **server VPS di Giorgio**. Francesco e Giorgio lo aprono dal browser
(computer, tablet o telefono) all'indirizzo scelto, ad esempio `https://ospiti.tuodominio.it`, ognuno con il proprio utente:

| Ruolo | Chi | Cosa può fare |
|---|---|---|
| amministratore | Giorgio | tutto: anche copie di sicurezza, tabelle, impostazioni |
| operatore | Francesco | inserire soggiorni e ospiti, controllare e inviare le schedine, ricevute, file ISTAT |

Per ogni ospite e ogni invio resta scritto **chi** l'ha inserito o inviato.

- I dati stanno sul server in `/var/lib/gestionale-ospiti` (accessibile solo al programma).
- Ogni notte alle 3:15 il server crea una **copia di sicurezza** completa (se ne conservano 60).
- Giorgio scarica le copie sul **proprio computer** dalla pagina **Copie** (pulsante "Scarica")
  oppure con lo script `computer/scarica_copia.bat` (Windows) / `computer/scarica_copia.sh` (Mac).
- Il collegamento è protetto da **HTTPS**; dopo 5 password sbagliate l'accesso si blocca per 15 minuti;
  la sessione scade dopo 12 ore.

## Installazione sul server VPS

Serve un VPS con **Ubuntu o Debian** e un **nome di dominio** (es. `ospiti.tuodominio.it`) che punta all'indirizzo del VPS
(record DNS di tipo A, da creare dal pannello del dominio).

1. Copia la cartella `gestionale-ospiti` sul server, ad esempio dal tuo computer:
   `scp -r gestionale-ospiti utente@INDIRIZZO-VPS:~/`
2. Collegati al server (`ssh utente@INDIRIZZO-VPS`) ed esegui:
   ```sh
   cd ~/gestionale-ospiti
   sudo ./server/installa.sh ospiti.tuodominio.it utente
   ```
   (`utente` è il tuo utente SSH: serve per scaricare le copie sul computer; si può omettere.)
3. Lo script installa tutto, ti chiede nome e password del primo amministratore, avvia il servizio
   e configura HTTPS con Caddy (certificato gratuito automatico). Se sul server c'è già Nginx o Apache,
   non tocca nulla e indica il file di esempio `server/nginx.esempio.conf`.
4. Aggiungi Francesco:
   ```sh
   sudo GESTIONALE_CONFIG=/opt/gestionale-ospiti/config.ini /opt/gestionale-ospiti/.venv/bin/python \
        /opt/gestionale-ospiti/run.py --crea-utente francesco operatore --scrivi
   sudo chown root:gestionale /opt/gestionale-ospiti/config.ini
   sudo systemctl restart gestionale-ospiti
   ```
   Con lo stesso comando si cambia la password di un utente. Per toglierlo, cancella la sua riga in `[utenti]`.
5. Completa `/opt/gestionale-ospiti/config.ini` (credenziali Alloggiati Web, dati ISTAT) con
   `sudo nano /opt/gestionale-ospiti/config.ini`, poi `sudo systemctl restart gestionale-ospiti`.

Per **aggiornare** il programma: copia la nuova cartella sul server e riesegui `installa.sh`
(configurazione e dati non vengono toccati).

Comandi utili sul server:

```sh
sudo systemctl status gestionale-ospiti       # stato del programma
sudo journalctl -u gestionale-ospiti -n 50    # ultimi messaggi (accessi, errori)
sudo systemctl start gestionale-copia         # crea subito una copia di sicurezza
```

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

Poi, da amministratore: **Impostazioni → Prova la connessione al portale** e **Tabelle → Aggiorna tabelle**.
Quando cambi la password del portale (scade periodicamente) aggiornala anche qui.

### Copia anche su un secondo server (facoltativo)

La sezione `[vps]` di `config.ini` permette di mandare ogni copia anche a un altro server via `scp`,
con una chiave SSH (vedi i commenti nel file). Con `copia_automatica = si` parte anche dopo ogni invio reale.

## Prova sul proprio computer

Per provarlo senza server serve Python 3.10 o successivo: copia `config.example.ini` come `config.ini`,
poi doppio clic su `avvia.bat` (Windows) o `./avvia.sh` (Mac/Linux). Si apre `http://127.0.0.1:5050`.
Senza utenti configurati il programma accetta solo collegamenti da quel computer.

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
  copie.py          copie di sicurezza (zip) e invio a un altro server
  db.py             archivio SQLite
  app.py            interfaccia web
server/             installazione sul VPS (script, servizi systemd, Caddy/Nginx)
computer/           script per scaricare le copie dal server
tests/              test automatici
```
