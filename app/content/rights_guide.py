"""Huquq va yordam: xotin-qizlar huquqlari, davlat yordamlari va ishonch telefonlari.

Har bir maqola 2026-11-26 da ochiq manbalar asosida tayyorlandi va manbasi ko'rsatilgan.
Aniq summalar tez-tez o'zgaradi — ular o'rniga rasmiy sahifaga yo'naltiriladi.
Bu yuridik maslahat emas; admin maqolalarni /mahalla/admin/huquq sahifasida tahrirlay oladi.
"""
from datetime import date

CHECKED = date(2026, 11, 26)

HOTLINES = [
    ("1146", "Xotin-qizlar ishonch telefoni",
     "Zo'ravonlik yoki huquqi buzilgan ayollar va guvohlar uchun: ijtimoiy, psixologik, huquqiy maslahat."),
    ("102", "Politsiya (ichki ishlar)", "Zo'ravonlik sodir bo'layotgan yoki xavf bo'lganda darhol qo'ng'iroq qiling."),
    ("112", "Favqulodda yagona xizmat", "Har qanday favqulodda holatda."),
    ("103", "Tez tibbiy yordam", "Tan jarohati yoki sog'liq uchun xavfli holatda."),
]

ARTICLES = [
    {
        "slug": "zoravonlikdan-himoya-himoya-orderi",
        "category": "himoya",
        "title": "Zo'ravonlikdan himoya: himoya orderi",
        "summary": "Tazyiq yoki zo'ravonlikka uchragan ayolga davlat himoyasi beriladi. Himoya orderi nima, kim beradi va qancha muddatga?",
        "body": (
            "O'zbekistonda «Xotin-qizlarni tazyiq va zo'ravonlikdan himoya qilish to'g'risida»gi Qonun (O'RQ-561, 2019-yil 2-sentyabr) amal qiladi.\n\n"
            "Himoya orderi — jabrlanuvchiga davlat himoyasini beradigan hujjat. U zo'ravonlik qilgan shaxsga nisbatan cheklovlarni ham belgilaydi.\n\n"
            "• Orderni ichki ishlar organining mansabdor shaxsi (profilaktika inspektori) beradi.\n"
            "• Zo'ravonlik yoki uning xavfi aniqlangandan keyin 24 soat ichida beriladi.\n"
            "• Muddati — 30 kungacha. Xavf saqlanib qolsa, jabrlanuvchining arizasi bilan sud uni 1 yilgacha uzaytirishi mumkin.\n"
            "• Order jabrlanuvchiga beriladi, nusxasi zo'ravonlik qilgan shaxsga topshiriladi.\n"
            "• 18 yoshga to'lmaganlar uchun order qonuniy vakiliga yoki vasiylik organiga beriladi.\n\n"
            "Jabrlanuvchi bepul huquqiy, ijtimoiy, psixologik va tibbiy yordam olishga haqli. Zo'ravonlik haqida xabar bergan guvohning ma'lumotlari sir saqlanadi.\n\n"
            "Darhol qo'ng'iroq qiling: 102 yoki 112. Maslahat uchun: 1146."
        ),
        "source_name": "Qonun matni — lex.uz (O'RQ-561)",
        "source_url": "https://lex.uz/acts/-4494709",
        "extra_sources": [
            ["Gazeta.uz: qonunga o'zgartirishlar tafsiloti (2023)", "https://www.gazeta.uz/oz/2023/04/12/violence/"],
            ["Gazeta.uz: zo'ravonlikdan jabrlanganlar qayerga murojaat qiladi (2024)", "https://www.gazeta.uz/oz/2024/06/26/against-violence/"],
        ],
    },
    {
        "slug": "qayerga-murojaat-qilish",
        "category": "murojaat",
        "title": "Muammo bo'lsa, qayerga murojaat qilish kerak?",
        "summary": "Zo'ravonlik, huquq buzilishi, ijtimoiy yordam yoki maslahat kerak bo'lganda — qadamma-qadam yo'riqnoma.",
        "body": (
            "Xavf bo'lsa — birinchi navbatda xavfsiz joyga o'ting va 102 yoki 112 ga qo'ng'iroq qiling.\n\n"
            "Boshqa holatlarda:\n\n"
            "• 1146 — xotin-qizlar ishonch telefoni: ijtimoiy, psixologik va huquqiy maslahat.\n"
            "• Mahallangizdagi xotin-qizlar faoli — ijtimoiy yordam, kurslar, ish va kredit dasturlari bo'yicha yo'l ko'rsatadi (Women UZ'dagi «Mahalla» bo'limi orqali yozishingiz mumkin).\n"
            "• «Inson» ijtimoiy xizmatlar markazlari va ijtimoiy xodimlar — zo'ravonlikdan jabrlanganlarga yordamni muvofiqlashtiradi.\n"
            "• Ichki ishlar organi (profilaktika inspektori) — himoya orderi.\n"
            "• Sud — vaqtincha himoya choralari, aliment, mulk masalalari.\n"
            "• my.gov.uz — ko'plab davlat xizmatlariga onlayn ariza (masalan, bolalar nafaqasi).\n\n"
            "Murojaat qilganingizda sana, vaqt va kim bilan gaplashganingizni yozib qo'ying — keyin kerak bo'lishi mumkin."
        ),
        "source_name": "Ombudsman: jabrlanganlar qayerga murojaat qilishi kerak",
        "source_url": "https://ombudsman.uz/oz/docs/tazyiq-va-zoravonlikdan-jabrlangan-shaxslar-qayerga-murojaat-qilishlari-kerak-2",
        "extra_sources": [
            ["Gazeta.uz (2024)", "https://www.gazeta.uz/oz/2024/06/26/against-violence/"],
            ["Nemolchi.uz: ishonch telefonlari", "https://nemolchi.uz/uz/ishonch-telefonlari/"],
        ],
    },
    {
        "slug": "homiladorlik-va-tugish-tatili",
        "category": "mehnat",
        "title": "Homiladorlik, tug'ish va bola parvarishi ta'tili",
        "summary": "Ishlaydigan ayolning homiladorlik va tug'ish ta'tili 126 kun. Bola parvarishi ta'tili va ish joyi saqlanishi haqida.",
        "body": (
            "Homiladorlik va tug'ish ta'tili — 126 kalendar kun: tug'ruqqacha 70 kun va tug'ruqdan keyin 56 kun. "
            "Tug'ruq og'ir kechsa yoki egizak tug'ilsa, tug'ruqdan keyingi qismi 70 kungacha uzayadi.\n\n"
            "• Mehnatga layoqatsizlik varaqasi homiladorlikning 30-haftasidan beriladi.\n"
            "• Shundan keyin bola 2 yoshga to'lgunga qadar bola parvarishi ta'tili olish mumkin — bu davrda Vazirlar Mahkamasi belgilagan tartibda nafaqa to'lanadi.\n"
            "• Xohishingizga ko'ra bola 3 yoshga to'lgunga qadar ish haqi saqlanmaydigan qo'shimcha ta'til ham beriladi.\n"
            "• Ta'til davrida ish joyingiz va lavozimingiz saqlanadi. Bunday ta'tillarning jami 6 yilgacha qismi mehnat stajiga qo'shiladi.\n\n"
            "Nafaqa miqdori va hisoblash tartibi o'zgarib turadi — buxgalteriya yoki rasmiy manbadan aniqlang."
        ),
        "source_name": "Gender madad (Adliya vazirligi): homiladorlik va tug'ish ta'tili",
        "source_url": "https://gendermadad.uz/oz/document/2447",
        "extra_sources": [
            ["Huquqburch.uz: savol-javoblar", "https://huquqburch.uz/homiladorlik-va-tugish-tatillari-yuzasidan-muhim-savollarga-javoblar/"],
        ],
    },
    {
        "slug": "aliment",
        "category": "oila",
        "title": "Aliment: bolalar uchun ta'minot",
        "summary": "Ota-ona voyaga yetmagan bolalarini ta'minlashi shart. Kelishuv bo'lmasa, sud alimentni daromadning ulushi sifatida belgilaydi.",
        "body": (
            "Oila kodeksining 99-moddasiga ko'ra, ota-ona o'rtasida kelishuv bo'lmasa, sud alimentni oylik ish haqi va boshqa daromaddan undiradi:\n\n"
            "• 1 bola uchun — daromadning 1/4 qismi;\n"
            "• 2 bola uchun — 1/3 qismi;\n"
            "• 3 va undan ortiq bola uchun — 1/2 qismi.\n\n"
            "Har bir bola uchun aliment eng kam ish haqining 26,5 foizidan kam bo'lmasligi kerak (eng kam ish haqi o'zgarsa, bu summa ham o'zgaradi).\n\n"
            "Sud taraflarning ahvolini hisobga olib, ulushni ko'paytirishi yoki kamaytirishi, kerak bo'lsa alimentni har oy to'lanadigan qat'iy summada belgilashi mumkin.\n\n"
            "Ariza sudga beriladi. Hisoblash uchun rasmiy kalkulyatordan foydalanishingiz mumkin."
        ),
        "source_name": "Gov.uz: ota-onaning bolalariga ta'minot berish majburiyati",
        "source_url": "https://gov.uz/oz/advice/633/document/2668",
        "extra_sources": [
            ["Lex.uz: rasmiy tushuntirish", "https://lex.uz/uz/explanation/447"],
            ["Advice.uz: aliment kalkulyatori", "https://advice.uz/oz/document/3750"],
        ],
    },
    {
        "slug": "bolalar-nafaqasi-va-moddiy-yordam",
        "category": "ijtimoiy",
        "title": "Bolalar nafaqasi va moddiy yordam (kam ta'minlangan oilalar)",
        "summary": "Kam ta'minlangan oilalarga bolalar nafaqasi va moddiy yordam «Ijtimoiy himoya yagona reyestri» orqali tayinlanadi.",
        "body": (
            "2026-yildan nafaqa tayinlash tartibi Vazirlar Mahkamasining 2026-yil 29-yanvardagi 35-son qarori bilan belgilangan va «Ijtimoiy himoya yagona reyestri» orqali ishlaydi.\n\n"
            "• Ariza yashash joyingizdagi mahalla fuqarolar yig'iniga (MFY) yoki onlayn my.gov.uz orqali beriladi. Xizmat bepul.\n"
            "• Nafaqa olmoqchi bo'lgan oydan oldingi oyning 16-sanasigacha ariza topshiring — kechiksa, keyingi oyda ko'rib chiqiladi.\n"
            "• Oilani kam ta'minlangan deb e'tirof etish va nafaqa tayinlash qarori avtomatlashtirilgan tizimda chiqadi.\n\n"
            "Nafaqa miqdori va bolalar yoshi bo'yicha shartlar o'zgarib turadi — my.gov.uz dagi xizmat sahifasidan yoki MFY dan aniqlang."
        ),
        "source_name": "Gov.uz: kam ta'minlangan oilalarga nafaqalar va moddiy yordam",
        "source_url": "https://gov.uz/oz/advice/720/document/1888",
        "extra_sources": [
            ["Daryo.uz: yangi tartib (2026-yil fevral)", "https://daryo.uz/2026/02/03/ozbekistonda-bolalar-nafaqasi-va-moddiy-yordam-tayinlash-tartibi-belgilandi/"],
        ],
    },
    {
        "slug": "ayollar-tadbirkorligi-kreditlar",
        "category": "tadbirkorlik",
        "title": "Ayollar tadbirkorligi uchun imtiyozli kreditlar",
        "summary": "Davlat xotin-qizlar biznesini imtiyozli kreditlar bilan qo'llab-quvvatlaydi. Qayerga murojaat qilish va nimalarni so'rash kerak.",
        "body": (
            "Xotin-qizlar tadbirkorligini qo'llab-quvvatlash uchun maxsus kredit dasturlari mavjud.\n\n"
            "• 2026–2027-yillarda «Hamroh» xotin-qizlar tadbirkorligini qo'llab-quvvatlash kompaniyasi orqali 6 000 ta ayol loyihasini moliyalashtirish uchun 2 trillion so'm ajratilishi e'lon qilingan.\n"
            "• Kreditlar Xalq banki va Mikrokreditbank orqali, oilaviy tadbirkorlik dasturlari mexanizmida beriladi.\n"
            "• Arizalar oilakredit.uz platformasida onlayn topshiriladi.\n"
            "• 2025-yildan ijobiy kredit tarixiga ega ayollarga 100 mln so'mgacha garovsiz kredit berilishi e'lon qilingan.\n\n"
            "Foiz stavkasi, eng ko'p summa, imtiyozli davr va talab qilinadigan hujjatlar o'zgarib turadi — bankdan yoki oilakredit.uz dan aniqlang. "
            "Kredit olishdan oldin oylik to'lovni Women UZ «Kalkulyator»ida daromadingiz bilan solishtirib ko'ring."
        ),
        "source_name": "Gazeta.uz: xotin-qizlar loyihalari uchun imtiyozli kredit (2025-yil dekabr)",
        "source_url": "https://www.gazeta.uz/oz/2025/12/04/women-entrepreneurship/",
        "extra_sources": [
            ["Spot.uz: garovsiz kreditlar (2025)", "https://www.spot.uz/oz/2025/03/17/business-women"],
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
]
