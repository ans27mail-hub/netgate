#!/bin/bash
# NetGate installer for a fresh Ubuntu 24.04 container (Proxmox LXC) - no Docker.
# Run as root in the container's console:
#   export GH_TOKEN=<your read-only GitHub token>
#   curl -fsSL -H "Authorization: token $GH_TOKEN" https://raw.githubusercontent.com/ans27mail-hub/netgate/main/install.sh | bash
#
# It installs, straight on the container, everything the Docker setup used to run:
#   PostgreSQL 16 and Redis (from Ubuntu), NetGate (web, worker, night worker, scheduler, backups),
#   the renderer (headless Chromium via Playwright) and SearXNG (the private search engine).
# Each part is a system service (starts on boot, restarts if it stops). Only the NetGate website is
# reachable from the network; the database, queue, renderer and search engine listen inside the container.
# Afterwards use the same command as before: netgate update / versions / rollback / backup / restore / status / logs.
set -euo pipefail

REPO="https://github.com/ans27mail-hub/netgate"
BASE=/opt/netgate
APP="$BASE/app"
PLAYWRIGHT_VERSION="1.48.0"

say() { printf '\n\033[1;34m== %s\033[0m\n' "$1"; }
die() { printf '\n\033[1;31mStopped: %s\033[0m\n' "$1" >&2; exit 1; }

[ "$(id -u)" = "0" ] || die "run this as root (log in as root in the container console)."
. /etc/os-release
[ "${ID:-}" = "ubuntu" ] || die "this installer is for Ubuntu 24.04."
case "${VERSION_ID:-}" in 24.04) ;; *) echo "Note: made for Ubuntu 24.04, this is ${VERSION_ID:-unknown}. Going on." ;; esac
[ -e /etc/netgate/native ] && die "NetGate is already installed here. Use: netgate update"

TOKEN="${GH_TOKEN:-}"
if [ -z "$TOKEN" ] && [ -r /dev/tty ]; then
  printf 'GitHub token (read-only, for the private NetGate repository): '
  read -r -s TOKEN < /dev/tty
  echo
fi
[ -n "$TOKEN" ] || die "no GitHub token. Run: export GH_TOKEN=<token>  and start again."

say "1/8 Ubuntu packages (PostgreSQL 16, Redis, Python)"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q git curl ca-certificates openssl python3 python3-venv python3-dev build-essential \
  libxml2-dev libxslt1-dev zlib1g-dev libffi-dev libssl-dev postgresql redis-server
systemctl enable --now postgresql redis-server

say "2/8 A system user for NetGate"
id netgate >/dev/null 2>&1 || useradd --system --home-dir "$BASE" --create-home --shell /usr/sbin/nologin netgate
install -d -o netgate -g netgate -m 750 "$BASE" "$BASE/backups" "$BASE/bin"
as_ng() { runuser -u netgate -- env HOME="$BASE" "$@"; }

say "3/8 NetGate code from GitHub"
# The token is kept only for the netgate user (mode 600), so 'netgate update' can fetch later.
umask 077
printf 'https://x-access-token:%s@github.com\n' "$TOKEN" > "$BASE/.git-credentials"
chown netgate:netgate "$BASE/.git-credentials"
umask 022
as_ng git config --global credential.helper "store --file=$BASE/.git-credentials"
if [ -d "$APP/.git" ]; then
  # running the installer again: get the newest code (settings in .env are kept)
  as_ng git -C "$APP" fetch -q origin && as_ng git -C "$APP" reset -q --hard origin/main
else
  as_ng git clone -q "$REPO" "$APP"
fi

say "4/8 Database"
# Keep the password of an earlier run (the settings file already has it), else make a new one
DBPASS=""
[ -f "$APP/.env" ] && DBPASS=$(grep -E '^POSTGRES_PASSWORD=' "$APP/.env" | tail -1 | cut -d= -f2-)
[ -n "$DBPASS" ] || DBPASS=$(openssl rand -hex 24)
if runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='netgate'" | grep -q 1; then
  runuser -u postgres -- psql -q -c "ALTER ROLE netgate WITH LOGIN PASSWORD '$DBPASS'"
else
  runuser -u postgres -- psql -q -c "CREATE ROLE netgate WITH LOGIN PASSWORD '$DBPASS'"
