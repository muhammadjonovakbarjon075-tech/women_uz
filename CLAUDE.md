# Women UZ

O'zbekiston xotin-qizlari uchun: hunar o'rganish (Akademiya), uyda ishlash buyurtmalari, AI maslahatchi,
tikuv studiyasi (mato hisobi, andoza, joylashtirish), imkoniyatlar/yangiliklar sahifasi, MFY faoli bilan aloqa.
Asosiy til: o'zbek (lotin). Auditoriya: asosan telefondan kiradigan, texnikaga unchalik o'rganmagan ayollar.

## Stek
- Backend: Python 3.12, Flask (blueprintlar), SQLAlchemy 2 + Alembic (Flask-Migrate orqali), PostgreSQL (prod) / SQLite (lokal), gunicorn
- Frontend: Jinja2 + oddiy CSS (tokenlar `docs/design.md`da; Tailwind hozircha ishlatilmaydi), kichik vanilla JS, three.js (3D, 4-bosqich), mobile-first, PWA
- Bot: python-telegram-bot v21 (web bilan bir xil servis qatlamidan foydalanadi)
- Deploy: GitHub -> Render (render.yaml). Muhit o'zgaruvchilari faqat env orqali.

## Qoidalar
- Hech qachon sirlarni (API kalit, token, SECRET_KEY) repoga yozma. `.env` gitignore'da, `.env.example` faqat soxta qiymatlar.
- Foydalanuvchiga yolg'on va'da berma: haqiqatda ishlamaydigan narsani "kafolatlangan", "xavfsiz", "aniq" deb yozma.
  AI va hisob-kitob natijalariga "taxminiy" ogohlantirishi qo'sh.
- Barcha foydalanuvchi matni o'zbek tilida, oddiy so'zlar bilan, `app/translations/*.json` ichida. Kod, o'zgaruvchi nomlari va commitlar inglizcha.
- Har bir kiritilgan qiymat serverda tekshiriladi (validatsiya, `app/services/`). Xato ichki traceback emas, tushunarli xabar qaytaradi.
- Shaxsiy ma'lumot (telefon, rasm, joylashuv) faqat aniq rozilik bilan, minimal miqdorda saqlanadi.
- Katta o'zgarishdan oldin reja ko'rsat va tasdiq so'ra. Kichik, tushunarli commitlar qil.
- Har bir bosqich oxirida: testlar o'tishi, `python -m pytest`, lokal ishga tushirib tekshirish, qisqa hisobot.
- Dizayn qarorlarini `docs/design.md` da yuritib bor (ranglar, shriftlar, komponentlar).

## Buyruqlar
- Ishga tushirish: `flask --app app run --debug`
- Test: `python -m pytest`
- Migratsiya yaratish: `flask --app app db migrate -m "izoh"`
- Migratsiyani qo'llash: `flask --app app db upgrade`
- Admin yaratish: `flask --app app create-admin`
- Darslarni yuklash: `flask --app app seed-content`
- RSS: `flask --app app fetch-rss`; videolar: `flask --app app check-videos`; bot: `flask --app app telegram-set-webhook`
- Tikuv formulalari: `app/studio/formulas/` (o'zgartirsangiz, `tests/test_studio.py` ni yangilang)
