# MIRRA arxitekturasi

MIRRA — salon mijozlari uchun AI go'zallik ko'zgusi: mijoz yangi soch rangi, qosh, lab bo'yog'i, shellac va xinani
kamerada jonli ko'radi, yoqqan obrazni ustasiga yuboradi va onlayn navbatga yoziladi.

## 1. Umumiy sxema

```mermaid
flowchart LR
  subgraph Q["Foydalanuvchi qurilmasi (brauzer / PWA)"]
    CAM["Kamera yoki surat"] --> AI["MediaPipe AI<br/>soch/teri segmentatsiyasi<br/>yuz 478 nuqta · qo'l 21 nuqta"]
    AI --> MASK["Niqoblar<br/>lab · qosh · xina · tirnoq"]
    MASK --> GL["WebGL shader<br/>yorug'lik saqlanadigan bo'yash"]
    GL --> UI["Interfeys: Ko'zgu · Navbat · Parvarish · Chat"]
    SW["Service worker<br/>oflayn kesh"] -.-> UI
  end
  UI -- "HTTPS JSON API" --> S["Server<br/>Node.js yoki Python/Flask"]
  UI -- "WebSocket (chat)" --> S
  S --> DB[("SQLite")]
  S --> UP["uploads/ (rasmlar)"]
  S --> TG["Telegram bot"]
  S --> SMS["SMS shlyuz"]
  S --> PAY["Payme / Click"]
  S --> YT["YouTube API"]
  S --> PUSH["Web Push"]
```

**Asosiy tamoyil:** kamera tasviri serverga yuborilmaydi. Barcha AI hisob-kitoblari foydalanuvchi qurilmasida bajariladi.
Serverga faqat mijoz o'zi yuborgan narsa boradi: obraz surati (ustaga), chat xabari, yozilish.

## 2. Qatlamlar

| Qatlam | Texnologiya | Fayllar |
|---|---|---|
| Interfeys | Vanilla JS (ES modullar), Vite, CSS tokenlar | `index.html`, `src/main.js`, `src/styles.css` |
| AI (qurilmada) | MediaPipe Tasks Vision 0.10 (WASM + GPU) | `src/vision.js`, `public/models/*` |
| Render | WebGL 1 fragment shader, chiziqli rang fazosi | `src/renderer.js` |
| Niqoblar | Canvas 2D: lab/qosh (yuz nuqtalari), xina/tirnoq (qo'l nuqtalari) | `src/masks.js`, `src/handart.js` |
| Katalog | Ranglar, oilalar, dizaynlar, tayyor obrazlar | `src/palette.js`, `src/handart.js`, `src/masks.js` |
| Navbat | Bo'sh/band soatlar, haftalik jadval, portfolio | `src/booking.js` |
| Chat | WebSocket, obraz kartasi, band qilish taklifi | `src/chat.js` |
| Parvarish | Rejalar, maskalar, videolar | `src/care.js`, `src/care-data*.js` |
| Ikki til | o'zbek / rus lug'ati, nomlar lug'ati | `src/i18n.js`, `server/i18n.js`, `pyserver/i18n.py` |
| Oflayn | Service worker: qobiq, AI modellar, ochiq ma'lumotlar keshi | `public/sw.js`, `scripts/sw-build-id.mjs` |
| Server (Node) | `node:http`, `node:sqlite`, `ws` | `server/*.js` |
| Server (Python) | Flask + simple-websocket, bir xil API | `pyserver/*.py`, `run.py` |
| Admin | Statistika, ustalar, mijozlar, videolar | `admin.html`, `src/admin.js` |

Ikkala server **bir xil API va bir xil ma'lumotlar bazasi sxemasiga** ega: testlar (`tests/api.test.mjs` va
`tests_py/test_api.py`) ikkalasini bir xil holatlar bo'yicha tekshiradi.

## 3. Ko'zgu: kadrdan natijagacha

1. **Kadr olish.** Kamera kadri "muzlatiladi", AI va render aynan shu kadr ustida ishlaydi: effekt yuzdan siljimaydi.
2. **AI tahlil.** `selfie_multiclass` modeli soch, teri va kiyim ehtimollik niqoblarini beradi. `face_landmarker` 478 nuqta
   va mimikani, `hand_landmarker` esa ikki qo'l uchun 21 tadan nuqtani beradi (faqat tirnoq yoki xina yoqilganda).