fi
# Always UTF-8: a container without a language setting would otherwise get SQL_ASCII, which NetGate can't read.
ENC=$(runuser -u postgres -- psql -tAc "SELECT pg_encoding_to_char(encoding) FROM pg_database WHERE datname='netgate'")
if [ -n "$ENC" ] && [ "$ENC" != "UTF8" ]; then
  TABLES=$(runuser -u postgres -- psql -d netgate -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema='public'")
  if [ "$TABLES" = "0" ]; then
    echo "   The empty database is $ENC - making it again as UTF-8."
    runuser -u postgres -- dropdb netgate
    ENC=""
  else
    die "the netgate database is $ENC and has data. Back it up and ask for help before going on."
  fi
fi
[ -n "$ENC" ] || runuser -u postgres -- createdb -O netgate -E UTF8 -T template0 --locale=C.UTF-8 netgate

say "5/8 Settings (.env)"
if [ ! -f "$APP/.env" ]; then
  umask 077
  cat > "$APP/.env" <<EOF
# NetGate settings (installed without Docker). 'netgate update' keeps this file.
POSTGRES_PASSWORD=$DBPASS
DATABASE_URL=postgresql+psycopg://netgate:$DBPASS@127.0.0.1:5432/netgate
REDIS_URL=redis://127.0.0.1:6379/0
SEARXNG_URL=http://127.0.0.1:8888
SEARXNG_SECRET=$(openssl rand -hex 32)
APP_SECRET_KEY=$(openssl rand -hex 32)

# Ollama runs on the iMac (uses its GPU); NetGate reaches it over the LAN
OLLAMA_URL=http://192.168.33.17:11434
MODEL=qwen3:8b

# Pages read per Discover / per Enrich (more crawler options: Settings -> Crawler)
MAX_PAGES=15
ENRICH_PAGES=6

# Headless browser for JavaScript pages (the renderer service)
RENDER_URL=http://127.0.0.1:3000

# Port NetGate opens on. Change it here, then: netgate restart
NETGATE_PORT=8095

# Backups (Settings -> Backups) and the local time for them
BACKUP_DIR=$BASE/backups
TZ=Asia/Karachi
EOF
  umask 022
  chown netgate:netgate "$APP/.env"
  chmod 600 "$APP/.env"
fi

say "6/8 Python libraries for NetGate"
[ -x "$BASE/venv/bin/python" ] || as_ng python3 -m venv "$BASE/venv"
as_ng "$BASE/venv/bin/pip" install -q -U pip
as_ng "$BASE/venv/bin/pip" install -q -r "$APP/requirements.txt"

say "7/8 Renderer (headless Chromium) and SearXNG (search engine) - this takes a few minutes"
[ -x "$BASE/renderer-venv/bin/python" ] || as_ng python3 -m venv "$BASE/renderer-venv"
as_ng "$BASE/renderer-venv/bin/pip" install -q "playwright==$PLAYWRIGHT_VERSION"
"$BASE/renderer-venv/bin/playwright" install-deps chromium
as_ng env PLAYWRIGHT_BROWSERS_PATH="$BASE/ms-playwright" "$BASE/renderer-venv/bin/playwright" install chromium

[ -d "$BASE/searxng-src/.git" ] || as_ng git clone -q --depth 1 https://github.com/searxng/searxng "$BASE/searxng-src"
[ -x "$BASE/searxng-venv/bin/python" ] || as_ng python3 -m venv "$BASE/searxng-venv"
as_ng "$BASE/searxng-venv/bin/pip" install -q -U pip setuptools wheel pyyaml msgspec typing_extensions pybind11
as_ng "$BASE/searxng-venv/bin/pip" install -q -r "$BASE/searxng-src/requirements.txt"
(cd "$BASE/searxng-src" && as_ng "$BASE/searxng-venv/bin/pip" install -q --use-pep517 --no-build-isolation -e .)

say "8/8 Services and the netgate command"
install -d -m 755 /etc/netgate
echo "installed $(date -u +%Y-%m-%dT%H:%M:%SZ)" > /etc/netgate/native
ln -sf "$APP/netgate" /usr/local/bin/netgate
chmod 755 "$APP/netgate"
"$APP/netgate" setup
"$APP/netgate" restart

IP=$(hostname -I 2>/dev/null | awk '{print $1}')
PORT=$(grep -E '^NETGATE_PORT=' "$APP/.env" | tail -1 | cut -d= -f2-)
printf '\n\033[1;32mNetGate is installed: http://%s:%s\033[0m\n' "${IP:-this-container}" "${PORT:-8095}"
echo "Open it, create the first admin account, then see README.md (Moving from Docker) to bring your data across."
echo "Check the parts with: netgate status"
