#!/usr/bin/env bash
set -euo pipefail

REMOTE_DIR="${1:-/data/orthoflow}"
REMOTE_DIR="${REMOTE_DIR/#\~/$HOME}"
SETUP_HASH="${2:-}"
REPO_DIR="${REMOTE_DIR}/repo"
VENV_DIR="${REMOTE_DIR}/venv"
MARKER_FILE="${REMOTE_DIR}/.setup_done"
LOCK_FILE="${REPO_DIR}/tools/conda-env.lock.yml"
if [ ! -f "${LOCK_FILE}" ] && [ -f "${REMOTE_DIR}/conda-env.lock.yml" ]; then
  LOCK_FILE="${REMOTE_DIR}/conda-env.lock.yml"
fi

if [ "$(id -u)" -eq 0 ]; then
  echo "ERROR: run remote_setup.sh as a non-root user." >&2
  exit 1
fi

if [ ! -f "${LOCK_FILE}" ]; then
  echo "ERROR: conda-env.lock.yml not found in ${REPO_DIR}/tools or ${REMOTE_DIR}." >&2
  exit 1
fi

mkdir -p "${REMOTE_DIR}/jobs" "${REPO_DIR}"
rm -f "${MARKER_FILE}"

echo "[1/4] Fetching micromamba..."
TMP_ROOT="$(mktemp -d)"
trap 'rm -rf "${TMP_ROOT}"' EXIT
MM_BIN="${TMP_ROOT}/micromamba"
if command -v curl >/dev/null 2>&1; then
  curl -fsSL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C "${TMP_ROOT}" --strip-components=1 bin/micromamba
elif command -v wget >/dev/null 2>&1; then
  wget -qO- https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj -C "${TMP_ROOT}" --strip-components=1 bin/micromamba
else
  echo "ERROR: Neither curl nor wget available to fetch micromamba." >&2
  exit 1
fi
chmod +x "${MM_BIN}"

echo "[2/4] Creating locked conda-forge environment from ${LOCK_FILE}..."
export MAMBA_ROOT_PREFIX="${REMOTE_DIR}/mamba_root"
mkdir -p "${MAMBA_ROOT_PREFIX}"
rm -rf "${VENV_DIR}.partial"
if ! "${MM_BIN}" create -y -p "${VENV_DIR}.partial" -f "${LOCK_FILE}"; then
  rm -rf "${VENV_DIR}.partial"
  echo "ERROR: micromamba create failed; cleaned up partial state." >&2
  exit 1
fi
rm -rf "${VENV_DIR}"
mv "${VENV_DIR}.partial" "${VENV_DIR}"
export PATH="${VENV_DIR}/bin:${PATH}"

echo "[3/4] Printing locked environment versions..."
if [ -f "${VENV_DIR}/etc/fonts/fonts.conf" ]; then
  export FONTCONFIG_FILE="${VENV_DIR}/etc/fonts/fonts.conf"
elif [ -f "/etc/fonts/fonts.conf" ]; then
  export FONTCONFIG_FILE="/etc/fonts/fonts.conf"
fi
"${VENV_DIR}/bin/python" -c "import sys, manim, manimpango, numpy, PIL; print(f'python={sys.version.split()[0]} manim={manim.__version__} manimpango={manimpango.__version__} numpy={numpy.__version__} pillow={PIL.__version__}')"
"${VENV_DIR}/bin/ffmpeg" -version 2>/dev/null | head -n 1 || true
"${VENV_DIR}/bin/fc-list" : family 2>/dev/null | grep -i "Liberation Sans" | sort -u | head -n 5 || true
echo "git: $(git --version 2>&1 || echo MISSING)"
echo "tmux: $(tmux -V 2>&1 || echo MISSING)"

echo "[4/4] Running tools/doctor.py (if repo synced with bundled fonts)..."
if [ -f "${REPO_DIR}/tools/doctor.py" ] && [ -f "${REPO_DIR}/assets/fonts/LiberationSans-Regular.ttf" ]; then
  (cd "${REPO_DIR}" && "${VENV_DIR}/bin/python" tools/doctor.py)
else
  echo "NOTE: ${REPO_DIR}/tools/doctor.py or bundled fonts not synced yet; run 'remote.py sync' then 'remote.py doctor'."
fi

if [ -n "${SETUP_HASH}" ]; then
  printf '%s\n' "${SETUP_HASH}" > "${MARKER_FILE}"
fi
echo "REMOTE SETUP OK"
