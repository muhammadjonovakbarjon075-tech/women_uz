# Women UZ

O'zbekiston xotin-qizlari uchun platforma: Akademiya (ayol mentorlar qo'llanmasi + 11 kasb, 138 dars), Tikuv studiyasi (mato hisobi,
andoza, joylashtirish, 3D), AI maslahatchi, Imkoniyatlar (grantlar, kurslar), Mahalla (MFY faoli bilan aloqa),
Buyurtmalar doskasi, Moliyaviy kalkulyator va Telegram bot.

**Holat:** barcha 4 bosqich tayyor. Qilinmaganlar pastda «Hali qilinmagan» bo'limida.

## Lokal ishga tushirish

Python 3.12 kerak.

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate        # Windows: .venv\Scripts\activate
```

```bash
pip install -r requirements-dev.txt
```

```bash
cp .env.example .env             # Windows: copy .env.example .env
```

```bash
flask --app app db upgrade
```

```bash
flask --app app seed-content
```

```bash
flask --app app create-admin
```

```bash
flask --app app run --debug
```

Brauzerda: http://127.0.0.1:5000

Testlar:

```bash
python -m pytest
```

## Muhit o'zgaruvchilari

| Nomi | Majburiy | Tavsif |
|---|---|---|
| `APP_ENV` | prodda ha | `development` / `production` |
| `SECRET_KEY` | prodda ha | Uzun tasodifiy satr. Prodda bo'lmasa ilova ishga tushmaydi. |
| `DATABASE_URL` | prodda ha | PostgreSQL manzili. Bo'sh bo'lsa — lokal SQLite (`instance/`). |
| `RATELIMIT_STORAGE_URI` | yo'q | Default `memory://`. Prodda Redis/Key Value tavsiya etiladi. |
| `GEMINI_API_KEY` | AI uchun | Google AI Studio'dan olinadi. Bo'lmasa, Gemini o'tkazib yuboriladi. |
| `GROQ_API_KEY` | AI uchun | console.groq.com'dan olinadi. Zaxira provayder. |
| `AI_PROVIDERS` | yo'q | Tartib: `gemini,groq` (default). Kalitsiz sinash uchun: `fake`. |
| `GEMINI_MODEL` / `GROQ_MODEL` | yo'q | Default `gemini-flash-lite-latest` (band bo'lsa `GEMINI_FALLBACK_MODELS`) / `openai/gpt-oss-120b` — ishga tushirishdan oldin tekshiring. |
| `AI_DAILY_LIMIT` | yo'q | Bir foydalanuvchiga kunlik savollar soni (default 30). |
| `TELEGRAM_BOT_TOKEN` | bot uchun | @BotFather'dan olinadi |
| `SITE_URL` | bot uchun | Bot havolalarida ishlatiladigan sayt manzili |

`.env` fayli hech qachon GitHub'ga yuklanmaydi (`.gitignore`da).

## Render'ga deploy (GitHub'dan boshlab)

1. https://github.com da repo oching (masalan `women_uz`).
2. Shu papkani repoga yuklang (GitHub Desktop yoki `git push`). `.env` yuklanmasligiga ishonch hosil qiling.
3. https://render.com ga GitHub orqali kiring.
4. **New → Blueprint** → repongizni tanlang. Render `render.yaml`ni o'qib, veb-servis va PostgreSQL bazani o'zi yaratadi.
   `SECRET_KEY` avtomatik yaratiladi, `DATABASE_URL` bazaga avtomatik ulanadi.
5. Blueprint so'raganda **`ADMIN_PHONE`** (masalan `901234567`) va **`ADMIN_PASSWORD`** (kamida 8 belgi) ni kiriting —
   birinchi ishga tushishda admin hisobi avtomatik yaratiladi (`flask --app app ensure-admin`; Shell kerak emas).
   Parol keyingi qayta ishga tushishlarda qayta yozilmaydi. Kirgandan keyin bu ikki qiymatni o'chirib qo'yishingiz mumkin.
6. `https://<servis-nomi>.onrender.com/healthz` → `{"status": "ok"}` chiqsa, hammasi ishlayapti.

Migratsiyalar har ishga tushishda avtomatik bajariladi (`startCommand` ichida `flask db upgrade`).

### Render bepul rejasi — deploy oldidan tekshiring

