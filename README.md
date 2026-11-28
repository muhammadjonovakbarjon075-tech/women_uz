# MIRRA — AI go'zallik ko'zgusi

Mijoz salonga borishdan oldin yangi qiyofasini kamerada jonli ko'radi va yoqqan obrazini bir bosishda ustasiga yuboradi.

## Imkoniyatlar

| Bo'lim | Nima qiladi |
|---|---|
| **Ko'zgu** | Real vaqtda soch rangi (to'liq, ombre, balayage), qosh (4 shakl, pudra yoki mikroblading), lab (mat, satin, glyanets), **shellac** (12 rang, 9 dizayn, 5 shakl), **xina** (3 naqsh, 4 rang) |
| | Teri ohangini aniqlash va mos ranglarni belgilash, «Oldin / keyin» taqqoslash, usta uchun texnik karta |
| | **Ilhom pipetkasi**: istalgan rasmdan rang olish. **Libosga moslash**: kiyim rangiga qarab tavsiya |
| | **Qo'lsiz boshqaruv**: qosh ko'tarilsa keyingi rang, og'iz ochilsa oldin/keyin, jilmayilsa surat |
| **Parvarish** | Ilmiy asosi ko'rsatilgan kundalik rejalar (soch qalinligi, o'sishi, kiprik), uy maskalari, ketma-ket kunlar hisoblagichi, YouTube'dagi eng foydali videolar |
| **Chat** | Usta ↔ mijoz real vaqtli suhbat: matn, rasm, **obraz kartasi** (surat va aniq retsept), **band qilish taklifi** (mijoz tasdiqlaydi), «yozmoqda…», o'qildi belgisi, onlayn holat |
| **Admin** (`/admin`) | Statistika, ustalarni qo'shish va tahrirlash, mijozlar, band qilishlar, parvarish videolarini boshqarish (YouTube sinxronlash) |

Barcha AI hisob-kitoblari (soch segmentatsiyasi, yuzdagi 468 nuqta, qo'ldagi 21 nuqta) **brauzerning o'zida** bajariladi: kamera tasviri serverga yuborilmaydi.

## Ishga tushirish

Node.js **22.13** yoki undan yangi versiya kerak (`node:sqlite` uchun).

```bash
npm install
```

```bash
npm run setup
```

Bu buyruq MediaPipe WASM fayllari va AI modellarni (~24 MB) yuklab oladi.

```bash
npm run dev
```

So'ng **http://localhost:5173** manzilini oching. Admin panel: **http://localhost:5173/admin.html** (dev uchun kod: `mirra-admin`).

> Kamera faqat `localhost` yoki `https://` manzilida ishlaydi (brauzer xavfsizlik talabi).

### Production

```bash
npm run build
```

```bash
ADMIN_CODE='kuchli-maxfiy-kod' SEED_DEMO=0 YOUTUBE_API_KEY='...' npm start
```

Server `dist/` papkasini va API'ni bitta portda (`PORT`, standart 8787) beradi. Uni HTTPS orqasida (Nginx yoki Caddy) ishga tushiring.

| O'zgaruvchi | Vazifasi |
|---|---|
| `ADMIN_CODE` | Admin panelga kirish kodi. **Majburiy** (aks holda dev kodi ishlaydi) |
| `SEED_DEMO=0` | 3 ta demo ustani yaratmaslik |
| `YOUTUBE_API_KEY` | Parvarish videolarini YouTube'dan avtomatik olish |
| `PORT` | Server porti |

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

14 ta test: OTP kirish, ruxsatlar, WebSocket chat, band qilish, Payme (to'liq oqim va xatolar), Click (imzo, prepare va complete), yuklash xavfsizligi, push, admin.

## Bepul hostingga joylash (Render)

1. Render → *New Web Service* → shu repozitoriy, `mirra` tarmog'i.
2. **Build:** `npm ci && npm run setup && npm run build`. **Start:** `npm start`.
3. Muhit o'zgaruvchilari: `ADMIN_CODE`, `PUBLIC_URL`, `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` (qolganlari yuqoridagi jadvalda).

Bepul tarifning cheklovlari: 15 daqiqa harakatsizlikdan keyin server "uxlaydi" (birinchi ochilish ~30–60 soniya oladi) va diskda saqlangan narsa qayta ishga tushganda o'chadi. Shuning uchun bepul tarifda SQLite bazasi va yuklangan rasmlar vaqti-vaqti bilan tozalanadi. Doimiy saqlash uchun diskli tarif kerak, yoki `Dockerfile` bilan istalgan VPS'da `/data` hajmini ulang.

```bash
docker build -t mirra . && docker run -p 8787:8787 -v mirra-data:/data -e ADMIN_CODE=... mirra
```
