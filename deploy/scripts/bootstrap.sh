#!/usr/bin/env bash
# Fresh-VPS bootstrap: install Docker, harden SSH, create app user, clone repo.
# Re-runnable; safe to invoke as `curl ... | bash` on a clean Ubuntu 24.04 box.
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/your-org/cybershishya.git}"
APP_USER="${APP_USER:-cybershishya}"
APP_DIR="${APP_DIR:-/opt/cybershishya}"

if [[ $EUID -ne 0 ]]; then
  echo "Run as root (or via sudo)." >&2
  exit 1
fi

echo ">>> Updating apt cache..."
apt-get update -y

echo ">>> Installing baseline tools..."
apt-get install -y \
  curl ca-certificates gnupg lsb-release ufw fail2ban git \
  cron unattended-upgrades

echo ">>> Installing Docker engine + compose v2..."
if ! command -v docker >/dev/null; then
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
    | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
  chmod a+r /etc/apt/keyrings/docker.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -y
  apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
systemctl enable --now docker

echo ">>> Creating app user '${APP_USER}'..."
if ! id "$APP_USER" >/dev/null 2>&1; then
  useradd -m -s /bin/bash "$APP_USER"
fi
usermod -aG docker "$APP_USER"

echo ">>> Cloning repo to ${APP_DIR}..."
if [[ ! -d "$APP_DIR/.git" ]]; then
  git clone "$REPO_URL" "$APP_DIR"
fi
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

echo ">>> Configuring UFW (allow 22, 80, 443)..."
ufw --force reset >/dev/null
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp comment 'SSH'
ufw allow 80/tcp comment 'HTTP (Caddy ACME)'
ufw allow 443/tcp comment 'HTTPS'
ufw allow 443/udp comment 'HTTP/3'
ufw --force enable

echo ">>> Hardening SSH..."
SSHD=/etc/ssh/sshd_config
sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication no/' "$SSHD"
sed -i 's/^#\?PermitRootLogin .*/PermitRootLogin prohibit-password/' "$SSHD"
sed -i 's/^#\?ChallengeResponseAuthentication .*/ChallengeResponseAuthentication no/' "$SSHD"
systemctl reload ssh || systemctl reload sshd || true

echo ">>> Enabling fail2ban..."
systemctl enable --now fail2ban

echo ">>> Enabling unattended-upgrades..."
dpkg-reconfigure -f noninteractive unattended-upgrades

echo ">>> Bootstrap complete."
echo
echo "Next steps (run as ${APP_USER}):"
echo "  cd ${APP_DIR}"
echo "  ./deploy/scripts/generate-secrets.sh"
echo "  edit .env.production: set CF_API_TOKEN, CADDY_ACME_EMAIL, DOMAIN_ROOT"
echo "  ./deploy/scripts/deploy.sh"
echo "  crontab deploy/crontab.prod"
