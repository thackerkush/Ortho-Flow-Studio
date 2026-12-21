#!/usr/bin/env bash
set -euo pipefail

REMOTE_DIR="${1:-/data/orthoflow}"
REMOTE_DIR="${REMOTE_DIR/#\~/$HOME}"
SETUP_HASH="${2:-}"
REPO_DIR="${REMOTE_DIR}/repo"
VENV_DIR="${REMOTE_DIR}/venv"
MARKER_FILE="${REMOTE_DIR}/.setup_done"

if [ "$(id -u)" -eq 0 ]; then
  echo "ERROR: run remote_setup.sh as a non-root user (sudo is used only for apt)." >&2
  exit 1
fi

mkdir -p "${REMOTE_DIR}/jobs" "${REPO_DIR}"
rm -f "${MARKER_FILE}"

REQ_FILE="${REPO_DIR}/requirements.txt"
if [ ! -f "${REQ_FILE}" ] && [ -f "${REMOTE_DIR}/requirements.txt" ]; then
  REQ_FILE="${REMOTE_DIR}/requirements.txt"
fi
if [ ! -f "${REQ_FILE}" ]; then
  echo "ERROR: requirements.txt not found in ${REPO_DIR} or ${REMOTE_DIR}." >&2
  exit 1
fi

install_with_apt() {
  echo "[1/5] Installing system dependencies via apt (sudo -n)..."
  sudo -n apt-get update -qq
  sudo -n DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
    python3-venv python3-pip build-essential pkg-config \
    libcairo2-dev libpango1.0-dev ffmpeg fonts-liberation \
    fontconfig git tmux
  echo "[2/5] Preparing venv in ${VENV_DIR}..."
  if [ ! -x "${VENV_DIR}/bin/python" ]; then
    python3 -m venv "${VENV_DIR}"
  fi
  "${VENV_DIR}/bin/pip" install --upgrade pip -q
  echo "[3/5] Installing pinned Python dependencies..."
  "${VENV_DIR}/bin/pip" install -q -r "${REQ_FILE}"
}

install_userspace_micromamba() {
  local tmp_root
  tmp_root="$(mktemp -d)"
  trap 'rm -rf "${tmp_root}"' RETURN
  local missing=""
  for cmd in python3 ffmpeg fc-match tmux; do
    command -v "${cmd}" >/dev/null 2>&1 || missing="${missing} ${cmd}"
  done
  echo "WARNING: apt/sudo unavailable or failed. Missing tools:${missing:- (libs/dev headers)}."
  echo "[fallback] Attempting user-space micromamba (conda-forge) install into ${VENV_DIR}..."
  if ! command -v curl >/dev/null 2>&1 && ! command -v wget >/dev/null 2>&1; then
    echo "ERROR: Neither curl nor wget available to fetch micromamba." >&2
    return 1
  fi
  local mm_bin="${tmp_root}/micromamba"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C "${tmp_root}" --strip-components=1 bin/micromamba
  else
    wget -qO- https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C "${tmp_root}" --strip-components=1 bin/micromamba
  fi
  chmod +x "${mm_bin}"
  rm -rf "${VENV_DIR}.partial"
  if ! "${mm_bin}" create -y -p "${VENV_DIR}.partial" -c conda-forge \
      python=3.13 manim=0.22.1 numpy=2.3.2 pillow=12.3.0 ffmpeg cairo pango fonts-liberation fontconfig git tmux; then
    rm -rf "${VENV_DIR}.partial"
    echo "ERROR: micromamba user-space install failed; cleaned up partial state." >&2
    return 1
  fi
  rm -rf "${VENV_DIR}"
  mv "${VENV_DIR}.partial" "${VENV_DIR}"
  export PATH="${VENV_DIR}/bin:${PATH}"
}

if command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1 && sudo -n true 2>/dev/null; then
  if ! install_with_apt; then
    echo "WARNING: apt install failed; falling back to user-space micromamba."
    install_userspace_micromamba
  fi
else
  install_userspace_micromamba
fi

echo "[4/5] Verifying Arial metric-compatible font..."
fc-cache -f >/dev/null 2>&1 || true
FONT_MATCH="$(fc-match Arial || true)"
echo "fc-match Arial -> ${FONT_MATCH}"
echo "${FONT_MATCH}" | grep -Eqi "liberation sans|arial" || {
  echo "ERROR: fc-match Arial did not resolve to Liberation Sans or Arial." >&2
  exit 1
}

echo "[5/5] Checking python3/system versions and running tools/doctor.py..."
echo "python3: $(python3 --version 2>&1 || echo MISSING)"
echo "ffmpeg: $(ffmpeg -version 2>/dev/null | head -n 1 || echo MISSING)"
echo "git: $(git --version 2>&1 || echo MISSING)"
echo "tmux: $(tmux -V 2>&1 || echo MISSING)"
if [ -f "${REPO_DIR}/tools/doctor.py" ]; then
  (cd "${REPO_DIR}" && "${VENV_DIR}/bin/python" tools/doctor.py)
else
  echo "NOTE: ${REPO_DIR}/tools/doctor.py not present yet; run 'remote.py sync' then 'remote.py doctor'."
fi

if [ -n "${SETUP_HASH}" ]; then
  printf '%s\n' "${SETUP_HASH}" > "${MARKER_FILE}"
fi
echo "REMOTE SETUP OK"
