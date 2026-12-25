# MIRRA — AI go'zallik ko'zgusi

Mijoz salonga borishdan oldin yangi qiyofasini kamerada jonli ko'radi va yoqqan obrazini bir bosishda ustasiga yuboradi.

> **Arxitektura:** [ARCHITECTURE.md](ARCHITECTURE.md). **Oflayn:** birinchi ochilgandan keyin ko'zgu internetsiz ham ishlaydi.

> **Python versiyasi:** server Python (Flask) da ham bor. Node.js'siz ishga tushirish uchun [TERMINAL.md](TERMINAL.md) (qadamma-qadam) va [PYTHON.md](PYTHON.md) ga qarang: `pip install -r requirements.txt`, keyin `python run.py`.

## Imkoniyatlar

| Bo'lim | Nima qiladi |
|---|---|
| **Ko'zgu** | Real vaqtda soch rangi (67 rang, 5 texnika: to'liq, ombre, balayage, babylights, kontur), qosh (18 rang, 10 shakl, 4 texnika), lab (49 rang, mat, satin, glyanets, hajm), **shellac** (45 rang, 18 dizayn, 5 shakl), **xina** (13 naqsh, 9 rang), 15 tayyor obraz. Ranglar oilalar bo'yicha filtrlanadi |
| | Teri ohangini aniqlash va mos ranglarni belgilash, «Oldin / keyin» taqqoslash, usta uchun texnik karta |
| | **Ilhom pipetkasi**: istalgan rasmdan rang olish. **Libosga moslash**: kiyim rangiga qarab tavsiya |
| | **Qo'lsiz boshqaruv**: qosh ko'tarilsa keyingi rang, og'iz ochilsa oldin/keyin, jilmayilsa surat |
| **Parvarish** | Ilmiy asosi ko'rsatilgan kundalik rejalar (soch qalinligi, o'sishi, kiprik), uy maskalari, ketma-ket kunlar hisoblagichi, YouTube'dagi eng foydali videolar |
| **Chat** | Usta ↔ mijoz real vaqtli suhbat: matn, rasm, **obraz kartasi** (surat va aniq retsept), **band qilish taklifi** (mijoz tasdiqlaydi, ixtiyoriy oldindan to'lov), «yozmoqda…», o'qildi belgisi, onlayn holat, eski xabarlarni yuklash |
| | **Yaqin yozilishlar** paneli: usta kim qachon kelishini, mijoz qachon borishini bir qarashda ko'radi |
| | Kirish Telegram yoki SMS kod orqali, maxfiylik siyosatiga rozilik bilan. **Hisobni o'chirish** — barcha suhbatlar va rasmlar butunlay o'chadi |
| **Admin** (`/admin`) | Statistika, ustalarni qo'shish va tahrirlash, mijozlar, band qilishlar, parvarish videolarini boshqarish (YouTube sinxronlash) |

**Ikki tilli:** o'zbek va rus tillari. Tepada **UZ / RU** tugmasi bor, brauzer tili ruscha bo'lsa sayt o'zi rus tilida ochiladi. Interfeys, parvarish maslahatlari, sanalar, server xabarlari, Telegram bot, bildirishnomalar, admin panel va maxfiylik siyosati tarjima qilingan. Yangi matn qo'shganda `src/i18n.js` lug'atiga ikkala tilda yozing: `npm test` biror tarjima tushib qolsa, buni darhol ko'rsatadi.

Barcha AI hisob-kitoblari (soch segmentatsiyasi, yuzdagi 468 nuqta, qo'ldagi 21 nuqta) **brauzerning o'zida** bajariladi: kamera tasviri serverga yuborilmaydi.

## Tez boshlash (Windows, macOS, Linux)

Kerak bo'ladi: **Node.js 22.13 yoki yangiroq** — https://nodejs.org dan LTS versiyani o'rnating. Tekshirish: `node -v`.

Zip faylni oching, terminalda loyiha papkasiga kiring va ketma-ket bajaring:

```bash
npm install
```

```bash
npm run setup
```

Bu buyruq MediaPipe WASM fayllarini tayyorlaydi. AI modellar zip ichida allaqachon bor, ular bo'lmasa (~24 MB) internetdan yuklab olinadi.

```bash
npm run dev
```

So'ng brauzerda oching:

| Sahifa | Manzil |
|---|---|
| Ilova | **http://localhost:5173** |
| Admin panel | **http://localhost:5173/admin.html** — kod: `mirra-admin` |
| Maxfiylik siyosati | **http://localhost:5173/privacy.html** |

Sinab ko'rish uchun:

- **Mijoz sifatida:** «Chat» bo'limida ismingiz va istalgan raqamni kiriting, «SMS kod olish» tugmasini bosing. Demo rejimida kod ekranda ko'rinadi.
- **Usta sifatida:** «Men ustaman» → raqam `+998900000001` (demo usta Dilnoza Karimova).
- **Ikki tomonlama chat:** ikkinchi brauzer oynasini inkognito rejimida oching va boshqa rol bilan kiring.
- **Ko'zgu:** «Kamerani yoqish» yoki «Surat yuklash» tugmasini bosing.

> Kamera faqat `localhost` yoki `https://` manzilida ishlaydi (brauzer xavfsizlik talabi).

**Tekshirish:** `npm run check` buyrug'i ESLint va 41 ta testni (server API, Telegram bot, unit, tarjima to'liqligi) yurgizadi va production build'ni yig'adi.

**Sozlamalar:** `.env.example` faylini `.env` nomi bilan nusxalang va kerakli kalitlarni to'ldiring (Telegram bot, YouTube, to'lovlar). Bo'sh qoldirilsa ham loyiha ishlaydi.

