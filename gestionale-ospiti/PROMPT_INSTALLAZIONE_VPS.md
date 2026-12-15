# Prompt per installare il gestionale ospiti sul VPS

Da incollare così com'è nella chat che ha accesso al VPS Hostinger.

---

ATTENZIONE: questo è un **progetto separato** da quello di questa chat.
Di questa chat uso solo l'accesso al mio VPS Hostinger. Non modificare file, siti, servizi o
configurazioni del progetto abituale di questa chat, e non applicare qui le sue regole di progetto:
valgono le istruzioni qui sotto.

## Il progetto

"Gestionale ospiti" di Villa Brando: un'applicazione web (Python, Flask, SQLite) che serve a:
- registrare gli ospiti;
- inviare le schedine alla Questura con il servizio web ufficiale di Alloggiati Web;
- creare il file ISTAT ROSS 1000;
- fare una copia di sicurezza ogni notte.

La useranno Giorgio (amministratore) e Francesco (operatore) da browser.

- Repository GitHub **privato** da creare: `giorgiomicol-code/gestionale-ospiti` (branch `main`)
- Il codice oggi si trova nel repository pubblico `giorgiomicol-code/villa-brando-v2`,
  branch `claude/cool-archimedes-r72h1v`, cartella `gestionale-ospiti/`
- Indirizzo finale: **https://ospiti.villabrando.com**
- Istruzioni tecniche complete: `README.md` del repository; installazione: `server/installa.sh`

## Dove va sul VPS (cartelle riservate a questo progetto)

| Cosa | Percorso |
|---|---|
| Copia del repository (sorgente, per gli aggiornamenti) | `/opt/gestionale-ospiti-sorgente` |
| Programma installato | `/opt/gestionale-ospiti` |
| Dati degli ospiti, ricevute, copie | `/var/lib/gestionale-ospiti` (solo utente di sistema `gestionale`) |
| Servizi | `gestionale-ospiti.service`, `gestionale-copia.service` + `.timer` |

Il programma ascolta solo su `127.0.0.1:5050`. Da Internet si raggiunge solo tramite HTTPS.

## Regole

1. Non modificare il repository `villa-brando-v2` (è del sito: lì si legge e basta).
   Sul VPS non toccare nulla fuori dalle cartelle e dai servizi elencati sopra, tranne la configurazione HTTPS
   per `ospiti.villabrando.com` (punto 4).
2. **Non modificare il DNS** di villabrando.com senza la mia conferma esplicita in questa chat.
3. Non riavviare e non riconfigurare altri siti o servizi. Se per HTTPS serve cambiare un web server già esistente,
   prima mostrami cosa cambi e aspetta il mio OK.
4. Non chiedermi e non scrivere in chat password del portale Alloggiati Web o WSKey:
   le inserirò io direttamente nel file di configurazione.
5. Prima di modificare qualcosa, fai la ricognizione (passo 1), mostrami il piano e aspetta il mio OK.

## Passi

0. **Repository privato.** Se `giorgiomicol-code/gestionale-ospiti` non esiste ancora:
   - crealo **privato**, vuoto, nel mio account GitHub;
   - copia il contenuto della cartella `gestionale-ospiti/` del branch `claude/cool-archimedes-r72h1v`
     di `giorgiomicol-code/villa-brando-v2` nella **radice** del nuovo repository;
   - pubblicalo sul branch `main`, con un commit che dica che il codice arriva da quel branch;
   - controlla che nel repository ci siano `README.md`, `run.py`, `gestionale/`, `server/installa.sh`
     e **nessun** file `config.ini`, `dati/` o `.sqlite`.

   Se in questa chat non hai i permessi per creare repository su GitHub, dimmelo. In quel caso, solo dopo
   il mio OK, al passo 3 scarica il codice direttamente da `villa-brando-v2` (repository pubblico, nessuna chiave
   necessaria): `git clone --branch claude/cool-archimedes-r72h1v --depth 1` in una cartella temporanea,
   poi copia `gestionale-ospiti/` in `/opt/gestionale-ospiti-sorgente`.
1. **Ricognizione, solo lettura.** Raccogli e mostrami:
   - sistema operativo (`cat /etc/os-release`);
   - spazio su disco libero;
   - indirizzo IP pubblico;
   - chi usa le porte 80/443 (`ss -ltnp`);
   - se ci sono Docker, Nginx, Apache, Caddy, Traefik o pannelli (CloudPanel, Coolify…);
   - se esistono già `/opt/gestionale-ospiti*`;
   - dove si gestisce il DNS di villabrando.com e se esiste già `ospiti.villabrando.com` (`dig +short ospiti.villabrando.com`).

   Poi proponi il piano.
2. **DNS** (solo dopo il mio OK): record **A** `ospiti` → IP pubblico del VPS. Verifica con `dig` che risponda.
3. **Accesso al repository privato**: crea sul VPS una chiave dedicata, di sola lettura
   (`ssh-keygen -t ed25519 -f /root/.ssh/gestionale_ospiti_deploy -N ""`).
   Aggiungila come **Deploy key in sola lettura** al repository: puoi farlo tu se hai accesso a GitHub,
   altrimenti dammi la chiave pubblica e la aggiungo io da GitHub → Settings → Deploy keys.
   Poi clona in `/opt/gestionale-ospiti-sorgente` usando quella chiave.
4. **Installazione**:
   `cd /opt/gestionale-ospiti-sorgente && sudo ./server/installa.sh ospiti.villabrando.com`.
   - Lo script crea gli utenti `giorgio` (amministratore) e `francesco` (operatore) con password casuali,
     mostrate una sola volta: riportamele nella risposta finale e non salvarle in nessun file.
   - Se le porte 80/443 sono libere, installa Caddy con HTTPS automatico.
   - Se sono già occupate, non installa nulla. In quel caso proponimi come aggiungere `ospiti.villabrando.com` al web server
     esistente, con inoltro a `127.0.0.1:5050` e header `X-Forwarded-For`, `X-Forwarded-Proto`, `X-Forwarded-Host`
     (modello: `server/nginx.esempio.conf`), più il certificato HTTPS.
5. **Configurazione**: lascia `modalita = prova`. In `/opt/gestionale-ospiti/config.ini` compilerò io:
   - credenziali Alloggiati Web e WSKey;
   - codice ROSS 1000, camere e letti.

   Dimmi solo il comando per aprire il file e quello per riavviare il servizio.
6. **Verifiche**:
   - `systemctl status gestionale-ospiti`;
   - `curl -I https://ospiti.villabrando.com` deve dare un redirect alla pagina di accesso con certificato valido e header `X-Robots-Tag: noindex`;
   - `systemctl list-timers | grep gestionale`;
   - copia di prova con `sudo systemctl start gestionale-copia` e controllo che compaia lo zip in `/var/lib/gestionale-ospiti/copie`;
   - nessun altro sito del server deve aver smesso di funzionare.
7. **Resoconto finale**, con:
   - cosa hai fatto e cosa hai modificato fuori dalle cartelle del progetto;
   - le password iniziali;
   - come aggiornare (`cd /opt/gestionale-ospiti-sorgente && git pull && sudo ./server/installa.sh ospiti.villabrando.com`);
   - come annullare tutto (rollback):
     - `sudo systemctl disable --now gestionale-ospiti gestionale-copia.timer`;
     - togliere il blocco HTTPS di `ospiti.villabrando.com`;
     - cancellare `/opt/gestionale-ospiti*`;
     - lasciare `/var/lib/gestionale-ospiti` finché non decido io.
