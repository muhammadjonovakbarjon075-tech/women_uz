@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set MIRRA_NO_PAUSE=1
echo MIRRA ishga tushirilmoqda...
echo.

rem Python'ni topamiz: avval "py" (python.org o'rnatuvchisi), keyin "python"
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys" >nul 2>nul && set "PY=python"
if not defined PY (
  echo [XATO] Python topilmadi.
  echo  1. https://www.python.org/downloads/ dan Python'ni yuklab oling.
  echo  2. O'rnatishda "Add python.exe to PATH" belgisini qo'ying.
  echo  3. Kompyuterni qayta yoqib, bu faylni yana ishga tushiring.
  goto :end
)

if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import flask, simple_websocket, requests, cryptography" >nul 2>nul || goto :install
  goto :run
)

:install
echo Birinchi marta: kutubxonalar o'rnatilmoqda, 1-2 daqiqa kuting...
if exist ".venv" rmdir /s /q ".venv"
%PY% -m venv .venv
if errorlevel 1 (
  echo [XATO] Virtual muhit yaratib bo'lmadi.
  goto :end
)
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo [XATO] Kutubxonalarni o'rnatib bo'lmadi. Internet ulanishini tekshiring.
  goto :end
)

:run
".venv\Scripts\python.exe" run.py

:end
echo.
echo Agar xato chiqqan bo'lsa, yuqoridagi yozuvni nusxalab yuboring.
pause