3. **Silliqlash.** Soch niqobi vaqt bo'yicha silliqlanadi (miltillamaydi), qirradagi fon piksellari rang masofasi bo'yicha ajratiladi.
4. **Niqoblar.** Lab va qosh yuz nuqtalaridan chiziladi (qosh PMU qoidalari bo'yicha: bosh, egilish, dum).
   Xina va tirnoq qo'l nuqtalaridan chiziladi: har bir tirnoqning joyi, yo'nalishi va o'lchami hisoblanadi.
5. **Shader.** Rang "ustiga surtilmaydi". Har bir pikselning nisbiy yorug'ligi (tola, soya, blik) saqlanadi, faqat ton va
   to'yinganlik almashadi. Hisob chiziqli (linear) rang fazosida bajariladi. Lab uchun tishlar himoyalanadi.
   Mat, satin va glyanets yuzalar alohida modellanadi. Qosh va xina "multiply" usulida teriga singadi.
6. **Tezlik.** Kuchsiz qurilmada AI tahlili orasida interfeys uchun vaqt qoldiriladi (moslashuvchan qadam).
   Katta suratlar 2048 px gacha kichraytiriladi. Boshqa bo'limda turganda AI ishlamaydi.

## 4. Katalog

| Bo'lim | Soni |
|---|---|
| Soch ranglari | 67 (5 oila: qora va jigarrang, blond, qizil va mis, kul, fashion) |
| Soch texnikalari | 5 (to'liq, ombre, balayage, babylights, kontur) |
| Lab ranglari | 49 (5 oila) · 3 tekstura · 4 hajm darajasi |
| Qosh | 18 rang · 10 shakl · 4 texnika |
| Shellac | 45 rang (6 oila) · 18 dizayn · 5 shakl · 2 qoplama |
| Xina | 13 naqsh · 9 rang (oq xina va jaguani ham qo'shib) |
| Tayyor obrazlar | 15 |

Ranglar teri ohangiga (iliq, sovuq, neytral) qarab belgilanadi. Ruscha nomlar ma'lumot fayllarining o'zida saqlanadi.

## 5. Ma'lumotlar bazasi (SQLite)

`users`, `sessions`, `otp_codes`, `login_nonces`: kirish (Telegram yoki SMS kod).
`conversations`, `messages`: chat (yozilishlar ham xabar sifatida saqlanadi, `meta` ichida).
`portfolio`: ustalar ishlarining rasmlari, fason bo'yicha.
`orders`, `payme_txns`, `click_txns`: oldindan to'lov.
`push_subs`: bildirishnomalar. `care_videos`: parvarish videolari.

## 6. Xavfsizlik va maxfiylik

- Qat'iy CSP: faqat o'z saytimizdan skript, shrift va ulanish. Clickjacking va MIME sniffing yopilgan.
- OTP va kirish urinishlari IP bo'yicha cheklanadi (proksi orqasida haqiqiy IP: `TRUST_PROXY`).
- Barcha kiruvchi qiymatlar serverda tekshiriladi, xato tushunarli xabar bilan qaytadi.
- Oldindan to'langan yozilishni mijoz o'zi bekor qila olmaydi (administrator orqali).
- "Hisobni o'chirish" barcha suhbatlar va rasmlarni butunlay o'chiradi.
- Sirlar (tokenlar, kalitlar) faqat muhit o'zgaruvchilarida. `.env` repoga kirmaydi.

## 7. Oflayn rejim

| Nima | Qanday |
|---|---|
| Sayt qobig'i (HTML, JS, CSS, shriftlar, ikonkalar) | O'rnatishda oldindan keshlanadi, har yangi versiyada yangilanadi |
| AI modellar va WASM (~37 MB) | Birinchi ishlatishda keshlanadi. Trafik tejash rejimi o'chiq bo'lsa, fonda oldindan yuklanadi |
| Xizmatlar, ustalar, portfolio, parvarish | Tarmoq birinchi (4 soniya kutish), bo'lmasa oxirgi nusxa |
| Shaxsiy ma'lumotlar, chat, yozilish | Keshlanmaydi. Internet yo'qligi aniq yozib ko'rsatiladi, internet qaytganda avtomatik davom etadi |

Internetsiz ishlaydi: ko'zgu (kamera va surat), barcha ranglar va dizaynlar, parvarish bo'limi.
Internet kerak: yozilish, chat, kirish, to'lov.

## 8. Ishga tushirish va deploy

| Usul | Buyruq |
|---|---|
| Windows (Python) | `ishga-tushirish.bat` (batafsil: `TERMINAL.md`) |
| Python | `pip install -r requirements.txt`, keyin `python run.py` |
| Node.js | `npm install`, `npm run setup`, `npm run build`, `npm start` |
| Docker + HTTPS | `deploy/docker-compose.yml` (Caddy) |
| Render | GitHub'ga push → avtomatik deploy. Doimiy ma'lumot uchun disk kerak |

## 9. Sifat nazorati

- `npm run lint`: ESLint.
- `npm test`: 45 ta test (API, ikki til, tirnoq geometriyasi, katalog).
- `python -m pytest`: Python server API testlari.
- Brauzer testlari (Playwright): har bir bo'lim telefon va kompyuter o'lchamida, ikkala tilda, mehmon, mijoz va usta
  sifatida. Konsol xatolari, gorizontal siljish va oflayn rejim tekshiriladi.
