#!/usr/bin/env bash
# MIRRA'ni ishga tushirish (Mac / Linux): bash ishga-tushirish.sh
set -e
cd "$(dirname "$0")"
PY=$(command -v python3 || command -v python || true)
if [ -z "$PY" ]; then echo "Python topilmadi. https://www.python.org/downloads/ dan o'rnating."; exit 1; fi
if [ ! -d .venv ]; then
  echo "Birinchi marta: kutubxonalar o'rnatilmoqda, 1-2 daqiqa kuting..."
  "$PY" -m venv .venv
  .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
fi
exec .venv/bin/python run.py
