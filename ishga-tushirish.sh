#!/usr/bin/env bash
# MIRRA'ni ishga tushirish (Mac / Linux): bash ishga-tushirish.sh
cd "$(dirname "$0")" || exit 1
PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ]; then
  echo "[XATO] Python topilmadi. https://www.python.org/downloads/ dan o'rnating."
  exit 1
fi
if ! .venv/bin/python -c "import flask, simple_websocket, requests, cryptography" >/dev/null 2>&1; then
  echo "Birinchi marta: kutubxonalar o'rnatilmoqda, 1-2 daqiqa kuting..."
  rm -rf .venv
  if ! "$PY" -m venv .venv; then
    echo "[XATO] Virtual muhit yaratib bo'lmadi. Linux'da: sudo apt install python3-venv"
    exit 1
  fi
  if ! .venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt; then
    echo "[XATO] Kutubxonalarni o'rnatib bo'lmadi. Internet ulanishini tekshiring."
    exit 1
  fi
fi
exec .venv/bin/python run.py
