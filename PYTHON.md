# MIRRA: Python versiyasi

MIRRA — salon uchun sun'iy intellektli ko'zgu. Ilovada quyidagilar bor:

- soch rangi, qosh, lab, tirnoq va xinani kamerada sinab ko'rish;
- usta bilan chat va band qilish;
- parvarish bo'limi;
- admin panel;
- o'zbek va rus tillari.

Server **Python (Flask)** da yozilgan. Sayt tayyor holda `dist/` papkasida turibdi, shuning uchun **Node.js kerak emas**.

## 1. Python o'rnating (bir marta)

1. https://www.python.org/downloads/ saytidan **Python 3.10 yoki yangirog'ini** yuklab oling.
2. Windows'da o'rnatayotganda **"Add python.exe to PATH"** belgisini albatta qo'ying.

Tekshirish uchun terminalga yozing:

```
python --version
```

Mac yoki Linux'da `python` o'rniga `python3` deb yozing.

## 2. Eng oson usul: bitta faylni ishga tushirish

- **Windows:** `ishga-tushirish.bat` faylini ikki marta bosing.
- **Mac/Linux:** terminalda `bash ishga-tushirish.sh` deb yozing.

Birinchi marta kutubxonalar o'rnatiladi (1–2 daqiqa). Keyin brauzer o'zi ochiladi: **http://localhost:8787**

## 3. Yoki terminal orqali, qo'lda

Zip'ni oching, terminalni shu papkada oching va yozing:

```
python -m pip install -r requirements.txt
python run.py
```

Keyin brauzerda **http://localhost:8787** ni oching. To'xtatish uchun terminalda `Ctrl + C` bosing.


## Nimani sinab ko'rish mumkin

| Bo'lim | Qanday |
|---|---|
| **Ko'zgu** | "Kamerani yoqish" yoki "Surat yuklash". Soch, qosh, lab, tirnoq va xinani tanlang. |
| **Chat (mijoz)** | Chat → "Men mijozman" → istalgan raqam (masalan, `90 123 45 67`). Kod ekranda ko'rinadi (demo rejim). |
| **Chat (usta)** | Boshqa brauzer oynasida: Chat → "Men ustaman" → `+998 90 000 00 01`. Bu demo usta. |
| **Admin** | http://localhost:8787/admin. Kod: `mirra-admin`, uni `.env` faylida o'zgartiring. |
| **Rus tili** | Yuqoridagi **RU** tugmasi. |

Kamera faqat `localhost` yoki `https://` manzilda ishlaydi. Bu brauzerning xavfsizlik qoidasi.

AI natijalari taxminiy vizual ko'rinish. Haqiqiy natija sochingiz holatiga bog'liq, shuning uchun ustangiz bilan maslahatlashing.

## Xato chiqsa

| Xato | Yechim |
|---|---|
| `'python' is not recognized` yoki `Python was not found` | Python o'rnatilmagan yoki PATH'ga qo'shilmagan. Python'ni qayta o'rnating va **"Add python.exe to PATH"** belgisini qo'ying. Yoki `python` o'rniga `py` deb yozing. |
| `'pip' is not recognized` | `pip install` o'rniga `python -m pip install` deb yozing. |
| `can't open file 'run.py'` | Terminal noto'g'ri papkada ochilgan. Zip ichidagi `mirra` papkasiga kiring, chunki `run.py` o'sha yerda. |
| `externally-managed-environment` (Mac/Linux) | `bash ishga-tushirish.sh` dan foydalaning: u alohida muhit yaratadi. |
| `No module named flask` | Kutubxonalar o'rnatilmagan: `python -m pip install -r requirements.txt` |
| Sahifa ochilmayapti | Terminalda `MIRRA serveri: http://localhost:...` qatoridagi manzilni oching. Port band bo'lsa, server o'zi keyingi portni tanlaydi (8788, 8789...). |
| Kamera yoqilmayapti | Manzil `localhost` bo'lishi kerak. Brauzerda kameraga ruxsat bering. |

Boshqa xato chiqsa, terminaldagi yozuvni **to'liq** nusxalab yuboring.

## Sozlamalar (ixtiyoriy)

1. `.env.example` faylini nusxalab, nomini `.env` qiling.
2. Faqat kerakli qatorlarni to'ldiring.

Hech narsa to'ldirmasangiz, ilova demo rejimda to'liq ishlaydi.

- `ADMIN_CODE`: admin panel kodi. **Internetga chiqarishdan oldin albatta o'zgartiring.**
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`: Telegram orqali kirish va bildirishnomalar (bepul, @BotFather orqali).
- `YOUTUBE_API_KEY`: parvarish bo'limiga YouTube'dagi eng foydali videolarni avtomatik olish (bepul).
- `PAYME_*`, `CLICK_*`: oldindan to'lov.
- `ESKIZ_*`: SMS orqali kirish (pullik).

`.env` faylini hech kimga bermang va GitHub'ga yuklamang.

## Ma'lumotlar qayerda saqlanadi

Hammasi `data/` papkasida:

- `data/mirra.db`: baza;
- `data/uploads/`: chatdagi rasmlar;
- `data/vapid.json`: push kalitlari.

Zaxira nusxa olish uchun shu papkani nusxalang.

## Testlar

```
pip install -r requirements-dev.txt
python -m pytest
```

29 ta test bor. Ular kirish, chat, band qilish, Payme, Click, Telegram bot, admin va xavfsizlikni tekshiradi.

## Fayllar

```
run.py              — ishga tushirish
pyserver/app.py     — HTTP API + WebSocket chat
pyserver/db.py      — SQLite baza
pyserver/payments.py, telegram.py, push.py, sms.py, youtube.py, i18n.py
dist/               — tayyor sayt (HTML/JS/CSS + AI modellar)
tests_py/           — testlar
```

Saytning manba kodi (`src/`) GitHub'dagi loyihada turibdi. Uni o'zgartirib qayta yig'ish (`npm run build`) uchungina Node.js kerak bo'ladi. Ilovani ishlatish uchun Node.js shart emas.