Quyidagilarni men hozirgi holat bo'yicha tekshira olmadim, Render narxlar sahifasidan
(https://render.com/pricing) va hujjatlaridan aniqlang:

- Bepul veb-servis bir muddat foydalanilmasa **uyqu rejimiga** o'tadi; birinchi ochilish sekin bo'ladi.
- Bepul PostgreSQL bazaning **amal qilish muddati cheklangan** (ma'lum kundan keyin o'chiriladi) —
  haqiqiy foydalanuvchilar uchun pullik bazaga o'ting yoki muntazam zaxira oling.
- Bepul rejada **Shell** va `preDeployCommand` mavjud bo'lmasligi mumkin — shuning uchun admin `ADMIN_PHONE`/`ADMIN_PASSWORD`
  orqali yaratiladi (yuqorida 5-qadam).
- Fayl tizimi doimiy emas — shuning uchun prodda SQLite ishlatilmaydi.

### Rate limit eslatmasi

`memory://` bilan har bir gunicorn worker o'z hisobini yuritadi (2 worker = limit amalda 2 baravar).
Aniq limit uchun Render Key Value (Redis) yarating va `RATELIMIT_STORAGE_URI`ga uning URL'ini yozing.

## Akademiya: videolarni tekshirish

**Holat:** 11 kasb, 118 dars. Platforma egasi 2026-11-26 da barcha darslarni tasdiqlagan, shuning uchun
`flask --app app seed-content` ularni darhol «Tasdiqlangan» holatda qo'shadi va sayt ochilishi bilan foydalanuvchilarga ko'rinadi.
Quyidagi tekshiruv jarayoni yangi darslar (masalan, ustalar qo'shganlari) va o'chib qolgan videolar uchun.

1. Admin bo'lib kiring → **Admin → Kontent tekshiruvi** (`/admin/kontent`).
2. Har bir darsda videoni o'sha sahifaning o'zida ko'ring. Uning yonida dars nomi, nega tanlangani, kanal nomi va tili ko'rsatiladi.
3. Davomiylikni (daqiqa) kiriting va **Tasdiqlash**, **Rad etish** (sababi bilan) yoki **Boshqa video bilan almashtirish** tugmasini bosing.
4. Foydalanuvchilarga faqat tasdiqlangan darslar ko'rinadi. **CSV yuklab olish** tugmasi butun ro'yxatni Excel uchun beradi.
5. **Admin → Kasblar** (`/admin/kasblar`) → kasbni tanlang: u yerda **kasb rasmi** va **«Kerakli narsalar» havolalari**
   (Telegram, Instagram, do'kon; bir nechta, tartibini ↑/↓ bilan o'zgartirish mumkin) boshqariladi.

O'chib qolgan videolarni topish: `flask --app app check-videos`. Bu buyruq har bir videoni YouTube orqali tekshiradi,
o'chgan bo'lsa darsni yana «Tekshirilmagan» holatiga qaytaradi va izohga sababini yozadi.
Uni haftada bir marta ishga tushiring (qo'lda yoki Render Cron Job orqali; Cron Job bepul bo'lmasligi mumkin).

Usta qo'shish: foydalanuvchi ro'yxatdan o'tadi → admin **Admin** sahifasida uning rolini «Usta» qiladi →
usta **Usta paneli**dan o'z darsini yuboradi → dars siz tasdiqlaguningizcha yashirin turadi.

## AI maslahatchi

- Kalitlar: Gemini — https://aistudio.google.com, Groq — https://console.groq.com. Ikkalasida ham bepul reja bor,
  lekin limitlar o'zgarib turadi; aniq raqamlarni o'z hisobingizdagi limitlar sahifasidan ko'ring.
- **Maxfiylik:** Google'ning bepul rejasida yuborilgan matnlar mahsulotni yaxshilash uchun ishlatilishi mumkin.
  Shuning uchun chatda shaxsiy ma'lumot yozmaslik haqida ogohlantirish bor. Haqiqiy foydalanuvchilar ko'paysa, pullik rejaga o'ting.
- Bitta provayder ishlamasa, avtomatik ravishda keyingisiga o'tiladi. Hech biri ishlamasa, foydalanuvchiga tushunarli xabar chiqadi.
- Ovozli kiritish brauzerning o'zida ishlaydi (Chrome, Android). O'zbek tilini tanish sifati brauzerga bog'liq;
  ishlamasa, mikrofon tugmasi yashiriladi yoki xabar chiqadi.
- Javoblar oqim (streaming) bilan keladi, shuning uchun gunicorn `gthread` rejimida ishga tushiriladi (`render.yaml`da sozlangan).

## Telegram bot (webhook)

Bot veb-sayt ichida ishlaydi (`/telegram/webhook`), alohida servis kerak emas. Buyruqlar: `/start`,
`/akademiya`, `/buyurtmalar`, `/imkoniyatlar`. Har bir so'rov maxfiy sarlavha bilan tekshiriladi
(`TELEGRAM_WEBHOOK_SECRET`), aks holda 404 qaytadi.

1. Telegram'da @BotFather → `/newbot` → tokenni oling.
2. Render → servis → Environment: `TELEGRAM_BOT_TOKEN` va `SITE_URL` (masalan `https://women-uz.onrender.com`).
   `TELEGRAM_WEBHOOK_SECRET` render.yaml orqali avtomatik yaratiladi.
3. Servis → Shell: `flask --app app telegram-set-webhook`.
   Shell bepul rejada bo'lmasa — shu buyruqni lokal kompyuterdan o'sha uchta qiymat bilan ishga tushiring.

Eslatma: bepul Render servisi «uxlab» qolsa, botning birinchi javobi bir necha soniya kechikishi mumkin.

## Tikuv studiyasi

- Formulalar: `app/studio/formulas/` (`dress.py`, `skirt.py`, `pants.py`, `layout.py`). Har bir faylning boshida
  o'zbekcha izoh bilan formulalar yozilgan; saytda ham `/studiya/formulalar` sahifasida ko'rinadi — usta shu yerdan tekshiradi.
- Testlar: `tests/test_studio.py` (formulalar va joylashtirish hujjatdagi qiymatlarga mos kelishini tekshiradi).
- Joylashtirish to'g'ri to'rtburchak qutilar bo'yicha (haqiqiy nesting emas) — sarf biroz ko'proq chiqishi mumkin.
- Andozani A4 varaqlarda 1:1 masshtabda PDF qilib yuklab olish mumkin (10 sm sinov kvadrati bilan).
- 3D ko'rinish (three.js, o'z serverimizdan) faqat tugma bosilganda yuklanadi.

## Imkoniyatlar va Mahalla

- **Imkoniyatlar:** admin `/imkoniyatlar/admin` da qo'lda qo'shadi yoki ishonchli RSS manbalarni ulaydi.
  RSS'dan kelganlar **qoralama** bo'lib tushadi va admin e'lon qilmaguncha ko'rinmaydi. Muddati o'tganlar avtomatik arxivga o'tadi.
  RSS'ni muntazam tekshirish: `flask --app app fetch-rss` (kuniga bir marta, qo'lda yoki Cron Job bilan).
