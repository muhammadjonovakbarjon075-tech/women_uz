"""Huquq va yordam: tadbirkorlik va bepul ta'lim bo'yicha yo'riqnomalar hamda foydali raqamlar.

Har bir maqola ochiq manbalar asosida tayyorlangan, manbasi va tekshirilgan sanasi ko'rsatilgan.
Aniq summalar tez-tez o'zgaradi — ular o'rniga rasmiy sahifaga yo'naltiriladi.
Bu yuridik yoki moliyaviy maslahat emas; admin maqolalarni /mahalla/admin/huquq sahifasida tahrirlay oladi.

2026-12-22: oilaviy-huquqiy maqolalar (zo'ravonlik, aliment, ta'til, nafaqa, murojaat) olib tashlandi —
ular RETIRED_SLUGS da; mavjud bazada migratsiya ularni yashiradi (o'chirmaydi).
"""
from datetime import date

CHECKED = date(2026, 11, 26)
UPDATED = date(2026, 12, 22)

RETIRED_SLUGS = (
    "zoravonlikdan-himoya-himoya-orderi",
    "qayerga-murojaat-qilish",
    "homiladorlik-va-tugish-tatili",
    "aliment",
    "bolalar-nafaqasi-va-moddiy-yordam",
)
RETIRED_HOTLINES = ("1146", "102", "103")

HOTLINES = [
    ("1242", "Davlat xizmatlari (my.gov.uz)",
     "Biznesni ro'yxatdan o'tkazish va boshqa davlat xizmatlari bo'yicha savollar, kecha-kunduz."),
    ("1198", "Soliq qo'mitasi", "Soliqlar, o'zini o'zi band qilish va hisobot topshirish bo'yicha savollar."),
    ("1100", "Biznes-ombudsman", "Biznesingizga noqonuniy to'sqinlik qilinsa yoki tekshiruv, jarima bo'yicha shikoyat bo'lsa."),
    ("+998 71 200 06 00", "Bandlik vazirligi", "Ish topish, bepul kasb kurslari va bandlik masalalari."),
    ("112", "Favqulodda yagona xizmat", "Har qanday favqulodda holatda."),
]

