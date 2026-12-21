#!/usr/bin/env bash
set -euo pipefail

REMOTE_DIR="${1:-$HOME/orthoflow}"
REMOTE_DIR="${REMOTE_DIR/#\~/$HOME}"
REPO_DIR="${REMOTE_DIR}/repo"
VENV_DIR="${REMOTE_DIR}/venv"

if [ "$(id -u)" -eq 0 ]; then
  echo "ERROR: run remote_setup.sh as a non-root user (sudo is used only for apt)." >&2
  exit 1
fi

echo "[1/5] Installing system dependencies (Debian/Ubuntu)..."
sudo apt-get update -qq
sudo apt-get install -y -qq \
  python3-venv python3-pip build-essential pkg-config \
  libcairo2-dev libpango1.0-dev ffmpeg fonts-liberation \
  fontconfig git tmux

echo "[2/5] Preparing directory and venv in ${VENV_DIR}..."
mkdir -p "${REMOTE_DIR}/jobs"
if [ ! -x "${VENV_DIR}/bin/python" ]; then
  python3 -m venv "${VENV_DIR}"
fi
"${VENV_DIR}/bin/pip" install --upgrade pip -q

echo "[3/5] Installing pinned Python dependencies..."
if [ -f "${REPO_DIR}/requirements.txt" ]; then
  "${VENV_DIR}/bin/pip" install -q -r "${REPO_DIR}/requirements.txt"
elif [ -f "./requirements.txt" ]; then
  "${VENV_DIR}/bin/pip" install -q -r "./requirements.txt"
else
  echo "ERROR: requirements.txt not found in ${REPO_DIR} or current directory." >&2
  exit 1
fi

echo "[4/5] Verifying Arial metric-compatible font..."
fc-cache -f >/dev/null 2>&1 || true
FONT_MATCH="$(fc-match Arial || true)"
echo "fc-match Arial -> ${FONT_MATCH}"
echo "${FONT_MATCH}" | grep -Eqi "liberation sans|arial" || {
  echo "ERROR: fc-match Arial did not resolve to Liberation Sans or Arial." >&2
  exit 1
}

echo "[5/5] Running tools/doctor.py..."
if [ -f "${REPO_DIR}/tools/doctor.py" ]; then
  (cd "${REPO_DIR}" && "${VENV_DIR}/bin/python" tools/doctor.py)
else
  echo "NOTE: ${REPO_DIR}/tools/doctor.py not present yet; run 'remote.py sync' then 'remote.py doctor'."
fi
echo "REMOTE SETUP OK"
