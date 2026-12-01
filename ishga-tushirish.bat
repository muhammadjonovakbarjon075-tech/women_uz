@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo MIRRA ishga tushirilmoqda...
where python >nul 2>nul
if errorlevel 1 (
  echo Python topilmadi. https://www.python.org/downloads/ dan o'rnating va "Add python.exe to PATH" belgisini qo'ying.
  pause
  exit /b 1
)
if not exist .venv (
  echo Birinchi marta: kutubxonalar o'rnatilmoqda, 1-2 daqiqa kuting...
  python -m venv .venv || goto :err
  .venv\Scripts\python -m pip install --disable-pip-version-check -q -r requirements.txt || goto :err
)
.venv\Scripts\python run.py
pause
exit /b 0
:err
echo Xatolik yuz berdi. Yuqoridagi yozuvni nusxalab yuboring.
pause
exit /b 1
