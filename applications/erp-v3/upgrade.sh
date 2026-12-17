#!/usr/bin/env bash
set -euo pipefail
umask 077
src=$(cd -- "$(dirname -- "$0")" && pwd)
target=${1:-$HOME/menara-erp}
cd "$target"
project=menara-erp-v2
old=(docker compose -p "$project")
[[ "$src" != "$PWD" && -f .env && -f main.py && -f certs/web.crt && -f certs/web.key && -f certs/dc-menara.crt ]] || { echo 'Expected a separate V3 source directory and existing V2 installation'; exit 1; }
[[ "${EXPECTED_LDAP_CERT_SHA1:-}" =~ ^[A-F0-9]{40}$ ]] || { echo 'Set trusted LDAP certificate SHA1 fingerprint (40 uppercase hex characters)' >&2; exit 1; }
[[ "$(openssl x509 -in certs/dc-menara.crt -noout -fingerprint -sha1 | cut -d= -f2 | tr -d :)" == "$EXPECTED_LDAP_CERT_SHA1" ]] || { echo 'Unexpected LDAP certificate'; exit 1; }
docker volume inspect menara-erp-v2_erp_data >/dev/null
backup="$HOME/menara-erp-backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup"
# Save existing app configuration, database and certificates. Keep backups private.
tar -czf "$backup/application.tar.gz" --exclude='./__pycache__' --exclude='./.git' -C "$PWD" .
# Stop writes during the backup and application switch. Leave PostgreSQL running.
"${old[@]}" stop nginx api
if ! "${old[@]}" exec -T db pg_dump -U erp -d erp -Fc > "$backup/database.dump"; then
  "${old[@]}" start api nginx
  echo 'Database backup failed; V2 restarted.' >&2; exit 1
fi
if ! "${old[@]}" exec -T db pg_restore -l < "$backup/database.dump" > "$backup/database.contents"; then
  "${old[@]}" start api nginx
  echo 'Database archive check failed; V2 restarted.' >&2; exit 1
fi
printf '%s\n' "$backup" > "$HOME/menara-erp-backups/latest"
rollback(){ echo "Upgrade failed. Restoring V2 application files from $backup" >&2; tar -xzf "$backup/application.tar.gz" -C "$target"; "${old[@]}" up -d --build api nginx || true; echo 'Database backup retained; additive schema changes may remain.' >&2; }
trap rollback ERR
cp "$src"/{main.py,Dockerfile,requirements.txt,compose.yaml,nginx.conf} .
mkdir -p frontend
cp "$src"/frontend/* frontend/
if [[ ! -e certs/shop.crt && ! -e certs/shop.key ]]; then
  openssl req -x509 -newkey rsa:3072 -nodes -sha256 -days 365 -subj '/CN=shop.menara.local' -addext 'subjectAltName=DNS:shop.menara.local' -addext 'basicConstraints=critical,CA:FALSE' -addext 'keyUsage=critical,digitalSignature,keyEncipherment' -addext 'extendedKeyUsage=serverAuth' -keyout certs/shop.key -out certs/shop.crt
fi
chmod 644 certs/shop.crt
chmod 600 certs/shop.key
# Frontend bind mount is read-only; Nginx workers need read/traverse permissions.
chmod 755 frontend
chmod 644 frontend/*
"${old[@]}" config -q
"${old[@]}" up -d --build api nginx
"${old[@]}" exec -T nginx nginx -t
"${old[@]}" exec -T api python -c 'import urllib.request,urllib.error; import time
for i in range(20):
 try:
  urllib.request.urlopen("http://127.0.0.1:8000/api/products",timeout=2);break
 except Exception:
  time.sleep(1)
else: raise SystemExit("API startup check failed")'
trap - ERR
"${old[@]}" ps
printf '\nBackup: %s\n' "$backup"
openssl x509 -in certs/shop.crt -noout -fingerprint -sha256
