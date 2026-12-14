#!/bin/sh
# Scarica sul computer l'ultima copia di sicurezza creata sul server.
# Modifica la riga SERVER con il tuo utente SSH e l'indirizzo del VPS.
SERVER="utente@indirizzo-del-vps"
CARTELLA_SERVER="/var/lib/gestionale-ospiti/copie"
DESTINAZIONE="$HOME/Documenti/Copie gestionale ospiti"

set -e
mkdir -p "$DESTINAZIONE"
ULTIMA=$(ssh "$SERVER" "ls -1t $CARTELLA_SERVER/copia_*.zip | head -n 1")
scp "$SERVER:$ULTIMA" "$DESTINAZIONE/"
echo "Copia salvata in: $DESTINAZIONE/$(basename "$ULTIMA")"
