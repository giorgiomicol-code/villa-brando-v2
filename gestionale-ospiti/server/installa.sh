#!/bin/bash
# Installa o aggiorna il gestionale ospiti su un VPS Ubuntu/Debian.
# Uso (dalla cartella gestionale-ospiti copiata sul server):
#   sudo ./server/installa.sh ospiti.tuodominio.it [utente-ssh-che-scarica-le-copie]
set -euo pipefail

DOMINIO="${1:-}"
UTENTE_COPIE="${2:-}"
DEST=/opt/gestionale-ospiti
DATI=/var/lib/gestionale-ospiti
SORGENTE="$(cd "$(dirname "$0")/.." && pwd)"

if [ "$(id -u)" -ne 0 ]; then echo "Esegui con sudo."; exit 1; fi
if [ -z "$DOMINIO" ]; then echo "Uso: sudo $0 ospiti.tuodominio.it [utente-ssh]"; exit 1; fi

echo "== Pacchetti di sistema"
apt-get update -qq
apt-get install -y -qq python3 python3-venv rsync iproute2 >/dev/null

echo "== Utente di servizio e cartelle"
id gestionale >/dev/null 2>&1 || useradd --system --home-dir "$DEST" --shell /usr/sbin/nologin gestionale
mkdir -p "$DEST" "$DATI"
rsync -a --delete --exclude config.ini --exclude dati/ --exclude .venv/ --exclude __pycache__/ --exclude .git/ "$SORGENTE"/ "$DEST"/
chown -R root:root "$DEST"
chown gestionale:gestionale "$DATI"
chmod 750 "$DATI"
if [ -n "$UTENTE_COPIE" ]; then usermod -aG gestionale "$UTENTE_COPIE"; fi

echo "== Ambiente Python"
[ -d "$DEST/.venv" ] || python3 -m venv "$DEST/.venv"
"$DEST/.venv/bin/pip" install -q --upgrade pip
"$DEST/.venv/bin/pip" install -q -r "$DEST/requirements.txt"

echo "== Configurazione"
if [ ! -f "$DEST/config.ini" ]; then
  cp "$DEST/config.example.ini" "$DEST/config.ini"
  sed -i "s|^cartella_dati = .*|cartella_dati = $DATI|" "$DEST/config.ini"
  sed -i "s|^host = .*|host = 127.0.0.1|" "$DEST/config.ini"
  sed -i "s|^dietro_proxy_https = .*|dietro_proxy_https = si|" "$DEST/config.ini"
fi
chown root:gestionale "$DEST/config.ini"
chmod 640 "$DEST/config.ini"

# Utenti: amministratore (predefinito giorgio) e operatore (predefinito francesco).
# Da terminale interattivo chiede le password; altrimenti le genera e le mostra una sola volta.
ADMIN="${GESTIONALE_ADMIN:-giorgio}"
OPERATORE="${GESTIONALE_OPERATORE:-francesco}"
crea_se_manca() {
  local nome="$1" ruolo="$2" modo="--genera"
  if grep -qE "^$nome = (amministratore|operatore):" "$DEST/config.ini"; then return; fi
  if [ -t 0 ]; then modo=""; fi
  echo "== Creo l'utente $nome ($ruolo)"
  GESTIONALE_CONFIG="$DEST/config.ini" "$DEST/.venv/bin/python" "$DEST/run.py" --crea-utente "$nome" "$ruolo" --scrivi $modo
}
crea_se_manca "$ADMIN" amministratore
[ -n "$OPERATORE" ] && crea_se_manca "$OPERATORE" operatore
chown root:gestionale "$DEST/config.ini"
chmod 640 "$DEST/config.ini"

echo "== Servizi"
cp "$DEST/server/gestionale-ospiti.service" "$DEST/server/gestionale-copia.service" "$DEST/server/gestionale-copia.timer" /etc/systemd/system/
systemctl daemon-reload
systemctl enable -q --now gestionale-copia.timer
systemctl enable -q gestionale-ospiti.service
systemctl restart gestionale-ospiti.service

echo "== HTTPS"
# Programmi diversi da Caddy che occupano già le porte web (Nginx, Apache, Traefik/Docker, pannelli...)
OCCUPANTI="$(ss -ltnpH '( sport = :80 or sport = :443 )' 2>/dev/null | grep -v caddy || true)"
if [ -n "$OCCUPANTI" ]; then
  echo "Le porte 80/443 sono già usate da un altro programma: Caddy NON viene installato e nulla viene modificato."
  echo "$OCCUPANTI"
  echo "Aggiungi a quel web server un sito per $DOMINIO che inoltri a 127.0.0.1:5050"
  echo "(modello per Nginx: $DEST/server/nginx.esempio.conf). Il programma è già attivo su 127.0.0.1:5050."
else
  apt-get install -y -qq caddy >/dev/null || { echo "Installa Caddy a mano: https://caddyserver.com/docs/install"; exit 1; }
  if ! grep -q "^$DOMINIO" /etc/caddy/Caddyfile 2>/dev/null; then
    if grep -q "root \* /usr/share/caddy" /etc/caddy/Caddyfile 2>/dev/null; then : > /etc/caddy/Caddyfile; fi
    sed "s|ospiti.esempio.it|$DOMINIO|" "$DEST/server/Caddyfile.esempio" >> /etc/caddy/Caddyfile
  fi
  systemctl reload caddy || systemctl restart caddy
  if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then ufw allow 80,443/tcp >/dev/null; fi
fi

echo
echo "Fatto. Apri https://$DOMINIO e accedi con gli utenti creati."
echo "Per cambiare la password di un utente (es. francesco):"
echo "  sudo GESTIONALE_CONFIG=$DEST/config.ini $DEST/.venv/bin/python $DEST/run.py --crea-utente francesco operatore --scrivi"
echo "  sudo chown root:gestionale $DEST/config.ini && sudo systemctl restart gestionale-ospiti"
