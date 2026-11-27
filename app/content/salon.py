"""Go'zallik saloni ishi: gigiyena, manikyur, makiyaj va soch turmagi.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida: manikyur jihozlari, makiyaj (3 dars)
va soch turmagi (3 dars). Dezinfeksiya, klassik manikyur va gel-lak darslari rus tilida.

Gigiyena va xavfsizlik qoidalari umumiy qabul qilingan amaliyot asosida yozilgan; salon ochish uchun
rasmiy sanitariya talablari va ruxsatnomalar bo'yicha darsda "mutasaddi idoradan so'rang" deyilgan.
Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "gozallik-saloni",
    "name": "Go'zallik saloni: manikyur, makiyaj, soch turmagi",
    "description": "Gigiyena va sterilizatsiyadan boshlab manikyur, gel-lak, makiyaj va bayram soch turmagigacha.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Gigiyena: dezinfeksiya va sterilizatsiya",
        "level": "boshlangich",
        "theory": (
            "Salonda eng muhim narsa — mijozning sog'lig'i. Iflos asbob orqali zamburug' va boshqa yuqumli kasalliklar o'tishi mumkin.\n\n"
            "Asboblarga ishlov berish bosqichlari:\n"
            "1. Dezinfeksiya — ishlatilgan asbob darhol dezinfeksiya eritmasiga solinadi (konsentrat yorliqdagi nisbatda suyultiriladi, "
            "ushlab turish vaqti yorliqda).\n"
            "2. Tozalash — yuvish va quritish.\n"
            "3. Sterilizatsiya — metall asboblar sterilizatorda (masalan, quruq issiqlik shkafi yoki avtoklav) ishlov beriladi.\n"
            "4. Saqlash — steril asbob yopiq paketda, mijoz oldida ochiladi.\n\n"
            "Qoidalar:\n"
            "• Egov (pilka), baf va apelsin tayoqchalari — bir martalik yoki faqat bitta mijoz uchun.\n"
            "• Har mijozdan oldin qo'lni yuving, bir martalik qo'lqop kiying.\n"
            "• Teri yoki tirnoqda yallig'lanish, zamburug' belgilari bo'lsa — xizmat ko'rsatmang, shifokorga yuboring."
        ),
        "task": "Asboblarga ishlov berishning 4 bosqichini daftarga yozing. Uyingizda yoki salonda qanday dezinfeksiya va "
                "sterilizatsiya vositalari borligini aniqlang, narxlarini yozing.",
        "video": {"id": "PsYsZ3SosBc", "lang": "ru",
                  "title": "Обработка инструментов для маникюра — ВСЕ Этапы Дезинфекции",
                  "channel": "ПРОФСАЛОН БАЙ",
                  "why": "Asboblarga ishlov berishning barcha bosqichlarini ko'rsatadi. Kanal do'kon — mahsulot reklamasi bo'lishi mumkin."},
        "quiz": [
            ("Ishlatilgan asbob birinchi navbatda nima qilinadi?", ["Dezinfeksiya eritmasiga solinadi", "Darhol keyingi mijozga ishlatiladi"], 0),
            ("Egov (pilka) qanday ishlatiladi?", ["Bir martalik yoki faqat bitta mijoz uchun", "Hamma mijozlarga"], 0),
            ("Tirnoqda zamburug' belgisi bo'lsa nima qilinadi?", ["Xizmat ko'rsatilmaydi, shifokorga yuboriladi", "Ustidan lak surtiladi"], 0),
        ],
    },
    {
        "title": "Manikyur ustasi uchun kerakli jihozlar",
        "level": "boshlangich",
        "theory": (
            "Boshlang'ich manikyur jihozlari:\n"
            "• Qaychi va kusachka (kutikula uchun), pusher (kutikulani surish uchun).\n"
            "• Egovlar (turli qattiqlikda), baf.\n"
            "• Dezinfeksiya va sterilizatsiya vositalari.\n"
            "• Gel-lak uchun: UV/LED lampa, baza, rang, top, yog'sizlantiruvchi.\n"
            "• Yorug' lampa, qulay stol va stul, sochiq va bir martalik salfetkalar.\n\n"
            "Hammasini birdan qimmatiga olishga shoshilmang: avval asosiy asboblarni sifatlisidan oling, "
            "keyin ish ko'paygach to'ldirib boring."
        ),
        "task": "Boshlang'ich jihozlar ro'yxatini tuzing va 2 ta do'kondan narxlarni solishtiring. Jami summani hisoblang.",
        "video": {"id": "szYms2H9mj8", "lang": "uz-latn",
                  "title": "Boshlang'ich manikyur ustasi uchun kerakli jihozlar | Manikyur kursi [1-DARS]",
                  "channel": "Qizlar akademiyasi",
                  "why": "O'zbek tilida manikyur kursining 1-darsi: jihozlar va dezinfeksiya."},
        "quiz": [
            ("Gel-lak qotishi uchun nima kerak?", ["UV/LED lampa", "Fen"], 0),
            ("Kutikulani surish uchun qaysi asbob?", ["Pusher", "Qaychi"], 0),
            ("Jihozlarni qanday olgan ma'qul?", ["Avval asosiylarni sifatlisidan, keyin to'ldirib", "Hammasini birdan eng qimmatidan"], 0),
        ],
    },
    {
        "title": "Klassik (kesuvchi) manikyur",
        "level": "boshlangich",
        "theory": (
            "Klassik manikyur tartibi:\n"
            "1. Qo'llarni dezinfeksiya qilish.\n"
            "2. Tirnoqqa egov bilan shakl berish (bir yo'nalishda egovlash tirnoqni qatlamlanishdan saqlaydi).\n"
            "3. Qo'lni iliq vannachada yumshatish.\n"
            "4. Kutikulani pusher bilan ehtiyotkorlik bilan surish.\n"
            "5. Faqat ortiqcha, o'lik terini kusachka bilan olib tashlash.\n"
            "6. Yog' yoki krem surtish.\n\n"
            "XAVFSIZLIK: tirik terini kesmang — qon chiqishi va infeksiya xavfi bor. Kesib olsangiz, darhol antiseptik bilan ishlov bering. "
            "Avval o'zingiz va oila a'zolaringizda ko'p mashq qiling."
        ),
        "task": "O'zingizga yoki oila a'zoingizga klassik manikyur qiling (steril asboblar bilan). Qaysi bosqich qiyin bo'lganini yozing.",
        "video": {"id": "e0gF4APaqaY", "lang": "ru",
                  "title": "Классический обрезной маникюр для начинающих от Markschool",
                  "channel": "MARK school",
                  "why": "Klassik manikyurni boshlovchilar uchun, kutikulani xavfsiz olib tashlash bilan ko'rsatadi."},
        "quiz": [
            ("Kusachka bilan nima olib tashlanadi?", ["Faqat ortiqcha, o'lik teri", "Tirik teri ham"], 0),
            ("Tasodifan kesib olsangiz nima qilasiz?", ["Darhol antiseptik bilan ishlov beraman", "Hech narsa"], 0),
            ("Egovlash qanday qilinadi?", ["Bir yo'nalishda", "Har tomonga tez-tez"], 0),
        ],
    },
    {
        "title": "Gel-lak qoplash",
        "level": "boshlangich",
        "theory": (
            "Gel-lak tartibi:\n"
            "1. Tirnoq yuzasini baf bilan yengil ishlov berish va yog'sizlantirish.\n"
            "2. Baza → lampada qotirish.\n"
            "3. Rang (1–2 yupqa qatlam) → har biri lampada.\n"
            "4. Top → lampada, keyin yopishqoq qatlamni olib tashlash (kerak bo'lsa).\n\n"
            "Muhim:\n"
            "• Qatlamlar yupqa bo'lsin va kutikula hamda teriga tegmasin. Qotmagan gel teriga qayta-qayta tegsa, allergiya paydo bo'lishi mumkin — "
            "teriga tekkanini darhol arting.\n"
            "• Lampada qotish vaqti mahsulot yorlig'ida yoziladi.\n"
            "• Gel-lakni egov bilan qo'pol qirib olmang — tirnoq yupqalashadi. Maxsus eritma yoki ehtiyotkor usulda olinadi."
        ),
        "task": "Mashq uchun sun'iy tirnoqlarda (tips) yoki o'zingizda gel-lak qoplang. 5 kundan keyin ko'chgan joylar bor-yo'qligini tekshirib, sababini yozing.",
        "video": {"id": "KkewbMWQ994", "lang": "ru",
                  "title": "ГЕЛЬ-ЛАК ПОШАГОВО В ДОМАШНИХ УСЛОВИЯХ ДЛЯ НАЧИНАЮЩИХ",
                  "channel": "Veronika Trony",
                  "why": "Gel-lakni boshlovchilar uchun bosqichma-bosqich ko'rsatadi."},
        "quiz": [
            ("Gel-lakning birinchi qatlami qaysi?", ["Baza", "Top"], 0),
            ("Qotmagan gel teriga tegsa nima qilinadi?", ["Darhol artiladi", "Lampada qotiriladi"], 0),
            ("Qatlamlar qanday bo'lishi kerak?", ["Yupqa", "Iloji boricha qalin"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA: MAKIYAJ
    {
        "title": "Makiyaj asoslari: noldan",
        "level": "orta",
        "theory": (
            "Makiyaj tartibi odatda: teri parvarishi → ton → korrektor → qosh → ko'z → yonoq (rumyana) → lab.\n\n"
            "GIGIYENA:\n"
            "• Mijozga tushni (tush), lab bo'yog'ini to'g'ridan-to'g'ri qo'llamang — bir martalik aplikator yoki shpatel ishlating.\n"
            "• Cho'tkalarni har mijozdan keyin tozalang.\n"
            "• Muddati o'tgan kosmetikani ishlatmang.\n"
            "• Allergiya yoki terida toshma bo'lsa — so'rang va ehtiyot bo'ling.\n\n"
            "Teri turi (quruq, yog'li, aralash) va teri rangiga mos mahsulot tanlash — chiroyli natijaning asosi."
        ),
        "task": "Makiyaj bosqichlarini daftarga yozing. O'zingizdagi kosmetikani ko'rib chiqing: muddati o'tganlarini ajrating.",
        "video": {"id": "Y5l83GGtATI", "lang": "uz-latn",
                  "title": "Yangi boshlaganlar uchun makiyaj malumotlari 0 dan makiyaj qilish",
                  "channel": "Mamura Makeup UZ",
                  "why": "O'zbek tilida makiyajni noldan boshlaydiganlar uchun asosiy ma'lumotlar."},
        "quiz": [
            ("Makiyaj qaysi bosqichdan boshlanadi?", ["Teri parvarishi", "Lab bo'yog'i"], 0),
            ("Mijozga tushni qanday qo'llaymiz?", ["Bir martalik aplikator bilan", "O'z cho'tkasi bilan, to'g'ridan-to'g'ri"], 0),
            ("Cho'tkalarni qachon tozalaymiz?", ["Har mijozdan keyin", "Oyda bir marta"], 0),
        ],
    },
    {
        "title": "Ton surish texnikasi",
        "level": "orta",
        "theory": (
            "Ton — makiyajning poydevori.\n\n"
            "• Ton rangini jag' chizig'ida sinab ko'ring — yuz va bo'yin rangi bir xil bo'lishi kerak.\n"
            "• Oz miqdordan boshlang, kerak bo'lsa qatlam qo'shing.\n"
            "• Nam spong (beauty blender) yoki cho'tka bilan surting, chegaralarini yaxshilab yoying.\n"
            "• Yog'li teri uchun mat, quruq teri uchun namlantiruvchi ton.\n"
            "• Kunduzgi yorug'likda tekshiring: «niqob» effekti bo'lmasin."
        ),
        "task": "2 xil usulda (spong va cho'tka) ton surib, kunduzgi yorug'likda rasmga oling va natijani solishtiring.",
        "video": {"id": "AAbQdUSzt0M", "lang": "uz-latn",
                  "title": "Yangi boshlaganlar uchun 0 dan TEN surish texnikasi",
                  "channel": "Mamura Makeup UZ",
                  "why": "O'zbek tilida ton surishni noldan o'rgatadi."},
        "quiz": [
            ("Ton rangini qayerda sinab ko'ramiz?", ["Jag' chizig'ida", "Qo'l kaftida"], 0),
            ("Tonni qancha miqdordan boshlaymiz?", ["Oz miqdordan", "Ko'p miqdordan"], 0),
            ("Natijani qanday yorug'likda tekshiramiz?", ["Kunduzgi yorug'likda", "Qorong'ida"], 0),
        ],
    },
    {
        "title": "Kunduzgi makiyaj",
        "level": "orta",
        "theory": (
            "Kunduzgi makiyaj — tabiiy, yengil va tez.\n\n"
            "• Yengil ton yoki faqat korrektor.\n"
            "• Qoshlarni tabiiy shaklda tarash va bo'shliqlarni to'ldirish.\n"
            "• Ko'zga — neytral (jigarrang, bej) soyalar, ozgina tush.\n"
            "• Tabiiy rangdagi rumyana va lab bo'yog'i.\n\n"
            "Mijoz bilan avval gaplashing: qanday tadbirga, qanday ko'rinish istaydi. Rasmlar (referens) so'rang."
        ),
        "task": "Bitta modelga (oila a'zosi yoki do'st) kunduzgi makiyaj qiling. «Oldin» va «keyin» rasmlarini oling (rozilik bilan).",
        "video": {"id": "6uPZhd3nBdg", "lang": "uz-latn",
                  "title": "Kunduzgi makiyaj, makeup tutorial, makiyaj qilish sirlari",
                  "channel": "Yulduz Rajabova",
                  "why": "O'zbek tilida kunduzgi makiyajni to'liq ko'rsatadi."},
        "quiz": [
            ("Kunduzgi makiyajda ko'z uchun qanday soyalar?", ["Neytral (jigarrang, bej)", "Yorqin yaltiroq"], 0),
            ("Ishdan oldin mijozdan nima so'raladi?", ["Qanday ko'rinish istashi va referens rasm", "Hech narsa"], 0),
            ("Mijoz rasmini olish uchun nima kerak?", ["Uning roziligi", "Hech narsa"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI: SOCH
    {
        "title": "Soch ukladkasi: plyoyka bilan",
        "level": "yuqori",
        "theory": (
            "Issiq asboblar (plyoyka, dazmol, fen) bilan ishlash:\n"
            "• Sochga avval issiqdan himoya vositasi surting.\n"
            "• Soch quruq bo'lsin — nam sochni plyoyka bilan bosish sochni kuydiradi.\n"
            "• Sochni bo'laklarga bo'lib, pastdan yuqoriga qarab ishlang.\n"
            "• Harorat soch turiga mos bo'lsin: ingichka va bo'yalgan soch uchun pastroq.\n\n"
            "XAVFSIZLIK: issiq asbobni mijoz terisi, qulog'i va bo'yniga yaqin ehtiyotkorlik bilan ushlang; "
            "ishlatmaganda maxsus tagga qo'ying va tokdan uzing."
        ),
        "task": "Bitta modelga plyoyka bilan oddiy ukladka qiling. Ishga ketgan vaqtni yozing.",
        "video": {"id": "ZIg3wei1guA", "lang": "uz-latn",
                  "title": "SOCHNI UKLADKA QILISH / TEZ SOCH TURMAGI / Укладка волос на плойку",
                  "channel": "DUGONA",
                  "why": "O'zbek tilida plyoyka bilan tez ukladkani ko'rsatadi."},
        "quiz": [
            ("Issiq asbobdan oldin sochga nima surtiladi?", ["Issiqdan himoya vositasi", "Suv"], 0),
            ("Nam sochni plyoyka bilan bosish mumkinmi?", ["Ha", "Yo'q, soch kuyadi"], 1),
            ("Ingichka soch uchun harorat qanday?", ["Pastroq", "Eng yuqori"], 0),
        ],
    },
    {
        "title": "Lokon (jingalak) qilish",
        "level": "yuqori",
        "theory": (
            "Lokon turlari: katta to'lqin, mayda jingalak, «Gollivud to'lqini».\n\n"
            "• Plyoyka diametri lokon kattaligini belgilaydi: katta diametr — katta to'lqin.\n"
            "• Bo'lak qanchalik ingichka bo'lsa, lokon shuncha aniq va uzoq turadi.\n"
            "• Issiq lokonni sovuguncha qo'l tekkizmang yoki qisqich bilan ushlab turing — shakli uzoqroq saqlanadi.\n"
            "• Oxirida barmoqlar bilan yengil taqsimlab, lak sepiladi."
        ),
        "task": "2 xil diametrda (agar bo'lsa) lokon qilib, natijalarni solishtiring. 4 soatdan keyin lokon qanchalik saqlanganini tekshiring.",
        "video": {"id": "4PXDCXjGGg4", "lang": "uz-latn",
                  "title": "Lokon qilish, sochni jingalak qilish, sochni ukladka qilish",
                  "channel": "Yulduz Rajabova",
                  "why": "O'zbek tilida lokon qilishni ko'rsatadi."},
        "quiz": [
            ("Lokon kattaligini nima belgilaydi?", ["Plyoyka diametri", "Soch rangi"], 0),
            ("Lokon uzoq turishi uchun nima qilinadi?", ["Sovuguncha tegmaslik yoki qisqich bilan ushlash", "Darhol taraymiz"], 0),
            ("Ingichka bo'lak qanday lokon beradi?", ["Aniqroq va uzoq turadigan", "Tez yoziladigan"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: bayram turmagi va mijoz bilan ishlash",
        "level": "yuqori",
        "theory": (
            "To'y va bayramlar uchun turmak — eng ko'p so'raladigan xizmat.\n\n"
            "Mijoz bilan ishlash:\n"
            "• Oldindan maslahat: referens rasm, soch uzunligi va qalinligi, liboslar, tadbir vaqti.\n"
            "• Sinov (probnik) turmagi — muhim tadbirlardan oldin tavsiya etiladi.\n"
            "• Vaqtni to'g'ri hisoblang: kelin turmagi va makiyaji bir necha soat oladi.\n"
            "• Portfolio: har bir ishni (rozilik bilan) rasmga oling.\n\n"
            "Rasmiy tomoni: salon ochish yoki uyda mijoz qabul qilish uchun ro'yxatdan o'tish, sanitariya talablari va "
            "ruxsatnomalar bo'lishi mumkin. Aniq qoidalarni mahalla faoli, soliq yoki sanitariya idorasidan so'rang.\n\n"
            "Narx: material, asboblar eskirishi, sterilizatsiya, yo'l va vaqtingizni /kalkulyator bo'limida hisoblang."
        ),
        "task": "Bitta modelga bayram turmagi qiling. Xizmatlaringiz narxnomasini (manikyur, makiyaj, turmak) tuzing va "
                "Buyurtmalar doskasida taklif qilish uchun 3 ta portfolio rasmini tayyorlang.",
        "video": {"id": "dckOF8JW3_g", "lang": "uz-latn",
                  "title": "To'y va Bazmlar uchun uy sharoitida Oson va maftunkor soch turmagi.",
                  "channel": "Asalya braids",
                  "why": "O'zbek tilida to'y va bazmlar uchun turmakni ko'rsatadi."},
        "quiz": [
            ("Muhim tadbirdan oldin nima tavsiya etiladi?", ["Sinov (probnik) turmagi", "Hech narsa"], 0),
            ("Portfolio uchun mijoz rasmini olishda nima kerak?", ["Uning roziligi", "Hech narsa"], 0),
            ("Salon ochish qoidalarini kimdan so'raysiz?", ["Mutasaddi idoralardan", "Hech kimdan"], 0),
        ],
    },
]