### Production

```bash
npm run build
```

```bash
npm start
```

Server `http://localhost:8787` manzilida ochiladi (sayt va API bitta portda). Production uchun `.env` ichida `ADMIN_CODE`, `PUBLIC_URL` va `SEED_DEMO=0` ni albatta belgilang.

Server `dist/` papkasini va API'ni bitta portda (`PORT`, standart 8787) beradi. Uni HTTPS orqasida (Nginx yoki Caddy) ishga tushiring.

| O'zgaruvchi | Vazifasi |
|---|---|
| `ADMIN_CODE` | Admin panelga kirish kodi. **Majburiy** (aks holda dev kodi ishlaydi) |
| `SEED_DEMO=0` | 3 ta demo ustani yaratmaslik |
| `YOUTUBE_API_KEY` | Parvarish videolarini YouTube'dan avtomatik olish |
| `PORT` | Server porti |
| `TRUST_PROXY` | `1` — server Nginx/Caddy ortida bo'lsa (rate-limit har bir mijoz IP'si bo'yicha ishlashi uchun). Render'da avtomatik |
| `WORK_START`, `WORK_END`, `SLOT_STEP` | Onlayn navbat: ish vaqti (standart 09:00–20:00) va bo'sh vaqt qadami, daqiqada (standart 30) |

## YouTube videolari

Videolar **rasmiy YouTube Data API v3** orqali olinadi. Ko'rishlar va layklar soni to'g'ridan-to'g'ri YouTube'dan keladi, hech narsa o'ylab topilmaydi.

