# Dizayn tizimi — "Lavanda va tilla"

Och binafsha (lavanda), tilla va oq. G'oya: **tilla ip** sahifadan o'tib boradi — sarlavha ustidagi
ingichka tilla chiziq, bo'limlar orasidagi chok, o'lchov lentasi, footer. Milliy naqshlar (suzani gul,
girih yulduz, bodom, abr/atlas) bezak sifatida, o'lchov bilan ishlatiladi.
Barcha qiymatlar `app/static/css/app.css` boshida CSS o'zgaruvchilar sifatida turadi.
Eski token nomlari (`--anor`, `--indigo`, `--zafaron`) saqlangan — barcha komponentlar avtomatik yangi rangga o'tdi.

## Ranglar

| Token | Yorug' | Qorong'u | Vazifasi |
|---|---|---|---|
| `--anor` (asosiy) | `#6A3DC2` binafsha | `#B89BFF` | Tugmalar, havolalar |
| `--indigo` | `#3D2A72` to'q olxo'ri | `#CDBBFF` | Sarlavha urg'usi, jadval boshi |
| `--zafaron` | `#D9AE3F` tilla | `#E6C25C` | **Faqat fon/to'ldirish**: lenta, ip, nishon |
| `--gold-text` | `#8A6414` | `#EBCB73` | Tilla rangdagi matn (kicker, andoza yozuvlari) |
| `--lilac` / `--lilac-soft` | `#B9A2F2` / `#EFE8FD` | `#8E6FE0` / `#2A2145` | Halqalar, hover foni |
| `--bg` / `--surface` | `#FBF9FF` / `#FFFFFF` | `#120D1E` / `#1B1530` | Sahifa / karta foni |
| `--text` / `--muted` | `#221A38` / `#615878` | `#F3EFFC` / `#B7ADCF` | Matn |

Gradientlar: `--grad-violet` (tugmalar), `--grad-gold` (lenta, ip, raqamli munchoqlar), `--grad-aurora` (fon nuri).
Bannerlar va footer ikkala rejimda ham to'q olxo'ri (`#5B32B5 → #2C1863`) + oq matn.

### WCAG AA kontrast (hisoblangan)

