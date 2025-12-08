#!/usr/bin/env bash

set -euo pipefail

# Flojoy Studio Raspberry Pi setup script
# - Installs system packages, Node 20 + pnpm, Poetry
# - Installs project Python and Node dependencies
# Usage: from repo root run: bash scripts/install_rpi.sh
# Flags:
#   --install-packaging-deps   Install extra tools to build Linux packages (electron-builder)

GREEN="\033[0;32m"; YELLOW="\033[1;33m"; RED="\033[0;31m"; NC="\033[0m"

want_packaging=0
for arg in "$@"; do
  case "$arg" in
    --install-packaging-deps)
      want_packaging=1
      shift
      ;;
    *) ;;
  esac
done

log() { echo -e "${GREEN}==>${NC} $*"; }
warn() { echo -e "${YELLOW}==> WARN:${NC} $*"; }
err() { echo -e "${RED}==> ERROR:${NC} $*"; }

require_cmd() { command -v "$1" >/dev/null 2>&1; }

if [[ ! -f "package.json" || ! -f "pyproject.toml" ]]; then
  warn "This does not look like the repo root. Continuing anyway."
fi

arch=$(uname -m)
# Load OS info safely; ID_LIKE may be unset on some systems
if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  . /etc/os-release || true
fi
os_like="${ID_LIKE:-}${ID_LIKE:+ }${ID:-}"
if [[ -z "$os_like" ]]; then os_like="unknown"; fi
log "Detected arch: $arch | OS: $os_like"

if ! grep -qiE 'debian|raspbian|ubuntu' <<<"$os_like"; then
  warn "This script targets Debian/Raspberry Pi OS/Ubuntu."
fi

export DEBIAN_FRONTEND=noninteractive

log "Updating apt package lists and upgrading..."
sudo apt update -y
sudo apt upgrade -y

log "Installing core build and system libraries..."
sudo apt install -y \
  git curl ca-certificates build-essential pkg-config \
  python3.11 python3.11-venv python3.11-dev python3-pip \
  libssl-dev libffi-dev \
  libusb-1.0-0 libusb-1.0-0-dev \
  libgl1 libglib2.0-0 libnss3 libxss1 libasound2 libxtst6 \
  libatk-bridge2.0-0 libgtk-3-0 libdrm2 libgbm1 libxkbcommon0

if [[ $want_packaging -eq 1 ]]; then
  log "Installing packaging utilities (xz-utils, fakeroot, rpm)..."
  sudo apt install -y xz-utils fakeroot rpm
fi

if ! require_cmd node; then
  log "Installing Node.js 20 (NodeSource)..."
  curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
  sudo apt install -y nodejs
else
  log "Node.js already installed: $(node -v)"
fi

log "Enabling Corepack and activating pnpm@9.0.6..."
sudo corepack enable || true
corepack prepare pnpm@9.0.6 --activate
log "pnpm version: $(pnpm -v)"

if ! require_cmd poetry; then
  log "Installing Poetry..."
  curl -sSL https://install.python-poetry.org | python3 -
  # Ensure this shell sees poetry
  export PATH="$HOME/.local/bin:$PATH"
else
  log "Poetry already installed: $(poetry --version)"
fi

# Ensure poetry uses Python 3.11
if require_cmd poetry; then
  log "Configuring Poetry to use Python 3.11..."
  poetry env use python3.11 || true
fi

log "Installing Python dependencies with Poetry..."
poetry install

log "Installing Node dependencies with pnpm..."
pnpm install

log "All set!"
cat << 'EOF'

Next steps:
- Run backend only:    pnpm backend
- Run UI only:         pnpm dev
- Run both (dev):      pnpm start-project

Tips:
- If Electron fails due to GPU/driver issues on the Pi, try:
    LIBGL_ALWAYS_SOFTWARE=1 pnpm start-project
- To build a Linux package (optional):
    pnpm electron-package:linux
  If you used --install-packaging-deps, required tools are already installed.

EOF