- **Mahalla:** MFYlar oldindan kiritilmagan (o'ylab topilgan ma'lumot yo'q). Admin `/mahalla/admin` da bittalab yoki
  CSV fayldan (`name,region,district`) qo'shadi va faolni telefon raqami orqali biriktiradi (faol avval ro'yxatdan o'tgan bo'lishi kerak).
  Faolning ismi va Telegram havolasi faqat uning roziligi bilan ko'rsatiladi; telefoni hech qachon ko'rsatilmaydi.
  Xabarlarni faqat o'sha MFY faoli o'qiydi.

- **Imkoniyatlar sahifasi** «O'zbekiston» va «Jahon» bo'limlariga ajratilgan. `seed-content` 5 ta imkoniyatni
  **e'lon qilingan** holda qo'shadi (platforma egasi 2026-11-27 da tasdiqlagan). Muddati o'tganlari o'zi arxivga tushadi.
- **Yo'riqnomalar** (`/mahalla/huquq`): foydali raqamlar va tadbirkorlik (kredit, subsidiya, soliq, onlayn sotish) hamda bepul ta'lim bo'yicha 9 ta yo'riqnoma, har birida rasmiy manba va tekshirilgan sana.
  Admin `/mahalla/admin/huquq` da tahrirlaydi. Qonunlar o'zgaradi — maqolalarni vaqti-vaqti bilan rasmiy manbaga solishtiring.

## Kasb rasmlari

- 9 ta kasbda haqiqiy surat bor (Wikimedia Commons, erkin litsenziya; mualliflari `/rasmlar` sahifasida).
  Xattotlik va SMM'da chizilgan rasm. Ro'yxat: `app/content/craft_photos.py`, fayllar: `app/static/img/crafts/`.
- **Admin almashtiradi:** `/admin/kasblar/<kasb>` → «Kasb rasmi» (JPG/PNG/WebP, 8 MB gacha). Rasm 720×480 WebP qilib
  qayta saqlanadi, joylashuv (EXIF) o'chadi va bazada turadi (Render diski deploy'da tozalanadi). «O'chirish» asl rasmga qaytaradi.

## Parolni tiklash

Foydalanuvchi parolini unutsa: **Admin** sahifasida uni ism yoki telefon bo'yicha toping → «Parolni tiklash».
Sayt bir martalik vaqtinchalik parolni **faqat bir marta** ko'rsatadi — uni egasiga shaxsan yoki telefonda ayting.
Foydalanuvchi kirishi bilan o'z yangi parolini qo'yishga majbur bo'ladi; boshqa qurilmalardagi eski kirishlar bekor qilinadi.
Har kim o'z parolini «Yana → Parolni o'zgartirish» orqali o'zgartira oladi.