| Juftlik | Nisbat |
|---|---|
| matn / fon | 15.79 ✅ |
| binafsha / oq; oq matn / binafsha tugma | 6.86 ✅ |
| oq / tugma gradientining och uchi `#7B4FD6` | 5.34 ✅ |
| to'q olxo'ri / fon | 11.34 ✅ |
| muted / oq | 6.61 ✅ |
| tilla matn `#8A6414` / oq | 5.37 ✅ |
| **tilla `#D9AE3F` / oq** | **2.08 ❌ matn uchun yaroqsiz** |
| lenta matni / tilla (to'q va och uchi) | 7.61 / 14.07 ✅ |
| oq / olxo'ri banner; tilla raqam / banner | 8.18 / 5.83 ✅ |
| Q: matn / fon | 16.84 ✅ |
| Q: binafsha / fon | 8.32 ✅ |
| Q: tugma matni / tugma (ikki uchi) | 8.10 / 5.06 ✅ |
| Q: muted / karta | 8.27 ✅ |
| footer matn / havola | 10.28 / 10.56 ✅ |

**Qaror:** `--zafaron` hech qachon och fonda matn bo'lmaydi; tilla matn kerak bo'lsa `--gold-text`.
Qorong'u rejimda tugma matni oq emas, to'q (`--on-anor: #160F27`).

## Milliy naqshlar

- **Suzani gul** — bosh sahifada sekin aylanadigan tilla rozetka; footer va bannerlarda xira suzani to'ri.
- **Girih yulduz** — har bir sahifa sarlavhasi ostida tilla chiziq va 8 qirrali yulduz.
- **Bodom (do'ppi naqshi)** — bosh sahifadagi bodom tasmasi.
- **Abr / atlas** — kasb rasmlari orqasidagi to'lqinsimon naqsh; «Ayollar stilisti» rasmida atlas ko'ylak.
- **Non** — «Pazandalik» rasmida naqshli o'zbek noni.
Hammasi SVG (data URI), alohida fayl yuklanmaydi; CSP `img-src data:` ruxsat beradi.

## Kasb rasmlari

- Haqiqiy suratlar: Wikimedia Commons'dan, faqat erkin litsenziya (CC0, CC BY, CC BY-SA, public domain).
  O'z serverimizda, 720×480 WebP (~60–120 KB), `loading="lazy"`. Mualliflar `/rasmlar` sahifasida,
  kasb sahifasida esa rasm ostida ko'rsatiladi. Ro'yxat: `app/content/craft_photos.py`.
- Surati yo'q kasb (masalan, usta qo'shgan yangi kasb, hozircha SMM va Xattotlik) uchun qo'lda chizilgan SVG rasm (`partials/craft_art.html`).
- **Admin rasmni almashtira oladi:** `/admin/kasblar/<kasb>` → «Kasb rasmi». JPG/PNG/WebP, 8 MB gacha; server rasmni
  tekshiradi, 720×480 ga kesadi, WebP qilib qayta saqlaydi (EXIF/joylashuv o'chadi) va bazada saqlaydi
  (Render diski har deploy'da tozalanadi). Yuklangan rasm asl rasmdan ustun turadi; «o'chirish» asl rasmga qaytaradi.

## Shriftlar

- Sarlavha: **Noto Serif** 700. Matn: **Noto Sans** 400/700.
- O'z serverimizdan beriladi (`app/static/fonts/`, @fontsource, OFL litsenziya), CDN yo'q.
- Faqat kerakli to'plamlar: `latin`, `cyrillic`, `cyrillic-ext`, `unicode-range` bilan —
  brauzer faqat sahifada uchragan harflar faylini yuklaydi. Lotin sahifa uchun ~45 KB.
- Tekshirildi (fontTools bilan): `ʻ` U+02BB, `ʼ` U+02BC, `’` U+2019 — latin faylida bor;
  `қ ғ ҳ` — `cyrillic-ext` faylida, `ў` — `cyrillic` faylida bor.

## Tasvir tili

- **Nuqtali chok chizig'i** (`hr.stitch`) — bo'limlarni ajratuvchi.
- **O'lchov lentasi** (`.tape-progress`) — progress-bar (2-bosqichda darslar uchun).
- **Bichish chizmasi** — bosh sahifadagi andoza bo'laklari (OLD, ORQA, YENG, YOQA) mato ustida.
- **Bo'r chizig'i** — za'faron rangli egri chiziq.
- **Mato to'qimasi** — fon ustida 2.5% shaffoflikdagi to'r.
- **Ikat aksenti** — sarlavha ustidagi 5px chiziq. Faqat shu yerda, bezak sifatida ko'paytirilmaydi.

## Komponentlar

`.btn` (+ `--ghost`, `--large`, `--small`, `--block`), `.field`, `.notice`, `.alert`,
`.badge`, `.module-card`, `.order-card`, `.result-card`, `.empty-state`, `.stat`, `.table`.
Barcha bosiladigan elementlar kamida 48px (`--tap`).

## Harakat

Animatsiyalar faqat `prefers-reduced-motion: no-preference` bo'lganda ishlaydi:
tilla ipning oqishi, rozetkaning sekin aylanishi (80 s), uchqunlar, tugmadagi tilla yaltirash,
bosh sahifa matnining ko'tarilishi, kartalarning hover'da ko'tarilishi va tepasida tilla ip,
sahifa pastga aylantirilganda bo'limlarning ohista paydo bo'lishi (IntersectionObserver;
JS bo'lmasa yoki «kamroq harakat» yoqilgan bo'lsa hamma narsa darhol ko'rinadi).

## Tailwind haqida qaror

Prompt Tailwind (build bilan) taklif qilgan edi. 1-bosqichda **oddiy CSS + o'zgaruvchilar** tanlandi:
Render Python servisida Node build kerak bo'lmaydi, CSS bitta fayl (~20 KB). Kerak bo'lsa
keyinroq Tailwind'ga o'tish mumkin — tokenlar shu yerda tayyor.


## 2-bosqich komponentlari

- **O'lchov lentasi progress** (`.tape-progress`): kurs va dars sahifalarida. Kenglik `data-pct` orqali JS bilan beriladi,
  chunki CSP inline `style` atributlarini taqiqlaydi.
- **Dars qadamlari**: 1 Nazariya → 2 Video → 3 Topshiriq → 4 Test, har biri anor rangli raqamli doira bilan.
- **Video "fasad"**: dastlab faqat rasm (≈20 KB) yuklanadi, YouTube pleyeri (≈1 MB) faqat tugma bosilganda.
  Sekin internet uchun muhim. Pleyer `youtube-nocookie.com` orqali ochiladi.
- **Status nishonlari**: tekshirilmagan (indigo), tasdiqlangan (yashil), rad etilgan (qizil).
- **Chat**: foydalanuvchi xabari o'ngda (zig'ir foni), maslahatchi xabari chapda (nuqtali chegara — "chok" motivi).
- Desktop menyusi 1240px dan boshlanadi; undan torroq ekranlarda menyu tugmasi ko'rsatiladi.

## Rasmdan fason (tikuv studiyasi)

- **Kirish bloki** (`.style-feature`): studiya bosh sahifasida o'lcham olish blokidan keyin, xuddi shu to'q binafsha
  `guide-feature` uslubida; rasmi — kiyim surati → oltin strelka → punktir andoza.
- **Jarayon chizig'i** (`.style-flow`): 4 ta oltin raqamli qadam (rasm → AI → o'lcham → andoza).
- **Natija kartochkasi** (`.style-result`, `.style-banner`): to'q binafsha fon, oltin chegara; fason belgilari
  oltin hoshiyali «chip»lar (`.style-chips`). Har doim «AI tahlili · taxminiy» nishoni va ogohlantirish bor.
- **Yuklash maydoni**: lilac punktir chegarali katta fayl tanlagich; rozilik belgisi majburiy.
- Sekin AI so'rovida tugma `data-busy-text` bilan «Tahlil qilinmoqda…» holatiga o'tadi (JS bo'lmasa ham forma ishlaydi).
- AI andoza chizmaydi: faqat fasonni tasvirlaydi va uzunlik/yeng/kenglikni tanlaydi; andoza tekshirilgan formulalardan.

## Mato tejash va qolip

- **Shakl bo'yicha joylashtirish**: bo'laklar haqiqiy konturi bo'yicha bir-biriga «kiydiriladi»; 180° teskari qo'yilgan
  bo'lak chizmada ikkinchi qatorda «(teskari)» deb yoziladi. Yo'nalishli mato belgilansa, hamma bo'lak bir tomonga qaraydi.
- **Belga moslangan ko'ylak**: rombsimon bel vitochkalari andozada (ekranda va PDF'da) ingichka chiziq bilan;
  tikish tartibiga «Bel vitochkalari» va «Kiyib ko'rish (primerka)» qadamlari qo'shiladi.

## Kurs sertifikati (PDF)
- Fayl: `app/services/certificate_pdf.py` (fpdf2, Noto shriftlari), A4 albom.
- Ranglar: oq varaq; och binafsha ramka `#F1EAFF`; atlas uslubidagi romb zanjiri (pushti `#FF70AF`, tilla `#E5AC2E`, lilak `#C4ACFC`);
  tilla chiziq va pushti "tikuv" punktiri; sarlavha binafsha `#7C4DDB`, ism to'q binafsha `#3D2A72`, ism ostida pushti chiziq.
- Tepada har kasbning o'z medalyoni: `app/static/cert_icons/<kasb slug>.png` (pushti-binafsha doira, tilla halqa, oq belgi).
  Yangi kasb uchun rasm bo'lmasa `default.png` (mukofot belgisi) ishlatiladi. Belgilar: Tabler (MIT) va Lucide (ISC), `LICENSES.txt`.
- Pastda: sana, tilla muhr (girih yulduzi), raqam va haqiqiylikni tekshirish havolasi.
- Halollik: "davlat namunasidagi diplom yoki malaka hujjati emas" degan yozuv doim turadi.

## Hunarmand bozori (/bozor)
- Ayollar o'zi tayyorlagan buyumlarni e'lon qiladi; xaridor sotuvchiga to'g'ridan-to'g'ri yozadi (Telegram yoki, rozilik bilan, telefon).
  Onlayn to'lov YO'Q — to'lov provayderi va yuridik shaxs talab qiladi; har sahifada ochiq ogohlantirish bor.
- Kartochka: kvadrat rasm, pastida tilla chiziq (`--zafaron`), narx binafsha (`--anor`) va qalin; 2 / 3 / 4 ustun (telefon / planshet / kompyuter).
- Rasmlar: 1–3 ta, WebP, uzun tomoni 1000 px, EXIF/GPS o'chiriladi, bazada saqlanadi (bepul serverda doimiy disk yo'q).
- Kategoriyalar: kiyim, taqinchoq, shirinlik, sovun va gullar, to'qilgan buyumlar, uy bezaklari, boshqa.
- Narx maydoni yonida aqlli kalkulyatorga havola — mehnat tekinga ketmasin.
- Nazorat: 3 ta turli foydalanuvchidan shikoyat kelsa e'lon avtomatik yashiriladi; admin `/bozor/shikoyatlar`da ko'rib qayta ochadi
  yoki yashirin qoldiradi. Admin boshqa e'lonlarga aralashmaydi. Cheklov: kuniga 10 ta e'lon (foydalanuvchi bo'yicha).

## Bo'limlar tartibi (2026-12-22)
- Asosiy menyu va bosh sahifa: Akademiya → Tikuv studiyasi → Kalkulyator → Bozor → Buyurtmalar → AI maslahatchi →
  «Mahalla va imkoniyatlar». Menyuda boshqa bo'lim yashirilmaydi.
- «Kabinetim» ochiladigan menyusi faqat kirgan foydalanuvchiga ko'rinadi va faqat shaxsiy narsalarni saqlaydi:
  mening mahsulotlarim, usta/faol/admin paneli, parol, chiqish.
- «Mahalla va imkoniyatlar» — bitta bo'lim, uch yorliq: «Imkoniyatlar» (`/imkoniyatlar/`), «Yo'riqnomalar» (`/mahalla/huquq`,
  faqat tadbirkorlik va bepul ta'lim) va «Mahallam» (`/mahalla/`). Manzillar o'zgarmadi, eski havolalar ishlaydi.
  Faol yorliq `aria-current="page"` bilan binafsha fonda.

## Mening kiyimlarim va kiyimlar katalogi (2026-12-22)
- Studiyada hisoblangan kiyim «Kiyimni saqlash» bilan `saved_garments` jadvaliga tushadi (ko'pi bilan 50 ta).
  Kartochka: andozaning birinchi bo'lagi (yoki tasdiqlangan rasm), nom, sana, taxminiy mato; ochish, PDF, nom, o'chirish.
- Katalog (`/studiya/katalog`) ixtiyoriy: rasm + aniq rozilik → admin tekshiruvi → chiqadi. Rasm WebP ga qayta
  kodlanadi (EXIF/GPS o'chadi). Katalogda o'lchamlar hech qachon ko'rsatilmaydi. Egasi istalgan vaqtda olib tashlaydi —
  rasm ham o'chadi. Holat belgilari: «Faqat menga» (kulrang), «Tekshiruvda» (sariq), «Katalogda» (yashil), «Rad etildi» (qizil).

## Ovozli boshqaruv (2026-12-25)
- Sarlavhada mikrofon tugmasi (menyu tugmasi yonida, telefonda ham ko'rinadi). Bosilganda to'q binafsha, puls bilan.
- Holat pastda yumaloq "pill" ichida (`aria-live`). Rozilik, "Siz ... ni nazarda tutdingizmi?" va "Nima deyish mumkin?" —
  `<dialog>` oynalari. Kalkulyatorda ovoz bilan to'ldirilgan maydon tilla halqa bilan belgilanadi.

## Buyurtmalar doskasi (2026-12-25)
- Holatlar: ochiq → kelishildi (ijrochi tanlandi) → bajarildi; "yopildi" — muallif yoki admin yopgan. Tarix faqat muallif va
  tanlangan ijrochiga ko'rinadi; muallif telefoni faqat tanlangan ijrochiga chiqadi.
- 3 tagacha namuna rasm (WebP, EXIF o'chiriladi, bazada). Sariq "Xavfsiz kelishish uchun" bloki yangi va buyurtma sahifasida.
- "Sizga mos buyurtmalar": Akademiyada dars o'tgan kasb + profil hududi; Kabinetim menyusida yangi buyurtmalar soni.
