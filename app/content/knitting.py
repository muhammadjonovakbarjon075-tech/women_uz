"""To'quvchilik: spitsa va kryuchok bilan to'qish - petlya terishdan o'yinchoqgacha.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida: aylana to'qish, kryuchokda gul
va amigurumi o'yinchoq. Asosiy petlyalar bo'yicha darslar rus tilida.
Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "toquvchilik",
    "name": "To'quvchilik (spitsa va kryuchok)",
    "description": "Ip va spitsa tanlashdan boshlab sharf, shapka, paypoq, kryuchokda gul va o'yinchoq to'qishgacha.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH (spitsa)
    {
        "title": "Ip va spitsa tanlash, petlya terish",
        "level": "boshlangich",
        "theory": (
            "Kerakli narsalar: ip (kalava), spitsa, qaychi, keng ko'zli igna.\n\n"
            "Ip tanlash:\n"
            "• Boshlovchiga o'rtacha qalinlikdagi, silliq, och rangli ip qulay — petlyalar yaxshi ko'rinadi.\n"
            "• Juda tukli yoki juda ingichka ip boshida qiyin.\n"
            "• Ip yorlig'ida tavsiya etilgan spitsa raqami yoziladi (masalan, 4–5 mm) — shunga qarab spitsa oling.\n\n"
            "Petlya terish — to'qishning birinchi qadami. Petlyalarni juda qattiq tortmang: keyin to'qish qiyin bo'ladi."
        ),
        "task": "Ip va mos spitsa tanlang (yorliqqa qarab). 20 ta petlya terib, yechib, qayta tering — 5 marta takrorlang.",
        "video": {"id": "J7IVozckJCo", "lang": "ru",
                  "title": "1) Как набрать петли на спицы. ВЯЗАНИЕ СПИЦАМИ ДЛЯ НАЧИНАЮЩИХ.",
                  "channel": "Школа Вязания Светланы Коломиец",
                  "why": "To'qish maktabining 1-darsi: petlya terishni sekin va aniq ko'rsatadi."},
        "quiz": [
            ("Boshlovchiga qanday ip qulay?", ["O'rtacha qalinlikdagi, silliq, och rangli", "Juda tukli, qora"], 0),
            ("Spitsa raqamini qayerdan bilamiz?", ["Ip yorlig'idan", "Taxminan"], 0),
            ("Petlyalarni qattiq tortsa nima bo'ladi?", ["To'qish qiyin bo'ladi", "Yaxshiroq bo'ladi"], 0),
        ],
    },
    {
        "title": "Yuz va teskari petlyalar",
        "level": "boshlangich",
        "theory": (
            "To'qishning hammasi ikki petlyadan iborat: yuz (litsevoy) va teskari (iznanochniy).\n\n"
            "• Faqat yuz petlyalar bilan har qatorni to'qisangiz — «platok» to'qimasi chiqadi (ikki tomoni bir xil, qavariq).\n"
            "• Bir qator yuz, bir qator teskari — «chulki» (litsevaya glad) to'qimasi: bir tomoni silliq.\n"
            "• Petlyalarni sanab boring: qator oxirida son o'zgarmagan bo'lishi kerak.\n"
            "• Petlya tushib qolsa, kryuchok bilan ko'tarib olinadi — vahima qilmang."
        ),
        "task": "20 petlyali kichik namuna to'qing: 10 qator faqat yuz petlya, keyin 10 qator chulki to'qimasi. Farqini rasmga oling.",
        "video": {"id": "awc6mZ4X3Zw", "lang": "ru",
                  "title": "Урок 1. Лицевые петли. Изнаночные петли. Вязание для начинающих.",
                  "channel": "Модное и стильное вязание с Мариной",
                  "why": "Yuz va teskari petlyalarni boshlovchilar uchun tushuntiradi."},
        "quiz": [
            ("Har qator faqat yuz petlya bo'lsa qanday to'qima chiqadi?", ["Platok to'qimasi", "Chulki to'qimasi"], 0),
            ("Qator oxirida petlyalar soni qanday bo'lishi kerak?", ["O'zgarmagan", "Ko'paygan"], 0),
            ("Tushib qolgan petlyani nima bilan ko'taramiz?", ["Kryuchok bilan", "Qaychi bilan"], 0),
        ],
    },
    {
        "title": "Klassik usulda petlyalar va rezinka",
        "level": "boshlangich",
        "theory": (
            "Petlyani to'qishning bir necha usuli bor; klassik usul bilan to'qilgan buyum tekis chiqadi.\n\n"
            "Rezinka — yuz va teskari petlyalarni almashtirib to'qish:\n"
            "• 1×1 rezinka: bitta yuz, bitta teskari.\n"
            "• 2×2 rezinka: ikkita yuz, ikkita teskari.\n"
            "Rezinka cho'ziladi — shuning uchun yeng uchi, shapka cheti va yoqa uchun ishlatiladi.\n\n"
            "Zichlik (plotnost): har kim har xil qattiqlikda to'qiydi. Katta buyumdan oldin 10×10 sm namuna to'qib, "
            "unda nechta petlya va qator borligini sanang."
        ),
        "task": "1×1 va 2×2 rezinkadan 10 qatordan namuna to'qing. 10×10 sm da nechta petlya borligini sanab, daftarga yozing.",
        "video": {"id": "RfjyD7rvQ8M", "lang": "ru",
                  "title": "Урок №2. Лицевые и изнаночные петли классическим способом.",
                  "channel": "Оксана Handmade. Вязание.",
                  "why": "Klassik usuldagi petlyalarni batafsil ko'rsatadi."},
        "quiz": [
            ("1×1 rezinka qanday to'qiladi?", ["Bitta yuz, bitta teskari", "Faqat yuz petlyalar"], 0),
            ("Rezinka qayerda ishlatiladi?", ["Yeng uchi, shapka cheti, yoqa", "Hech qayerda"], 0),
            ("Katta buyumdan oldin nima to'qiladi?", ["10×10 sm namuna", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Birinchi buyum: sharf",
        "level": "boshlangich",
        "theory": (
            "Sharf — eng yaxshi birinchi buyum: shakli oddiy, kamaytirish-ko'paytirish yo'q.\n\n"
            "• Kenglikni tanlang va namunadagi zichlik bo'yicha petlya sonini hisoblang.\n"
            "• Ingliz rezinkasi sharfni qalin, yumshoq va ikki tomondan chiroyli qiladi.\n"
            "• Chetlari tekis chiqishi uchun har qatorning birinchi petlyasini to'qimasdan olib o'tish (kromka) mumkin.\n"
            "• Oxirida petlyalarni yopish va ip uchlarini igna bilan to'qima ichiga yashirish."
        ),
        "task": "Bitta sharf to'qing. Qancha ip ketganini va necha soat vaqt sarflanganini yozing — narx hisoblash uchun kerak.",
        "video": {"id": "wNDANo1ovmI", "lang": "ru",
                  "title": "Мастер-класс шарф английской резинкой. Вязание спицами для начинающих.",
                  "channel": "Екатерина Аракелян, Мир Творчества!",
                  "why": "Boshlovchilar uchun sharfni boshidan oxirigacha ko'rsatadi."},
        "quiz": [
            ("Nega sharf yaxshi birinchi buyum?", ["Shakli oddiy, kamaytirish yo'q", "Eng qimmat"], 0),
            ("Petlya sonini qanday hisoblaymiz?", ["Namunadagi zichlik bo'yicha", "Taxminan"], 0),
            ("Oxirida ip uchlari nima qilinadi?", ["Igna bilan to'qima ichiga yashiriladi", "Kesib tashlanadi"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Aylana to'qish: paypoq",
        "level": "orta",
        "theory": (
            "Aylana to'qish — tikuvsiz buyumlar (paypoq, shapka, qo'lqop) uchun.\n\n"
            "• Petlyalar 4–5 ta paypoq spitsasiga yoki aylana (leskali) spitsaga taqsimlanadi.\n"
            "• Doira yopilganda petlyalar burilib qolmasligiga e'tibor bering.\n"
            "• Aylana to'qishda chulki to'qimasi uchun har doim faqat yuz petlya to'qiladi — chunki ish o'girilmaydi.\n"
            "• Qatorlar boshini marker yoki rangli ip bilan belgilang."
        ),
        "task": "Bolalar paypog'ining (yoki kichik paypoq) bitta juftini to'qing. Qator boshini marker bilan belgilashni unutmang.",
        "video": {"id": "ckKm25DH07o", "lang": "uz-latn",
                  "title": "Aylana to'qishni o'rganamiz. To'quvchilikni 0 dan boshlab o'rganamiz 2-dars.",
                  "channel": "To'quvchilik sirlari",
                  "why": "O'zbek tilida aylana to'qishni bolalar paypog'i misolida o'rgatadi."},
        "quiz": [
            ("Aylana to'qish nima uchun kerak?", ["Tikuvsiz buyumlar uchun", "Faqat sharf uchun"], 0),
            ("Aylana to'qishda chulki to'qimasi qanday olinadi?", ["Har doim yuz petlya bilan", "Bir qator yuz, bir qator teskari"], 0),
            ("Qator boshini nima bilan belgilaymiz?", ["Marker yoki rangli ip", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Shapka: tepasini kamaytirish",
        "level": "orta",
        "theory": (
            "Shapka tepasida petlyalar asta-sekin kamaytiriladi (ubavka).\n\n"
            "• Kamaytirish odatda bir nechta teng «pona»da (klin) qilinadi — petlyalar soni pona soniga bo'linadigan bo'lishi kerak.\n"
            "• Ikki petlyani birga to'qish — eng oddiy kamaytirish.\n"
            "• Oxirida qolgan petlyalar ipga tortib, mahkam bog'lanadi.\n"
            "• Shapka chuqurligi bosh o'lchamiga mos bo'lsin — kalta bo'lsa, tepaga sirg'alib chiqadi."
        ),
        "task": "Bosh aylanangizni o'lchang va zichlik bo'yicha petlya sonini hisoblang (pona soniga bo'linadigan qilib). "
                "Rezinkali shapka to'qing.",
        "video": {"id": "TLhcdHhhrFA", "lang": "ru",
                  "title": "Убавки на макушке шапки резинкой 1Х1 | Мастер-класс",
                  "channel": "Рукотворное",
                  "why": "Shapka tepasini rezinkada kamaytirishni aniq ko'rsatadi."},
        "quiz": [
            ("Petlyalar soni nimaga bo'linadigan bo'lishi kerak?", ["Pona soniga", "10 ga"], 0),
            ("Eng oddiy kamaytirish usuli?", ["Ikki petlyani birga to'qish", "Petlyani tashlab ketish"], 0),
            ("Shapka kalta bo'lsa nima bo'ladi?", ["Tepaga sirg'alib chiqadi", "Hech narsa"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA (kryuchok)
    {
        "title": "Kryuchok: zanjir va nakidsiz ustuncha",
        "level": "orta",
        "theory": (
            "Kryuchok bilan to'qish spitsadan farq qiladi: bir vaqtda faqat bitta faol petlya bo'ladi.\n\n"
            "• Kryuchok raqami ip yorlig'ida yoziladi.\n"
            "• Havo petlyasi (VP) zanjiri — kryuchok to'qimasining boshlanishi.\n"
            "• Nakidsiz ustuncha (SBN) — eng zich va ko'p ishlatiladigan petlya; o'yinchoqlar shu bilan to'qiladi.\n"
            "• Kryuchokni ruchka kabi yoki pichoq kabi ushlash mumkin — qaysi biri qulay bo'lsa."
        ),
        "task": "20 havo petlyali zanjir to'qing va uning ustiga 10 qator nakidsiz ustuncha bilan to'rtburchak namuna to'qing.",
        "video": {"id": "2AaQvMn_xyM", "lang": "ru",
                  "title": "Вязание крючком для начинающих. Урок 1. Набор воздушных петель. Столбики без накида.",
                  "channel": "MANALI",
                  "why": "Kryuchokda birinchi petlyalarni noldan ko'rsatadi."},
        "quiz": [
            ("Kryuchokda bir vaqtda nechta faol petlya bo'ladi?", ["Bitta", "20 ta"], 0),
            ("Kryuchok to'qimasi nima bilan boshlanadi?", ["Havo petlyasi zanjiri bilan", "Rezinka bilan"], 0),
            ("O'yinchoqlar odatda qaysi petlya bilan to'qiladi?", ["Nakidsiz ustuncha", "Uzun ustuncha"], 0),
        ],
    },
    {
        "title": "Sxema o'qish va sirpanchiq halqa",
        "level": "orta",
        "theory": (
            "Ko'p kryuchok buyumlari sxema bo'yicha to'qiladi.\n\n"
            "Asosiy belgilar (rus sxemalarida keng tarqalgan):\n"
            "• VP — havo petlyasi.\n"
            "• SBN — nakidsiz ustuncha.\n"
            "• SSN — nakidli ustuncha.\n"
            "• SS — biriktiruvchi ustuncha.\n\n"
            "Sirpanchiq (amigurumi) halqa — doira shaklidagi buyumlarni markazda teshiksiz boshlash usuli. "
            "Undan gul, salfetka va o'yinchoqlar boshlanadi."
        ),
        "task": "Sirpanchiq halqadan boshlab 6 SBN bilan doira to'qing, keyin har qatorda ko'paytirib 4 qatorli doira yasang.",
        "video": {"id": "EZEsx3BNdc8", "lang": "ru",
                  "title": "Как вязать крючком воздушные петли и столбики без накида. Скользящая петля, чтение по схеме.",
                  "channel": "Вязание крючком. MagicMornings.",
                  "why": "Sirpanchiq halqa va sxema o'qishni tushuntiradi."},
        "quiz": [
            ("SBN nima?", ["Nakidsiz ustuncha", "Havo petlyasi"], 0),
            ("Sirpanchiq halqa nima uchun kerak?", ["Doirani markazda teshiksiz boshlash uchun", "Sharf uchun"], 0),
            ("VP nima?", ["Havo petlyasi", "Rezinka"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "Kryuchokda gul",
        "level": "yuqori",
        "theory": (
            "To'qilgan gullar — broshka, soch bezagi, sumka va kiyim bezagi uchun.\n\n"
            "• Kichik zanjirni halqaga birlashtirib boshlanadi.\n"
            "• Barglar ustunchalarning balandligini o'zgartirib (past — baland — past) hosil qilinadi.\n"
            "• Ingichka paxta ip gulni aniq va chiroyli qiladi.\n"
            "• Broshka uchun orqasiga to'g'nag'ich asosi tikiladi yoki yopishtiriladi."
        ),
        "task": "3 xil rangda 3 ta gul to'qing va bittasidan broshka yasang. Bitta gulga ketgan vaqtni yozing.",
        "video": {"id": "nEokuP7Jmfo", "lang": "uz-latn",
                  "title": "Kryuchokda gul to'qish / вяжем цветок",
                  "channel": "Fazilat_to'qish sirlari",
                  "why": "O'zbek tilida kryuchokda gul to'qishni ko'rsatadi."},
        "quiz": [
            ("Gul qanday boshlanadi?", ["Kichik zanjirni halqaga birlashtirib", "Rezinka bilan"], 0),
            ("Barglar qanday hosil qilinadi?", ["Ustunchalar balandligini o'zgartirib", "Qaychi bilan kesib"], 0),
            ("Broshka uchun nima kerak?", ["To'g'nag'ich asosi", "Zamok"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: amigurumi o'yinchoq va sotish",
        "level": "yuqori",
        "theory": (
            "Amigurumi — kryuchokda zich to'qilgan, ichi to'ldirilgan o'yinchoqlar.\n\n"
            "• Zich to'qish uchun ipdan bir-ikki raqam kichikroq kryuchok olinadi — to'ldiruvchi ko'rinmaydi.\n"
            "• Qismlar (bosh, tana, quloq, qo'l) alohida to'qilib, keyin tikiladi.\n"
            "• To'ldiruvchi: sintepon yoki holofayber.\n\n"
            "BOLALAR XAVFSIZLIGI:\n"
            "• 3 yoshgacha bolalar uchun plastik ko'z, tugma va munchoqlar ishlatmang — yutib yuborish xavfi bor. "
            "Ko'z va burunni ip bilan kashta qiling.\n"
            "• Barcha qismlarni mahkam tiking va tortib tekshiring.\n\n"
            "Sotish: ip, to'ldiruvchi va soatlab mehnatni /kalkulyator bo'limida hisoblang. Parvarish kartochkasi qo'shing (qo'lda, iliq suvda yuvish)."
        ),
        "task": "Bitta ayiqcha (yoki boshqa oddiy amigurumi) to'qing. Ko'zlarini ip bilan kashta qiling. Narxini hisoblab, rasmga oling.",
        "video": {"id": "lRyHTAsWkd4", "lang": "uz-latn",
                  "title": "kryuchokda ayiqcha o'yinchoq to'qish 1-dars bosh, quloq va burun to'qilishi",
                  "channel": "GUL HOBBY",
                  "why": "O'zbek tilida amigurumi ayiqchani bosqichma-bosqich boshlaydi."},
        "quiz": [
            ("Amigurumi uchun kryuchok qanday olinadi?", ["Ipdan biroz kichikroq", "Ipdan ancha katta"], 0),
            ("3 yoshgacha bolalar o'yinchog'iga plastik ko'z qo'yish mumkinmi?", ["Ha", "Yo'q, ip bilan kashta qilinadi"], 1),
            ("Qismlar qanday biriktiriladi?", ["Mahkam tikiladi va tortib tekshiriladi", "Yopishtiriladi"], 0),
        ],
    },
]
