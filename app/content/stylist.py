"""Ayollar stilisti: rang turi, qomat turi, bazaviy va kapsula garderob, mijoz bilan ishlash.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida 1 ta mos video (kiyinish sirlari),
qolganlari rus tilida. Rang turi va qomat turi bo'yicha turli maktablar turlicha tasnif beradi -
darsda bu ochiq aytilgan. Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "stilist",
    "name": "Ayollar stilisti",
    "description": "Rang turi va qomat turini aniqlash, bazaviy va kapsula garderob yig'ish, mijozga obraz tanlash.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Stilist kim va to'g'ri kiyinish asoslari",
        "level": "boshlangich",
        "theory": (
            "Stilist — insonga uning tashqi ko'rinishi, turmush tarzi va qadriyatlariga mos kiyim va obraz tanlashda yordam beradigan mutaxassis.\n\n"
            "Stilist xizmatlari: garderob tahlili, shopping hamrohligi, kapsula garderob, tadbir uchun obraz.\n\n"
            "Asosiy qoidalar:\n"
            "• Kiyim o'lchami to'g'ri bo'lishi — eng muhim: qimmat, lekin noto'g'ri o'lchamdagi kiyim yaxshi ko'rinmaydi.\n"
            "• Mutanosiblik: bir qism keng bo'lsa, ikkinchisi tanaga yaqinroq.\n"
            "• Vertikal chiziqlar va bir xil rangli obraz bo'yni uzunroq ko'rsatadi.\n\n"
            "Stilistning odobi: mijozni tanqid qilmang, uning tanasi va didini hurmat qiling. Maqsad — mijoz o'zini qulay va ishonchli his qilishi. "
            "Mijozning qadriyatlari (masalan, yopiq kiyim, ro'mol) ham hisobga olinadi."
        ),
        "task": "O'z garderobingizdan 5 ta kiyimni tanlab, har biri o'lchamga mosmi yoki yo'qmi tekshiring. Natijani daftarga yozing.",
        "video": {"id": "H3DjZJMZtHM", "lang": "uz-latn",
                  "title": "To'g'ri kiyinish sirlari, to'g'ri kiyim tanlash, bo'yi past qizlarga nima kiyim yarashadi",
                  "channel": "Yulduz Rajabova",
                  "why": "O'zbek tilida to'g'ri kiyinish va kiyim tanlash sirlari."},
        "quiz": [
            ("Kiyimda eng muhim narsa nima?", ["To'g'ri o'lcham", "Brend"], 0),
            ("Bo'yni uzunroq ko'rsatish uchun nima yordam beradi?", ["Vertikal chiziqlar va bir xil rangli obraz", "Gorizontal keng chiziqlar"], 0),
            ("Stilist mijozga qanday munosabatda bo'ladi?", ["Hurmat bilan, qadriyatlarini hisobga olib", "Tanqid qilib"], 0),
        ],
    },
    {
        "title": "Rang turi (kolorit)",
        "level": "boshlangich",
        "theory": (
            "Rang turi — teri, ko'z va soch ranglarining uyg'unligi. Mos ranglar yuzni yorqin va sog'lom ko'rsatadi, mos kelmaganlari esa charchagan ko'rinish beradi.\n\n"
            "Asosiy tushunchalar:\n"
            "• Iliq yoki sovuq (teri ostidagi tus).\n"
            "• Och yoki to'q.\n"
            "• Yorqin (kontrast) yoki yumshoq.\n\n"
            "Ko'p maktablar «qish, bahor, yoz, kuz» tizimini ishlatadi; boshqalar boshqacha tasniflaydi. Muhimi — tizim emas, "
            "aniq ranglarning yuzga qanday ta'sir qilishi.\n\n"
            "Aniqlash: kunduzgi yorug'likda, makiyajsiz, yuz yoniga turli rangli matolarni tutib, solishtiring."
        ),
        "task": "Kunduzgi yorug'likda, makiyajsiz, yuzingiz yoniga oltin va kumush rangli narsa, keyin 4–5 xil rangli mato tutib ko'ring. "
                "Qaysi ranglar yuzingizni yorqinroq ko'rsatganini yozing.",
        "video": {"id": "GJ0fpafMqzo", "lang": "ru",
                  "title": "Определение колорита внешности",
                  "channel": "Школа Центра Имиджа и Стиля",
                  "why": "Imij va stil maktabidan kolorit (rang turi) ni aniqlashni tushuntiradi."},
        "quiz": [
            ("Rang turini qanday yorug'likda aniqlaymiz?", ["Kunduzgi yorug'likda", "Sariq lampa ostida"], 0),
            ("Mos kelmagan rang yuzni qanday ko'rsatadi?", ["Charchagan", "Yorqin"], 0),
            ("Barcha maktablar bir xil tizimdan foydalanadimi?", ["Ha", "Yo'q, turlicha tasniflaydi"], 1),
        ],
    },
    {
        "title": "Qomat turlari: oddiy tushuntirish",
        "level": "boshlangich",
        "theory": (
            "Qomat turini bilish — qaysi fasonlar mutanosiblikni yaxshi ko'rsatishini tushunish uchun.\n\n"
            "Asosiy o'lchovlar: yelka kengligi, bel, son (bo'ksa). Ularning bir-biriga nisbati qomat turini belgilaydi:\n"
            "• Yelka va son taxminan teng, bel aniq — muvozanatli.\n"
            "• Son yelkadan keng.\n"
            "• Yelka sondan keng.\n"
            "• Bel aniq ko'rinmaydi (to'g'ri chiziqli).\n\n"
            "Ba'zi maktablar «nok», «olma» kabi nomlarni ishlatadi, boshqalari bunday nomlardan qochadi. "
            "Stilistning vazifasi — qomatni «tuzatish» emas, mutanosiblikni muvozanatlashtirish va mijozga qulaylik yaratish."
        ),
        "task": "O'zingizning (yoki modelingizning) yelka, bel va son o'lchovlarini oling va nisbatini yozing. Qaysi turga yaqinligini aniqlang.",
        "video": {"id": "U4wngP07e-A", "lang": "ru",
                  "title": "ТИПЫ ФИГУРЫ - САМОЕ ПРОСТОЕ ОБЪЯСНЕНИЕ без груши, яблока и тд",
                  "channel": "Katrin from Berlin",
                  "why": "Qomat turlarini «meva» nomlarisiz, oddiy tushuntiradi."},
        "quiz": [
            ("Qomat turini qaysi o'lchovlar belgilaydi?", ["Yelka, bel va son nisbati", "Bo'y uzunligi"], 0),
            ("Stilistning vazifasi nima?", ["Mutanosiblikni muvozanatlashtirish", "Qomatni tanqid qilish"], 0),
            ("Barcha maktablar «nok», «olma» nomlarini ishlatadimi?", ["Ha", "Yo'q"], 1),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Qomat bo'yicha kiyim tanlash va odatiy xatolar",
        "level": "orta",
        "theory": (
            "Umumiy tamoyillar:\n"
            "• E'tiborni ko'rsatmoqchi bo'lgan joyga qarating (yorqin rang, naqsh, detal).\n"
            "• Kamroq e'tibor kerak bo'lgan joyda — oddiy, to'q, bir xil rang.\n"
            "• Bel chizig'ini kamar yoki fason bilan belgilash ko'p qomatlarga yarashadi.\n"
            "• V-yoqa bo'yinni uzunroq ko'rsatadi.\n\n"
            "Odatiy xatolar:\n"
            "• Juda keng, shaklsiz kiyim bilan qomatni «yashirish» — ko'pincha kattaroq ko'rsatadi.\n"
            "• Juda tor kiyim.\n"
            "• Noto'g'ri uzunlik (masalan, oyoqning eng keng joyida tugaydigan yubka)."
        ),
        "task": "Bitta obrazni ikki xil yig'ing: biri qoidalarga mos, biri «xato» bilan. Ikkalasini rasmga olib, farqini tushuntiring.",
        "video": {"id": "OrZ5YjfIEB0", "lang": "ru",
                  "title": "ПОЛНЫЙ ГАЙД ПО ТИПАМ ФИГУР — Советы и Типичные Ошибки",
                  "channel": "Елена Нескви",
                  "why": "Qomat turlari bo'yicha maslahatlar va odatiy xatolarni jamlaydi."},
        "quiz": [
            ("Shaklsiz keng kiyim qomatni qanday ko'rsatadi?", ["Ko'pincha kattaroq", "Ingichkaroq"], 0),
            ("Bo'yinni uzunroq ko'rsatadigan yoqa?", ["V-yoqa", "Baland yopiq yoqa"], 0),
            ("E'tiborni qaratmoqchi bo'lgan joyga nima qo'yiladi?", ["Yorqin rang yoki detal", "To'q oddiy rang"], 0),
        ],
    },
    {
        "title": "Bazaviy garderob",
        "level": "orta",
        "theory": (
            "Bazaviy garderob — bir-biri bilan oson qo'shiladigan, oddiy, sifatli kiyimlar to'plami.\n\n"
            "Tamoyillar:\n"
            "• Neytral asosiy ranglar (masalan, oq, bej, kulrang, to'q ko'k, qora) + mijozga yarashadigan 1–2 aksent rang.\n"
            "• Oddiy fasonlar: ko'ylak, shim, yubka, jaket, trikotaj.\n"
            "• Sifat va o'lcham — miqdordan muhimroq.\n"
            "• Mijozning turmush tarzi: ishga, uyga, tadbirga — nisbatini shunga qarab tanlang.\n\n"
            "Bazaviy garderob mijozni har kuni «kiyadigan narsa yo'q» muammosidan qutqaradi."
        ),
        "task": "O'z garderobingizdagi bazaviy kiyimlarni ajrating va ro'yxat qiling. Nima yetishmasligini yozing.",
        "video": {"id": "vO_K0bB3j70", "lang": "ru",
                  "title": "Как собрать стильный базовый гардероб [5 советов и готовая базовая капсула]",
                  "channel": "Света Берг",
                  "why": "Bazaviy garderob qoidalarini va tayyor misolni ko'rsatadi."},
        "quiz": [
            ("Bazaviy garderob asosi qanday ranglar?", ["Neytral ranglar + 1–2 aksent", "Faqat yorqin ranglar"], 0),
            ("Nima muhimroq?", ["Sifat va o'lcham", "Kiyimlar soni"], 0),
            ("Garderob nisbati nimaga qarab tanlanadi?", ["Mijozning turmush tarziga", "Moda jurnaliga"], 0),
        ],
    },
    {
        "title": "Kapsula garderob: kam narsa — ko'p obraz",
        "level": "orta",
        "theory": (
            "Kapsula — bitta maqsad (ish, sayohat, mavsum) uchun bir-biri bilan to'liq qo'shiladigan 7–15 ta kiyim.\n\n"
            "Kapsula yig'ish:\n"
            "1. Maqsad va rang palitrasini aniqlang (rang turiga mos).\n"
            "2. Asosiy qismlar: 2–3 ta past (shim/yubka), 3–4 ta yuqori, 1 ta ustki kiyim, 1–2 juft oyoq kiyim.\n"
            "3. Har bir qism kamida 2–3 ta boshqa qism bilan qo'shilishi kerak.\n"
            "4. Aksessuarlar (sharf, kamar, sumka) obrazni o'zgartiradi.\n\n"
            "Obrazlarni rasmga olib, mijozga «qo'llanma» sifatida bering."
        ),
        "task": "O'z kiyimlaringizdan 8–10 ta qismli kapsula yig'ing va undan kamida 10 ta turli obraz tuzib, rasmga oling.",
        "video": {"id": "HvAn9qYAgBE", "lang": "ru",
                  "title": "МИНИМУМ ВЕЩЕЙ - МАКСИМУМ ОБРАЗОВ! / КАК создать КАПСУЛЬНЫЙ ГАРДЕРОБ с нуля!",
                  "channel": "Наталья Рубин — Модный Код",
                  "why": "Kapsula garderobni noldan yig'ishni tushuntiradi."},
        "quiz": [
            ("Kapsulada har bir qism nechta boshqa qism bilan qo'shilishi kerak?", ["Kamida 2–3 ta", "Hech biri bilan"], 0),
            ("Kapsula rang palitrasi nimaga mos tanlanadi?", ["Mijozning rang turiga", "Tasodifan"], 0),
            ("Obrazni nima tez o'zgartiradi?", ["Aksessuarlar", "Yangi garderob"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "Ish uchun kapsula",
        "level": "yuqori",
        "theory": (
            "Ofis va ish kapsulasi — eng ko'p so'raladigan xizmatlardan biri.\n\n"
            "• Ish joyining kiyinish qoidalarini (dress-kod) bilib oling.\n"
            "• Qulaylik muhim: mijoz kun bo'yi o'tiradi, yuradi, safarga chiqadi.\n"
            "• Bir xil sifatli jaket yoki kardigan ko'p obrazni «ish» ko'rinishiga keltiradi.\n"
            "• Kam sonli sifatli qismlardan haftaning har kuni uchun turli obraz.\n"
            "• Mijozning byudjetiga mos variantlar taklif qiling — qimmat brend shart emas."
        ),
        "task": "Tasavvurdagi mijoz uchun (masalan, o'qituvchi yoki bank xodimi) 8 ta qismli ish kapsulasi va undan 5 kunlik obraz rejasini tuzing.",
        "video": {"id": "GdvgefigWv0", "lang": "ru",
                  "title": "Рабочий Капсульный Гардероб: 8 Вещей = 32+ Образа",
                  "channel": "Ellena Galant",
                  "why": "8 ta qismdan 30 dan ortiq ish obrazi tuzishni ko'rsatadi."},
        "quiz": [
            ("Ish kapsulasidan oldin nimani bilish kerak?", ["Ish joyining dress-kodini", "Hech narsani"], 0),
            ("Qimmat brend shartmi?", ["Ha", "Yo'q, byudjetga mos variantlar taklif qilinadi"], 1),
            ("Ish kiyimida nima muhim?", ["Qulaylik va sifat", "Faqat moda"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: mijoz bilan ishlash va xizmatni sotish",
        "level": "yuqori",
        "theory": (
            "Stilist xizmati bosqichlari:\n"
            "1. Suhbat (anketa): turmush tarzi, maqsad, qadriyatlar, byudjet, yoqtirgan va yoqtirmagan narsalar.\n"
            "2. Rang turi va qomat tahlili.\n"
            "3. Garderob tahlili: nima qoladi, nima tuzatiladi (tikuvchiga), nima kerak emas.\n"
            "4. Xarid ro'yxati va shopping (onlayn yoki do'konda).\n"
            "5. Obrazlar qo'llanmasi (rasmlar bilan).\n\n"
            "Onlayn vositalar (masalan, AI yordamchilar) tahlilda yordam berishi mumkin, lekin yakuniy qarorni jonli tekshiruv bilan qiling — "
            "ekrandagi ranglar haqiqiydan farq qiladi.\n\n"
            "Narx: konsultatsiya, garderob tahlili, shopping soatlari uchun alohida narx belgilang (/kalkulyator). "
            "Mijoz rasmlarini faqat uning roziligi bilan portfolio uchun ishlating."
        ),
        "task": "Bitta do'st yoki oila a'zosi uchun to'liq xizmatni bajaring: anketa, rang turi, qomat, garderob tahlili va 5 ta obraz. "
                "Xizmatlaringiz narxnomasini tuzing.",
        "video": {"id": "yjYUywnwE2M", "lang": "ru",
                  "title": "Научу определять цветотип и Кибби с ChatGPT + соберём капсулу",
                  "channel": "Your Elena",
                  "why": "Rang turi va qomatni zamonaviy vositalar bilan tahlil qilib, kapsula yig'ishni ko'rsatadi — yakuniy loyiha uchun."},
        "quiz": [
            ("Xizmat qaysi bosqichdan boshlanadi?", ["Mijoz bilan suhbat (anketa)", "Darhol shopping"], 0),
            ("Rangni faqat ekrandan aniqlash ishonchlimi?", ["Ha", "Yo'q, ekrandagi ranglar farq qiladi"], 1),
            ("Mijoz rasmini portfolioda ishlatish uchun nima kerak?", ["Uning roziligi", "Hech narsa"], 0),
        ],
    },
]