1. [Google Cloud Console](https://console.cloud.google.com/) da loyiha oching va **YouTube Data API v3** ni yoqing.
2. *Credentials → API key* bo'limida kalit yarating.
3. Kalitni `YOUTUBE_API_KEY` sifatida bering va admin panelda **«YouTube bilan sinxronlash»** tugmasini bosing.

Saralash: `layk / ko'rish × log10(ko'rish)`. Shunchaki mashhur emas, tomoshabinlar haqiqatan foydali deb baholagan videolar yuqoriga chiqadi. Kalit bo'lmasa, admin videolarni havola orqali qo'lda qo'sha oladi.

## Haqiqiy fotosuratlar

Kirish ekranidagi kollaj uchun `public/images/` papkasiga shu nomlar bilan surat qo'ying:

- `hair.jpg` — soch (balayage), vertikal 3:4
- `nails.jpg` — manikyur, kvadratga yaqin
- `makeup.jpg` — makiyaj yoki lab, kvadratga yaqin

Surat bo'lmasa, kartochkalar loyihaning o'z render dvigateli bilan chiziladi.

## Arxitektura

```
src/
  vision.js      MediaPipe: soch segmentatsiyasi, yuz va qo'l nuqtalari, mimika
  renderer.js    WebGL shader: yorug'likni saqlagan holda rang almashtirish, xina, tirnoq kompozitsiyasi
  masks.js       Lab va qosh niqoblari (yuz nuqtalaridan)
  handart.js     Shellac dizaynlari va xina naqshlari
  handsfree.js   Mimika bilan boshqarish
  palette.js     Ranglar, k-means, teri ohangi, libos garmoniyasi
  chat.js        WebSocket chat mijozi
  care.js        Parvarish moduli
  admin.js       Admin panel
server/
  index.js       HTTP API + WebSocket (ws)
  db.js          SQLite (node:sqlite), parametrli so'rovlar
  youtube.js     YouTube Data API integratsiyasi
```

> ⚖️ **Huquqiy eslatma.** O'zbekistonning «Shaxsga doir ma'lumotlar to'g'risida»gi qonuniga ko'ra, O'zbekiston fuqarolarining shaxsiy ma'lumotlari (telefon raqami, yozishmalar) O'zbekiston hududidagi serverlarda saqlanishi talab etiladi. Haqiqiy mijozlar bilan ishlashdan oldin ma'lumotlar bazasini mahalliy hostingga joylashtiring (masalan, Docker orqali mahalliy VPS'da) va yurist bilan maslahatlashing. Render (Frankfurt) faqat taqdimot va sinov uchun mos.

## Kirish, bildirishnomalar va to'lovlar

| Imkoniyat | Xizmat | Narxi | Sozlash |
|---|---|---|---|
| Telefonni tasdiqlash | **Telegram bot** | bepul | @BotFather → `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` |
| SMS kod (ixtiyoriy) | Eskiz.uz | pullik | `ESKIZ_EMAIL`, `ESKIZ_PASSWORD`, `ESKIZ_FROM` |
| Bildirishnomalar | Web Push + Telegram | bepul | avtomatik (VAPID kalitlari o'zi yaratiladi yoki `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`) |
| Oldindan to'lov | Payme, Click | faqat komissiya | `PAYME_MERCHANT_ID`, `PAYME_KEY` / `CLICK_SERVICE_ID`, `CLICK_MERCHANT_ID`, `CLICK_SECRET_KEY`, `DEPOSIT_PERCENT` |
| Parvarish videolari | YouTube Data API | bepul (10 000 birlik/kun) | `YOUTUBE_API_KEY` |

- `DEMO_MODE=1` — SMS va Telegram ulanmagan bo'lsa ham, kirish kodi ekranda ko'rsatiladi. **Faqat taqdimot uchun**: haqiqiy foydalanuvchilarga ochishdan oldin o'chiring.
- `PUBLIC_URL` — saytning to'liq manzili (to'lovdan keyin qaytish havolasi va Telegram xabarlari uchun).
- Payme kabinetida endpoint: `https://DOMEN/api/payments/payme`. Click kabinetida: `https://DOMEN/api/payments/click/prepare` va `/complete`.

## Testlar

```bash
npm test
```

41 ta test:

- **Tarjima (6 ta):** har bir kalit ikkala tilda bor; HTML va JS'dagi barcha kalitlar lug'atda mavjud; ranglar nomlari, ruscha sanalar va server xatolari tarjima qilingan.
- **Server (22 ta):** ruscha xato xabarlari, o'tgan sana va vaqt to'qnashuvi, buzilgan WebSocket xabarlari serverni yiqitmasligi, sessiya tokenlarining xeshlanishi, rozilik, OTP kirish, ruxsatlar, WebSocket chat, begona suhbatdan himoya, band qilish, yaqin yozilishlar, Payme (to'liq oqim va xatolar), Click (imzo, prepare va complete), yuklash xavfsizligi, push, xavfsizlik sarlavhalari, hisobni o'chirish (rasmlar bilan), admin.
- **Telegram bot (4 ta):** soxta Telegram serveri bilan to'liq oqim: `/start`, raqam ulashish, begona kontaktni rad etish, ro'yxatda yo'q ustani to'xtatish va oflayn foydalanuvchiga bildirishnoma yuborish. Haqiqiy token kerak emas.
- **Unit (9 ta):** real qo'l suratlaridan olingan nuqtalar (`tests/fixtures/hands.json`) bo'yicha tirnoq chizish mantig'i, o'zbekcha formatlash, rang konversiyalari, k-means, teri ohangi, libos garmoniyasi, YouTube havolalari va foydalilik ko'rsatkichi, zaklad summasi va Payme havolasi.

```bash
npm run lint
```

GitHub'ga har yuklashda `.github/workflows/ci.yml` lint, testlar va build'ni avtomatik yurgizadi.

## Qulaylik (accessibility)

Barcha sahifalar **axe-core** auditidan o'tkazilgan va WCAG 2 A/AA hamda best practice mezonlari bo'yicha **0 ta muammo** qayd etilgan. Matn kontrasti ≥ 4.5:1, sarlavhalar tuzilishi to'g'ri, sahifa hududlari belgilangan, barcha tugmalarda yorliq bor. Animatsiyalar «kamroq harakat» sozlamasini hurmat qiladi.

## Xavfsizlik

- Qat'iy **Content-Security-Policy**, `X-Frame-Options: DENY`, `nosniff`, `Permissions-Policy` (kamera faqat shu saytda), production'da HSTS.
- Tasdiqlash kodlari xeshlangan holda saqlanadi, 5 daqiqa amal qiladi, 5 marta xato kiritilsa bloklanadi. Kodni so'rash, admin kirishi va yuklashlarda rate-limit bor.
- Barcha SQL so'rovlar parametrli. Foydalanuvchi matni ekranga faqat `textContent` orqali chiqadi (XSS'dan himoya). Rasm turi fayl kengaytmasiga qarab emas, ichidagi baytlar bo'yicha tekshiriladi.
- Payme va Click callback'larida imzo hamda kalit doimiy vaqtda (timing-safe) solishtiriladi.
- Sessiya tokenlari bazada SHA-256 xesh ko'rinishida saqlanadi. WebSocket xabarlaridagi kutilmagan xato faqat o'sha xabarni rad etadi, server ishlashda davom etadi.
- Band qilishda: o'tgan sana rad etiladi, ustaning tasdiqlangan yozilishlari bilan vaqt to'qnashuvi taklif va tasdiqlash paytida tekshiriladi.

## O'zbekistondagi serverga joylash (tavsiya etiladi)

`deploy/` papkasida tayyor to'plam bor: Docker Compose, Caddy (avtomatik bepul HTTPS) va har kungi zaxira nusxa. Batafsil yo'riqnoma: [deploy/README.md](deploy/README.md).

```bash
cd deploy && cp ../.env.example .env
```

```bash
DOMAIN=mirra.uz docker compose up -d --build
```

## Bepul hostingga joylash (Render)

1. Render → *New Web Service* → shu repozitoriy, `mirra` tarmog'i.
2. **Build:** `npm ci && npm run setup && npm run build`. **Start:** `npm start`.
3. Muhit o'zgaruvchilari: `ADMIN_CODE`, `PUBLIC_URL`, `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` (qolganlari yuqoridagi jadvalda).

Bepul tarifning cheklovlari: 15 daqiqa harakatsizlikdan keyin server "uxlaydi" (birinchi ochilish ~30–60 soniya oladi) va diskda saqlangan narsa qayta ishga tushganda o'chadi. Shuning uchun bepul tarifda SQLite bazasi va yuklangan rasmlar vaqti-vaqti bilan tozalanadi. Doimiy saqlash uchun diskli tarif kerak, yoki `Dockerfile` bilan istalgan VPS'da `/data` hajmini ulang.

```bash
docker build -t mirra . && docker run -p 8787:8787 -v mirra-data:/data -e ADMIN_CODE=... mirra
```
