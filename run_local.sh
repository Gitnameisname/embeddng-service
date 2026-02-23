#!/usr/bin/env bash
set -euo pipefail

# =========================
# Embedding Service - Local Runner
# =========================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

VENV_DIR="${VENV_DIR:-.venv}"
PYTHON_BIN="${PYTHON_BIN:-python3.13}"

# (옵션) .env 로드 (없어도 됨)
if [[ -f ".env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source ".env"
  set +a
fi

# 기본값 (env로 override 가능)
export HOST="${HOST:-0.0.0.0}"
export PORT="${PORT:-8100}"
export MODEL_ID="${MODEL_ID:-google/embeddinggemma-300m}"
export DEVICE="${DEVICE:-cpu}"          # cpu | cuda
export NORMALIZE="${NORMALIZE:-true}"   # true | false
export OFFLINE_ONLY=true
export MODELS_DIR=./models

echo "== Embedding Service Local Runner =="
echo "ROOT_DIR  : $ROOT_DIR"
echo "PYTHON    : $PYTHON_BIN"
echo "VENV_DIR  : $VENV_DIR"
echo "HOST:PORT : $HOST:$PORT"
echo "MODEL_ID  : $MODEL_ID"
echo "DEVICE    : $DEVICE"
echo "NORMALIZE : $NORMALIZE"
echo

# 1) venv 준비
if [[ ! -d "$VENV_DIR" ]]; then
  echo "[1/3] Creating venv at $VENV_DIR ..."
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

# 2) activate
# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

# 3) deps 설치
echo "[2/3] Installing dependencies ..."
python -m pip install -U pip wheel setuptools
python -m pip install -r requirements.txt

# 4) 서버 실행 (reload는 개발 편의)
echo "[3/3] Starting server ..."
echo "Tip: HF_TOKEN이 필요하면 'export HF_TOKEN=...' 또는 .env에 넣으세요."
echo
exec python -m uvicorn app.main:app --host "$HOST" --port "$PORT" --reload