## Dizayn

«Lavanda va tilla»: och binafsha, tilla va oq; milliy naqshlar (suzani, girih, bodom, abr). Tafsilotlar va
kontrast tekshiruvi: `docs/design.md`. Animatsiyalar «kamroq harakat» sozlamasida o'chadi.

## Maxfiylik

Shaxsiy sahifalar (`/ai`, `/admin`, `/kirish`, `/mahalla/panel` va boshqalar) `Cache-Control: no-store` bilan qaytadi;
oflayn rejim ularni saqlamaydi, chiqishda saqlangan sahifalar o'chiriladi (bitta telefonni bir necha kishi ishlatsa ham).

## Muntazam buyruqlar (haftada/kunida)

| Buyruq | Nima qiladi | Qachon |
|---|---|---|
| `flask --app app fetch-rss` | RSS'dan yangi qoralamalar + muddati o'tganlarni arxivlash | kuniga 1 marta |
| `flask --app app check-videos` | O'chgan YouTube videolarni topish | haftasiga 1 marta |

## Hali qilinmagan

- **AI «fason ko'rinishi»** (rasm yaratish): pullik rasm API va kalit kerak; narx va limitlar tekshirilgach qo'shiladi.
- **SMS orqali «Parolni unutdim»**: SMS xizmati kerak (pullik). Hozircha parolni admin tiklaydi (yuqorida).
- **Rus tili**: butun interfeys tarjima qilingan; darslar, maqolalar va imkoniyatlar matni o'zbekcha qoladi.
- **SMM** kasbi uchun mos erkin litsenziyali surat topilmadi — admin o'zi yuklashi mumkin.
- **To'lov kafolati** buyurtmalarda yo'q (to'lov tizimi va huquqiy asos kerak).
- Avtomatik testlar SQLite'da ishlaydi. Migratsiyalar va `seed-content` PostgreSQL 16 da qo'lda tekshirilgan
  (oldinga, to'liq orqaga, yana oldinga) va sayt PostgreSQL bilan to'liq aylanib chiqilgan.

## Tuzilma

```
app/
  __init__.py        create_app(), xato sahifalari, CLI (create-admin)
  config.py          sozlamalar (faqat env'dan)
  models.py          barcha jadvallar (foydalanuvchi, dars, imkoniyat, MFY, huquq, ...)
  security.py        xavfsizlik sarlavhalari, role_required
  i18n.py            tarjima (translations/uz.json, ru.json)
  content/           kurslar, huquq yo'riqnomalari, kasb rasmlari ro'yxati
  services/          biznes mantiq (sayt va Telegram bot uchun umumiy)
  studio/formulas/   tikuv formulalari
  blueprints/        main, auth, orders, calculator, admin, academy, ai, opportunities, mahalla, studio, telegram
  templates/  static/
migrations/          Alembic
tests/               pytest
docs/design.md       dizayn tizimi
```

## Ovozli boshqaruv va "Videoni o'qing" (ixtiyoriy kalitlar)

- **Ovozni tanish** (mikrofon tugmasi) va **"Videoni o'qing"** matnlari mavjud `GEMINI_API_KEY` bilan ishlaydi.
  Kalit bo'lmasa: mikrofon faqat brauzerning o'z ovoz xizmati bor joyda (asosan Chrome/Android) ko'rinadi,
  darslarda esa "subtitrni yoqing" eslatmasi chiqadi.
- Mavjud darslar uchun matnlarni sekin navbat bilan yozish: `flask --app app video-texts --limit 20 --pause 6`
  (Render → Shell; bepul limitga moslab bir necha marta ishga tushiring).
- **Ovoz chiqarib o'qish (o'zbekcha neyron ovoz)** — Microsoft Azure Speech, ixtiyoriy:
  1. https://portal.azure.com → "Create a resource" → "Speech" (Azure AI Speech) yarating; bepul F0 tarifini tanlash mumkin.
  2. Resurs ichida "Keys and Endpoint" bo'limidan **KEY 1** va **Location/Region** (masalan `westeurope`) ni oling.
  3. Render → women-uz → Environment: `AZURE_SPEECH_KEY` va `AZURE_SPEECH_REGION` qo'shing (ixtiyoriy:
     `AZURE_SPEECH_VOICE_UZ`, standart `uz-UZ-MadinaNeural`).
  Kalit bo'lmasa telefonning o'z ovozi ishlatiladi; telefonda o'zbekcha ovoz bo'lmasa, "o'qib berish" bo'lmasligi aytiladi.