ARTICLES = [
    {
        "slug": "ayollar-tadbirkorligi-kreditlar",
        "category": "tadbirkorlik",
        "checked_on": UPDATED,
        "title": "Ayollar tadbirkorligi: imtiyozli kredit va subsidiya",
        "summary": "Xotin-qizlar biznesi uchun 2026-yildagi kredit dasturlari, oilaviy tadbirkorlik kreditlari va subsidiya: shartlar, qayerga borish va nimani tekshirish kerak.",
        "body": (
            "Davlat ayollarning o'z ishini boshlashi va kengaytirishi uchun uch yo'l bilan yordam beradi: kichik summali oilaviy tadbirkorlik kreditlari, kattaroq loyihalar uchun imtiyozli kreditlar va yangi boshlayotganlar uchun subsidiya.\n\n"
            "1. Oilaviy tadbirkorlik kreditlari — uyda yoki kichik ish boshlash uchun\n"
            "• 2026-yil 1-martdan 37 ta «og'ir» tumanda yillik 12 foiz, boshqa tumanlarda 17,5 foiz stavkada berilishi e'lon qilingan.\n"
            "• Eng ko'p summa 50 million so'mgacha oshirilgan.\n"
            "• Xalq banki sahifasiga ko'ra muddat 84 oygacha, shundan imtiyozli (asosiy qarz to'lanmaydigan) davr 36 oygacha.\n"
            "• Ariza oilakredit.uz platformasida onlayn yoki bank filialida topshiriladi.\n\n"
            "2. Xotin-qizlarning tadbirkorlik loyihalari uchun kredit — kattaroq loyihalar uchun\n"
            "• 2026-yil 1-yanvardan xotin-qizlar loyihalariga Markaziy bank asosiy stavkasi + 10 foiz punkt (e'lon paytida 24 foiz) stavkada, BHMning 25 ming baravarigacha (taxminan 10,3 mlrd so'mgacha) kredit ajratilishi belgilangan.\n"
            "• 2026–2027-yillarda «Hamroh» xotin-qizlar tadbirkorligini qo'llab-quvvatlash kompaniyasi orqali 6 000 ta ayol loyihasiga 2 trillion so'm yo'naltirilishi e'lon qilingan.\n"
            "• Kreditlar Xalq banki va Mikrokreditbank orqali beriladi.\n\n"
            "3. Subsidiya — qaytarilmaydigan yordam\n"
            "• Tadbirkorlikni yangi boshlayotgan ayollarga subsidiya 2022-yilgi Prezident farmoni bilan 7 million so'mdan 10 million so'mgacha oshirilgan. Hozirgi miqdor va shartlarni mahallangizdagi xotin-qizlar faolidan aniqlang.\n"
            "• Subsidiya va imtiyozli kreditlarning ko'pi mahalla orqali boshlanadi: xotin-qizlar faoli sizga mos dasturni aytadi va hujjatlarga yordam beradi. Uni «Mahallam» bo'limidan toping.\n\n"
            "Kredit olishdan oldin\n"
            "• Oylik to'lovni daromadingiz bilan solishtiring. To'lov oylik daromadingizning katta qismini olsa — kichikroq summa so'rang.\n"
            "• Qisqa biznes reja yozing: nima sotasiz, kimga, qancha xarajat va qancha foyda. Mahsulot narxini Women UZ «Kalkulyator»ida hisoblang.\n"
            "• Shartnomadagi to'liq foiz, jarima va imtiyozli davrni o'qing; tushunmagan joyingizni bankdan so'rang.\n"
            "• «Kredit olib beraman» deb pul so'raganlarga pul bermang. Ariza faqat bank va rasmiy platforma orqali topshiriladi.\n\n"
            "Foiz stavkalari va summalar tez-tez o'zgaradi. Yuqoridagilar e'lon qilingan shartlar — aniq shartni bankdan yoki oilakredit.uz dan so'rang."
        ),
        "source_name": "Gazeta.uz: xotin-qizlar loyihalari uchun imtiyozli kredit (2025-yil dekabr)",
        "source_url": "https://www.gazeta.uz/oz/2025/12/04/women-entrepreneurship/",
        "extra_sources": [
            ["Kapital.uz: «og'ir» hududlarda oilaviy biznes krediti 12 foiz (2026)", "https://kapital.uz/uz/12-foizli-kredit-stavkasi/"],
            ["Xalq banki: «Har bir oila — tadbirkor» krediti", "https://xb.uz/page/har-bir-oila-tadbirkor-yonalishida-ajratiladigan-kredit"],
            ["Daryo.uz: 6 ming ayol loyihasiga 2 trln so'm", "https://daryo.uz/2025/12/04/ozbekistonda-6-ming-xotin-qizning-tadbirkorlik-loyihasiga-2-trln-som-yonaltiriladi/"],
            ["PF-87 (07.03.2022) — subsidiya 10 mln so'm, lex.uz", "https://lex.uz/uz/docs/-5899498"],
            ["Mikrokreditbank: xotin-qizlar tadbirkorligi", "https://mkbank.uz/uz/women-enterpreneurship/"],
        ],
    },
    {
        "slug": "magistratura-kontrakti-davlat-hisobidan",
        "category": "talim",
        "title": "Magistraturadagi xotin-qizlarning kontrakti davlat hisobidan",
        "summary": "Davlat OTMlari magistraturasida o'qiyotgan xotin-qizlarning bazaviy kontrakt to'lovi davlat byudjetidan qoplanadi.",
        "body": (
            "Hukumat qarori (447-son, 15.08.2022) asosida davlat oliy ta'lim muassasalari magistraturasida o'qiyotgan xotin-qizlarning kontrakt to'lovi qaytarish shartisiz davlat byudjetidan qoplanadi.\n\n"
            "• Kontraktning bazaviy summasi qoplanadi.\n"
            "• Qoplanmaydi: tabaqalashtirilgan (super) kontrakt asosida o'qiyotganlar, nodavlat OTM talabalari va arizani muddatida bermaganlar.\n"
            "• Ariza o'qiyotgan OTM rektori nomiga beriladi. Muddati har o'quv yili e'lon qilinadi (oldingi yillarda sentyabr o'rtasigacha bo'lgan) — OTMingizdan aniqlang."
        ),
        "source_name": "Spot.uz: magistrant xotin-qizlarga kontrakt qoplanadi (2025)",
        "source_url": "https://www.spot.uz/oz/2025/09/10/tuition-fee",
        "extra_sources": [
            ["Oliygoh.uz: ariza muddati haqida", "https://oliygoh.uz/post/hurmatli-xotin-qizlar-15-sentabrga-qadar-rektor-yoki-direktor-nomiga-ariza-yozmasangiz-kontrakt-pullaringizni-davlat-qoplab-bermaydi"],
        ],
    },
    {
        "slug": "oliy-talim-qoshimcha-grant-kvotasi",
        "category": "talim",
        "title": "Oliy ta'limda xotin-qizlar uchun qo'shimcha davlat granti",
        "summary": "Har yili xotin-qizlar uchun bakalavriatda qo'shimcha grant o'rinlari ajratiladi; ehtiyojmand oilalar qizlari uchun tavsiyanoma tizimi bor.",
        "body": (
            "2026/2027-o'quv yili uchun bakalavriatning kunduzgi ta'limiga xotin-qizlar uchun 4 000 ta qo'shimcha davlat granti ajratilgan.\n\n"
            "• Ehtiyojmand oilalardagi xotin-qizlar uchun tavsiyanoma olish bosqichi bo'ladi. 2025-yilda arizalar 30-maydan 8-iyungacha onlayn qabul qilingan.\n"
            "• Keyingi o'quv yili uchun sanalar va shartlar oldindan e'lon qilinadi — bahorda kuzatib boring.\n"
            "• Kollej va texnikumlarda ham ayrim yo'nalishlarda xotin-qizlar uchun davlat granti asosida ta'lim mavjud."
        ),
        "source_name": "Infoedu: xotin-qizlar uchun 4 000 ta qo'shimcha grant",
        "source_url": "https://infoedu.uz/xotin-qizlar-uchun-4-000-ta-qoshimcha-davlat-granti-kvotasi-ajratildi",
        "extra_sources": [
            ["Jarayon.uz: tavsiyanoma olish", "https://jarayon.uz/6333/"],
        ],
    },
    {
        "slug": "uydan-bepul-oqish-platformalari",
        "category": "talim",
        "checked_on": date(2026, 12, 20),
        "title": "Uydan turib bepul o'qish: 5 ta ishonchli platforma",
        "summary": "Telefon orqali bepul o'qish mumkin bo'lgan davlat loyihalari va taniqli ta'lim saytlari: sun'iy intellekt, IT, kasblar, chet tillari va maktab fanlari.",
        "body": (
            "Uydan chiqmasdan, telefon yoki kompyuter orqali bepul o'qish mumkin bo'lgan platformalar. Ularning ko'pchiligi davlat loyihalari.\n\n"
            "• aileaders.uz — «5 million AI yetakchilari» loyihasining platformasi. Sun'iy intellekt va IT bo'yicha 100 ga yaqin bepul kurs: Coursera, Oracle, Huawei, AWS va boshqa xalqaro hamkorlardan. Saytda ro'yxatdan o'tib o'qiladi.\n"
            "• Qizlar akademiyasi (qizlarakademiyasi.uz) — Yoshlar ishlari agentligi loyihasi. 14–30 yoshdagi qizlar, uy bekalari va farzand tarbiyasi bilan band ayollar uchun bepul kurslar: IT, ingliz tili, dizayn, biznes, SMM. Asosan mobil ilova orqali; kurslarda surdo tarjima bor.\n"
            "• Ustoz AI — Yoshlar ishlari agentligi loyihasi. 40 ga yaqin zamonaviy kasb bo'yicha bepul video darslar: grafik dizayn, videomontaj, marketing, HR, animatsiya va boshqalar. Mobil ilova (Play Market, App Store), YouTube va Telegram orqali.\n"
            "• Ibrat Farzandlari — Ibrat Academy (ibratfarzandlari.uz) — Yoshlar ishlari agentligi loyihasi. Ingliz, rus, fransuz va boshqa tillarni bepul o'rgatadi; avval daraja testi topshiriladi, keyin darajangizga mos darslar beriladi. Yosh chegarasi yo'q.\n"
            "• Xan akademiyasi o'zbek tilida (uz.khanacademy.org) — dunyoga mashhur bepul ta'lim platformasining o'zbekcha talqini: matematika va tabiiy fanlar. Farzandingiz bilan birga o'qish uchun ham qulay.\n\n"
            "Ehtiyot bo'ling: faqat rasmiy sayt va ilovalardan foydalaning, SMS kodni hech kimga bermang. Ba'zi ilovalarda alohida pullik kurslar ham bo'lishi mumkin — to'lashdan oldin tekshiring.\n\n"
            "Kurslar ro'yxati tez-tez yangilanadi, eng so'nggi ma'lumotni platformaning o'zidan ko'ring."
        ),
        "source_name": "Yoshlar ishlari agentligi loyihalari — gov.uz",
        "source_url": "https://gov.uz/oz/yoshlar/sections/bizning-loyihalar",
        "extra_sources": [
            ["aileaders.uz — bepul AI va IT kurslari", "https://aileaders.uz"],
            ["«Qizlar akademiyasi» loyihasi — gov.uz", "https://gov.uz/oz/yoshlar/sections/view/28285"],
            ["«Ustoz AI» loyihasi — gov.uz", "https://gov.uz/oz/yoshlar/sections/view/28204"],
            ["«Ibrat Farzandlari» loyihasi — ibratfarzandlari.uz", "https://ibratfarzandlari.uz/"],
            ["Xan akademiyasi o'zbek tilida", "https://uz.khanacademy.org"],
        ],
    },
    {
        "slug": "biznes-boshlash-kerakli-raqamlar",
        "category": "tadbirkorlik",
        "checked_on": date(2026, 12, 20),
        "title": "O'z ishini boshlayotgan ayollar uchun kerakli raqamlar",
        "summary": "Biznes ochish, soliq, bank va tadbirkor huquqlari bo'yicha savol tug'ilsa, qayerga qo'ng'iroq qilish kerak — rasmiy raqamlar.",
        "body": (
            "O'z ishingizni boshlamoqchi yoki rivojlantirmoqchi bo'lsangiz, savollaringizga shu rasmiy raqamlar orqali javob olasiz. Qo'ng'iroqdan oldin savolingizni qisqa yozib oling.\n\n"
            "• 1242 — Davlat xizmatlari portali (my.gov.uz) aloqa markazi, kecha-kunduz. Davlat xizmatlari, jumladan biznesni ro'yxatdan o'tkazish bo'yicha umumiy savollar. Taklif va shikoyatlar uchun — 1148.\n"
            "• 1198 — Soliq qo'mitasi ishonch telefoni. Soliq turlari, soliqni hisoblash va hisobot topshirish bo'yicha savollar. Shahar raqami: (71) 244-98-98.\n"
            "• 1100 — Biznes-ombudsman (tadbirkorlar huquqlarini himoya qilish vakili), kecha-kunduz. Biznesingizga noqonuniy to'sqinlik qilinsa yoki tekshiruv, jarima bo'yicha shikoyatingiz bo'lsa. Shahar raqami: (71) 202-08-98.\n"
            "• (71) 200-00-44 — Markaziy bankning ishonch telefoni. Bank xizmati bo'yicha muammo bo'lsa, avval bankning o'ziga murojaat qiling; hal bo'lmasa — Markaziy bankka.\n"
            "• 1106 — Xalq banki aloqa markazi: kredit, hisob raqam va boshqa bank xizmatlari. Boshqa banklarning rasmiy raqamlari Markaziy bank saytidagi (cbu.uz) «Kredit tashkilotlari» bo'limida.\n"
            "• (71) 200-06-00 — Kambag'allikni qisqartirish va bandlik vazirligining ishonch telefoni: ish topish, kasbga o'qish va bandlik masalalari.\n\n"
            "Ayollarga beriladigan subsidiya va imtiyozli kreditlar ko'pincha mahalla orqali boshlanadi. «Mahallam» bo'limida o'z mahallangiz telefonini toping va xotin-qizlar faoliga murojaat qiling.\n\n"
            "Ehtiyot bo'ling: bank yoki soliq xodimi hech qachon SMS kod, karta PIN-kodi yoki parolni so'ramaydi. Bunday so'rov bo'lsa — bu firibgarlik.\n\n"
            "Raqamlar o'zgarishi mumkin — eng so'nggi ma'lumotni quyidagi rasmiy saytlardan tekshiring."
        ),
        "source_name": "Soliq qo'mitasining yagona telefon raqami — gov.uz",
        "source_url": "https://gov.uz/oz/soliq/sections/soliq-organlarining-yagona-telefon-raqami",
        "extra_sources": [
            ["Davlat xizmatlari portali — my.gov.uz", "https://my.gov.uz/en"],
            ["Biznes-ombudsman — biznesombudsman.uz", "https://biznesombudsman.uz/"],
            ["Markaziy bank: murojaat tartibi — cbu.uz", "https://cbu.uz/uz/services/citizens/procedure/"],
            ["Xalq banki — Markaziy bank ro'yxatida", "https://cbu.uz/uz/credit-organizations/banks/head-offices/goss/xb/"],
            ["Bandlik vazirligi — gov.uz", "https://gov.uz/oz/bv"],
        ],
    },
    {
        "slug": "ozini-ozi-band-qilish-yoki-yatt",
        "category": "tadbirkorlik",
        "checked_on": UPDATED,
        "title": "O'zini o'zi band qilish yoki YaTT: qaysi biri sizga mos?",
        "summary": "Uyda tikish, pishiriq, sovun gul yoki qo'l ishlarini qonuniy sotish uchun ikki yo'l: ro'yxatdan o'tish tartibi va 2026-yildagi soliqlar.",
        "body": (
            "Uyda tayyorlagan narsangizni muntazam sotsangiz, faoliyatingizni rasmiylashtirgan ma'qul. Shunda tinch ishlaysiz, bank kredit berishi osonlashadi va davlat dasturlarida qatnasha olasiz.\n\n"
            "O'zini o'zi band qilgan shaxs — eng oddiy yo'l\n"
            "• Faoliyat yuritadigan hududingiz soliq organida ro'yxatga qo'yilasiz, buning uchun haq olinmaydi.\n"
            "• Telefondan: «Soliq» mobil ilovasi → «Xizmatlar» → «O'zini o'zi band qilish». Shaxsingiz JShShIR yoki elektron imzo (ERI) orqali tasdiqlanadi. Soliq organining o'ziga borish ham mumkin.\n"
            "• Faqat ruxsat berilgan faoliyat turlari bilan shug'ullanish mumkin — o'z ishingiz ro'yxatda borligini ilovada tekshiring.\n\n"
            "Yakka tartibdagi tadbirkor (YaTT) — biznes kengaysa\n"
            "• Yollanma ishchi olsangiz, savdo hajmi oshsa yoki faoliyatingiz o'zini o'zi band qilganlar ro'yxatida bo'lmasa kerak bo'ladi.\n"
            "• Davlat xizmatlari markazi yoki my.gov.uz orqali ro'yxatdan o'tiladi.\n"
            "• YaTT o'zi uchun har oy ijtimoiy soliq to'laydi — joriy miqdorni soliq.uz dan yoki 1198 dan aniqlang.\n\n"
            "2026-yildagi soliq\n"
            "• 2026-yil 1-yanvardan yillik savdo aylanmasi 1 milliard so'mgacha bo'lgan YaTT va o'zini o'zi band qilganlar uchun aylanmadan olinadigan soliq 1 foiz.\n"
            "• Daromadi 100 million so'mgacha bo'lgan o'zini o'zi band qilganlarni bu soliqdan ozod qilish tartibi bekor qilingan.\n"
            "• O'zini o'zi band qilganlar uchun ijtimoiy soliq hozircha ixtiyoriy: yiliga kamida 1 BHM to'lasangiz (2026-yil fevralda 412 ming so'm), bu pensiya stajingizga hisoblanadi.\n"
            "• 2026-yil dekabrida bu ijtimoiy soliqni majburiy qilish loyihasi e'lon qilindi. Bu hali loyiha — qabul qilinsa, shartlar o'zgaradi.\n\n"
            "Ehtiyot bo'ling: ko'chada yoki telefonda «sizni o'zini o'zi band qilgan sifatida ro'yxatga qo'yamiz» deb SMS kod yoki shaxsiy ma'lumot so'raganlarga bermang. Ro'yxatdan faqat o'zingiz, rasmiy ilova orqali o'ting.\n\n"
            "Soliq qoidalari tez-tez o'zgaradi. Aniq javob uchun Soliq qo'mitasining 1198 raqamiga qo'ng'iroq qiling."
        ),
        "source_name": "O'zini o'zi band qilgan shaxslar — gov.uz (Soliq qo'mitasi)",
        "source_url": "https://gov.uz/oz/pj/sections/view/2080",
        "extra_sources": [
            ["Kun.uz: 2026-yildan YaTT va o'zini band qilganlar uchun 1 foiz soliq", "https://kun.uz/news/2025/08/12/2026-yildan-boshlab-yatt-va-ozini-band-qilganlar-uchun-aylanma-soligi-1-foizgacha-pasaytiriladi"],
            ["Spot.uz: 100 mln so'mgacha imtiyoz bekor qilindi", "https://www.spot.uz/oz/2025/08/13/self-absorbed"],
            ["Gazeta.uz: ixtiyoriy ijtimoiy soliq — 1 BHM (2026-yil fevral)", "https://www.gazeta.uz/oz/2026/02/09/self-employed/"],
            ["Gazeta.uz: ijtimoiy soliqni majburiy qilish loyihasi (2026-yil dekabr)", "https://www.gazeta.uz/oz/2026/12/22/self-employed-individuals-uzb/"],
        ],
    },
    {
        "slug": "uydan-onlayn-sotishni-boshlash",
        "category": "tadbirkorlik",
        "checked_on": UPDATED,
        "title": "Uydan onlayn sotishni boshlash: 6 qadam",
        "summary": "Tayyorlagan narsangizni internet orqali sotish: narx qo'yish, rasm, e'lon, to'lov, rasmiylashtirish va firibgarlardan ehtiyot bo'lish.",
        "body": (
            "Kichik buyurtmalar bilan boshlang va har bir qadamni yozib boring.\n\n"
            "• 1. Narxni hisoblang. Material, mehnat va qo'shimcha xarajatlarni qo'shing, ustiga foyda qo'ying. Women UZ «Kalkulyator»i taxminiy narxni ko'rsatadi.\n"
            "• 2. Yaxshi rasm oling. Kunduzgi yorug'likda, oddiy fonda, 2–3 tomondan suratga oling.\n"
            "• 3. Aniq e'lon yozing. Nima, o'lchami, rangi, necha kunda tayyor bo'ladi va qayerga yetkazasiz — hammasini yozing.\n"
            "• 4. Joy tanlang. Women UZ «Hunarmand bozori»da bepul e'lon bering; o'z Telegram kanalingiz yoki Instagram sahifangizga ham joylang.\n"
            "• 5. To'lov va yetkazishni oldindan kelishing: qisman oldindan to'lov, pochta yoki olib ketish. Har bir sotuvni daftar yoki telefonda yozib boring.\n"
            "• 6. Rasmiylashtiring. Muntazam sotsangiz, o'zini o'zi band qilgan shaxs sifatida ro'yxatdan o'ting — bu bepul va «Soliq» ilovasi orqali bo'ladi (batafsil: «O'zini o'zi band qilish yoki YaTT» maqolasi). 2026-yilda aylanmadan olinadigan soliq 1 foiz.\n\n"
            "Firibgarlardan ehtiyot bo'ling\n"
            "• Kartangizga pul tushirish uchun faqat karta raqami kerak. SMS kod, PIN-kod, kartaning amal qilish muddati va orqasidagi kodni hech kimga aytmang.\n"
            "• «To'lov qildim» degan rasm (skrinshot) — pul tushdi degani emas. Pul hisobingizga tushganini o'zingiz tekshiring.\n"
            "• Notanish havolalarga bosmang, ilovalarni faqat rasmiy do'kondan o'rnating.\n\n"
            "Bu umumiy maslahatlar. Soliq va ro'yxatdan o'tish bo'yicha aniq ma'lumotni rasmiy manbadan tekshiring."
        ),
        "source_name": "O'zini o'zi band qilgan shaxslar — gov.uz (Soliq qo'mitasi)",
        "source_url": "https://gov.uz/oz/pj/sections/view/2080",
        "extra_sources": [
            ["Kun.uz: 2026-yildan aylanma solig'i 1 foiz", "https://kun.uz/news/2025/08/12/2026-yildan-boshlab-yatt-va-ozini-band-qilganlar-uchun-aylanma-soligi-1-foizgacha-pasaytiriladi"],
            ["Markaziy bank: bank xizmati bo'yicha murojaat tartibi", "https://cbu.uz/uz/services/citizens/procedure/"],
        ],
    },
    {
        "slug": "bepul-kasb-monomarkaz-va-vaucher",
        "category": "talim",
        "checked_on": UPDATED,
        "title": "Bepul kasb o'rganish: monomarkazlar va kasb vaucheri",
        "summary": "Ishsiz yoki rasmiy ishi yo'q ayollar «Ishga marhamat» monomarkazlarida bepul kasb o'rganishi mumkin; ehtiyojmand oilalardagi yoshlar uchun vaucher ham bor.",
        "body": (
            "«Ishga marhamat» monomarkazlari — Bandlik vazirligiga qarashli kasb o'qitish markazlari, ular har bir viloyatda bor.\n\n"
            "Kimlar bepul o'qiydi\n"
            "• Ishsiz va rasmiy ish joyi bo'lmagan fuqarolar, ehtiyojmand oilalar a'zolari.\n"
            "• Bandlik markazi (tuman bandlik bo'limi) yo'llanmasi bilan o'qiyotganlarga o'qish davrida stipendiya to'lanishi va o'qish davri mehnat stajiga qo'shilishi belgilangan. Miqdorini bandlik bo'limidan so'rang.\n\n"
            "Nimalar o'rgatiladi\n"
            "• Viloyatga qarab 20–30 ga yaqin yo'nalish: tikuvchilik, sartaroshlik, oshpazlik, 1C buxgalteriya, zargarlik va boshqalar.\n"
            "• O'qish kasbga qarab 1 oydan 6 oygacha davom etadi, oxirida sertifikat beriladi.\n\n"
            "Qanday yozilish kerak\n"
            "• Mahallangizdagi xotin-qizlar faoli yoki tuman bandlik bo'limiga boring — sizga mos kursga yo'llanma berishadi.\n"
            "• Ba'zi kurslar guruh to'lgandan keyin boshlanadi, shuning uchun navbat bo'lishi mumkin.\n\n"
            "Kasb vaucheri va sertifikat xarajati\n"
            "• Ehtiyojmand oilalardagi ishsiz yoshlarga xususiy o'quv markazida kasb o'rganish uchun bepul vaucher berish tartibi joriy etilgan.\n"
            "• 2026-yil iyunida xalqaro kasb sertifikatini olish xarajatini ham qoplab berish e'lon qilindi.\n"
            "• Vaucher shartlari va navbatini tuman bandlik bo'limidan aniqlang.\n\n"
            "Shartlar hududga qarab farq qiladi — borishdan oldin Bandlik vazirligining (71) 200-06-00 raqamiga qo'ng'iroq qiling."
        ),
        "source_name": "Vazirlar Mahkamasining 183-son qarori (05.04.2021) — lex.uz",
        "source_url": "https://lex.uz/uz/docs/-5354947",
        "extra_sources": [
            ["Spot.uz: yoshlar uchun kasb vaucheri (2026-yil iyun)", "https://www.spot.uz/oz/2026/06/30/occupation-voucher"],
            ["Gazeta.uz: xalqaro kasb sertifikati xarajati qoplanadi (2026-yil iyun)", "https://www.gazeta.uz/oz/2026/06/30/xalqaro-kasb-sertifikati/"],
            ["Review.uz: Samarqand monomarkazi faoliyati", "https://review.uz/uz/post/samarqand-viloyatidagi-ishga-marhamat-monomarkazi-faoliyatini-organish-natijalari"],
            ["Bandlik vazirligi — gov.uz", "https://gov.uz/oz/bv"],
        ],
    },
    {
        "slug": "bepul-it-kurslar-xalqaro-sertifikat",
        "category": "talim",
        "checked_on": UPDATED,
        "title": "Bepul IT kurslari va xalqaro sertifikat",
        "summary": "Davlat loyihalari orqali dasturlash, ma'lumotlar tahlili va sun'iy intellektni bepul o'rganish: Uzbekcoders, Coursera, «AI yetakchilari».",
        "body": (
            "Telefon yoki kompyuter va internet bo'lsa, IT kasblarini bepul o'rganish mumkin. Kurslar xalqaro sertifikat bilan tugaydi — bu masofadan ish topishda yordam beradi.\n\n"
            "• «Bir million o'zbek dasturchilari» (uzbekcoders.uz) — Full-Stack, Android, Front-End va ma'lumotlar tahlili bo'yicha bepul onlayn kurslar. Loyiha BAA hukumati, Raqamli texnologiyalar vazirligi va IT Park ishtirokida tashkil etilgan; 4 oyda 236 mingdan ortiq kishi kursni tugatib, xalqaro sertifikat olgani xabar qilingan.\n"
            "• Coursera — davlat loyihalari doirasida AI Business, Google Cloud, Data Science, Career Brand va Coding yo'nalishlarida bepul kurslar, o'zbekcha subtitr bilan. 2026-yil iyul holatiga 3,4 million o'zbekistonlik platformada ro'yxatdan o'tgan.\n"
            "• «5 million sun'iy intellekt yetakchilari» (aileaders.uz) — «Bir million dasturchi» loyihasining davomi (2025-yil 31-dekabrdagi qaror). Sun'iy intellekt va IT bo'yicha bepul kurslar, faqat ro'yxatdan o'tish kerak.\n\n"
            "Qanday boshlash kerak\n"
            "• Bitta yo'nalish tanlang va har kuni 30–60 daqiqa ajrating.\n"
            "• Ro'yxatdan faqat rasmiy saytda o'ting. Telegramdagi qisqa havolalar eskirgan yoki soxta bo'lishi mumkin.\n"
            "• Sertifikatni yuklab olib saqlang va rezyumengizga qo'shing.\n\n"
            "Qaysi kurslar hozir ochiq va bepul bo'lish shartlari vaqti-vaqti bilan o'zgaradi — platformaning o'zidan tekshiring."
        ),
        "source_name": "Kursiv: 236 ming o'zbekistonlik dasturlashni bepul o'rgandi (2025)",
        "source_url": "https://uz.kursiv.media/uz/2025-04-04/236-ming-ozbekistonlik-dasturlashni-bepul-organdi/",
        "extra_sources": [
            ["Infoedu: Coursera'da 5 yo'nalishda bepul ta'lim", "https://infoedu.uz/ozbekistonliklar-coursera-platformasida-5-ta-yonalish-boyicha-bepul-talim-olishadi"],
            ["Gazeta.uz: Coursera'da 3,4 mln o'zbekistonlik (2026-yil dekabr)", "https://www.gazeta.uz/oz/2026/12/18/ai-in-central-asia/"],
            ["«Bir million o'zbek dasturchilari» — Vikipediya", "https://uz.wikipedia.org/wiki/Bir_million_o%E2%80%98zbek_dasturchilari"],
            ["aileaders.uz — bepul AI va IT kurslari", "https://aileaders.uz"],
        ],
    },
]
