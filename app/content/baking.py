"""Pazandalik: uyda pishirib sotish - pechenye, keks, biskvit, tort, chizkeyk, tannarx va narx.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. Retsept darslari o'zbek tilida,
tannarx va narx darslari rus tilida. Oziq-ovqat xavfsizligi bo'yicha umumiy qoidalar berilgan;
rasmiy sanitariya talablari uchun "mutasaddi idoradan so'rang" deyilgan.
Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "pazandalik",
    "name": "Pazandalik: uyda pishirib sotish",
    "description": "Pechenye va keksdan biskvit, tort va chizkeykgacha; gigiyena, tannarx hisoblash va buyurtma olish.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Nimadan boshlash: gigiyena va kamxarj pishiriqlar",
        "level": "boshlangich",
        "theory": (
            "Sotish uchun pishirsangiz, mijozning sog'lig'i sizning javobgarligingizda.\n\n"
            "GIGIYENA:\n"
            "• Ishdan oldin qo'lni sovun bilan yuving, sochni yoping, toza fartuk kiying.\n"
            "• Kasal bo'lsangiz (ich ketishi, isitma) — sotish uchun pishirmang.\n"
            "• Xom go'sht va pishiriqlar uchun alohida taxta va idishlar.\n"
            "• Tuxumni ishlatishdan oldin yuving; yaroqlilik muddatini tekshiring.\n"
            "• Kremli mahsulotlarni muzlatgichda saqlang.\n\n"
            "Boshlash: avval kam masalliqli, oson va uzoqroq saqlanadigan pishiriqlardan (pechenye, keks) boshlang — xato qilsangiz ham zarar kam."
        ),
        "task": "Ish joyingizni gigiyena qoidalari bo'yicha tayyorlang. Videodagi pishiriqlardan birini pishiring va masalliqlar narxini yozib boring.",
        "video": {"id": "acWlp9aNsJ0", "lang": "uz-latn",
                  "title": "4 Xil Eng Kamxarj Pishiriqlar to'plami / Tayyorlab Sotsangiz Ham Foydasi Zo'r",
                  "channel": "Uzbek Maftuna's kitchen",
                  "why": "O'zbek tilida sotish uchun mos 4 xil kamxarj pishiriqni ko'rsatadi."},
        "quiz": [
            ("Kasal bo'lsangiz sotish uchun pishirish mumkinmi?", ["Ha", "Yo'q"], 1),
            ("Kremli mahsulot qayerda saqlanadi?", ["Muzlatgichda", "Stol ustida"], 0),
            ("Boshlash uchun qanday pishiriq ma'qul?", ["Kam masalliqli, oson pishiriqlar", "Eng murakkab tort"], 0),
        ],
    },
    {
        "title": "Oson pechenye",
        "level": "boshlangich",
        "theory": (
            "Pechenye — eng oson va uzoqroq saqlanadigan pishiriq.\n\n"
            "• Masalliqlarni tarozida o'lchang — «ko'z bilan» o'lchash har safar boshqacha natija beradi.\n"
            "• Sariyog' xona haroratida bo'lsin (yumshoq, lekin erimagan).\n"
            "• Xamirni ko'p qormang — pechenye qattiq bo'ladi.\n"
            "• Pechni oldindan qizdiring; har bir pechda harorat biroz farq qiladi — birinchi partiyani kuzatib turing.\n"
            "• Sovugach, yopiq idishda saqlang."
        ),
        "task": "Bir partiya pechenye pishiring. Pech harorati va vaqtini yozing, natijani rasmga oling.",
        "video": {"id": "NQ4PuCeHkxs", "lang": "uz-latn",
                  "title": "Oson Pechenie Tayyorlash | Easy Butter Cookies Recipe",
                  "channel": "Sobi's Kitchen",
                  "why": "Sariyog'li oddiy pechenyeni oson usulda ko'rsatadi (sarlavha o'zbek-ingliz; tilni tekshiring)."},
        "quiz": [
            ("Masalliqlarni nima bilan o'lchaymiz?", ["Tarozi bilan", "Ko'z bilan"], 0),
            ("Xamirni ko'p qorsa nima bo'ladi?", ["Pechenye qattiq bo'ladi", "Yumshoqroq bo'ladi"], 0),
            ("Pech qachon qizdiriladi?", ["Oldindan", "Xamir solingandan keyin"], 0),
        ],
    },
    {
        "title": "Keks va kapkeyk",
        "level": "boshlangich",
        "theory": (
            "Keks va kapkeyk qoliplarda pishiriladi va bittalab sotish qulay.\n\n"
            "• Qoliplarni 2/3 qismigacha to'ldiring — pishganda ko'tariladi.\n"
            "• Pishganini tish kovlagich bilan tekshiring: quruq chiqsa, tayyor.\n"
            "• Pech eshigini birinchi 15–20 daqiqa ochmang — keks cho'kib qolishi mumkin.\n"
            "• Kapkeyk ustiga krem faqat to'liq sovugandan keyin surtiladi."
        ),
        "task": "6 ta keks yoki kapkeyk pishiring. Bittasini kesib, ichi bir tekis pishganini tekshiring.",
        "video": {"id": "pOZ19vvSdaQ", "lang": "uz-latn",
                  "title": "Juda mazali kapkeyk, keks, muffin tayyorlash",
                  "channel": "Universal Pazanda",
                  "why": "O'zbek tilida keks va kapkeyk tayyorlashni ko'rsatadi."},
        "quiz": [
            ("Qolip qancha to'ldiriladi?", ["2/3 qismigacha", "To'liq"], 0),
            ("Pishganini qanday tekshiramiz?", ["Tish kovlagich quruq chiqsa", "Rangiga qarab"], 0),
            ("Krem qachon surtiladi?", ["To'liq sovugandan keyin", "Issiq paytida"], 0),
        ],
    },
    {
        "title": "Biskvit va qaymoqli krem",
        "level": "boshlangich",
        "theory": (
            "Biskvit — tortning asosi. Uning yumshoqligi tuxumni yaxshi ko'pirtirishga bog'liq.\n\n"
            "• Tuxum va shakarni oq, quyuq massa bo'lguncha ko'pirtiring.\n"
            "• Unni elab, kurakcha bilan pastdan yuqoriga sekin aralashtiring — ko'pik o'tirmasin.\n"
            "• Biskvitni to'liq sovutib, keyin qatlamlarga kesing.\n"
            "• Qaymoqli krem uchun qaymoq sovuq bo'lsin; ko'p ko'pirtirsangiz, sariyog'ga aylanadi.\n"
            "• Kremli mahsulot tez buziladi — muzlatgichda saqlang."
        ),
        "task": "Bitta biskvit pishirib, qaymoqli krem tayyorlang. Biskvit balandligini o'lchab yozing.",
        "video": {"id": "tGtG9B8K2Ns", "lang": "uz-latn",
                  "title": "Biskvit va qaymoqli krem tayyorlaymiz",
                  "channel": "GULLAR VA PISHIRIQLAR",
                  "why": "O'zbek tilida biskvit va qaymoqli kremni ko'rsatadi."},
        "quiz": [
            ("Biskvit yumshoqligi nimaga bog'liq?", ["Tuxumni yaxshi ko'pirtirishga", "Unning rangiga"], 0),
            ("Unni qanday aralashtiramiz?", ["Pastdan yuqoriga, sekin", "Mikserda tez"], 0),
            ("Qaymoqni ko'p ko'pirtirsa nima bo'ladi?", ["Sariyog'ga aylanadi", "Yaxshiroq bo'ladi"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Birinchi tort",
        "level": "orta",
        "theory": (
            "Tort = biskvit qatlamlari + shimdirish + krem + bezak.\n\n"
            "• Biskvit qatlamlarini shirin sirop yoki sut bilan yengil shimdiring — tort quruq bo'lmaydi.\n"
            "• Har qatlamga kremni bir xil qalinlikda surting.\n"
            "• Yig'ilgan tortni bir necha soat (yoki bir kecha) muzlatgichda tursin — qatlamlar birikadi va kesish oson bo'ladi.\n"
            "• Oddiy bezak ham yetarli: mevalar, maydalangan shokolad."
        ),
        "task": "Bitta kichik tort yig'ing. Muzlatgichda tindirib, kesib ko'ring va qatlamlar kesimini rasmga oling.",
        "video": {"id": "j9qRv-K1bCA", "lang": "uz-latn",
                  "title": "JUDA OSON TORT tayyorlashni o'rganamiz!",
                  "channel": "DUGONA",
                  "why": "O'zbek tilida juda oson tortni boshlovchilar uchun ko'rsatadi."},
        "quiz": [
            ("Tort quruq bo'lmasligi uchun nima qilinadi?", ["Qatlamlar shimdiriladi", "Ko'proq un qo'shiladi"], 0),
            ("Yig'ilgan tort nima uchun muzlatgichda turadi?", ["Qatlamlar birikib, kesish oson bo'lishi uchun", "Shunchaki"], 0),
            ("Krem qanday surtiladi?", ["Har qatlamga bir xil qalinlikda", "Faqat ustiga"], 0),
        ],
    },
    {
        "title": "Tortni yig'ish va bezash",
        "level": "orta",
        "theory": (
            "Chiroyli ko'rinish tortning narxini oshiradi.\n\n"
            "• Tortni avval yupqa krem qatlami bilan qoplang (ushlagich qatlam), sovuting — ushoqlar yopishib qoladi va keyingi qatlam toza chiqadi.\n"
            "• Tekislash uchun shpatel va aylanuvchi taglik qulay.\n"
            "• Krem bilan naqsh — qandolat qopchasi va uchliklar (nasadka) bilan.\n"
            "• Ranglar: oz miqdordagi oziq-ovqat bo'yog'i yetarli.\n"
            "• Bezak oziq-ovqat bo'lmasa (masalan, yozuvli topper, tirik gul) — ovqatga bevosita tegmasin."
        ),
        "task": "Bitta tortni ushlagich qatlam bilan qoplab, tekislang va oddiy krem naqsh bilan bezang. Oldin va keyin rasmga oling.",
        "video": {"id": "e5_rsE34dD8", "lang": "uz-latn",
                  "title": "Tort yig'ish va yasatish eng mazali va oson usuli",
                  "channel": "Lolonella",
                  "why": "O'zbek tilida tort yig'ish va bezashni ko'rsatadi."},
        "quiz": [
            ("Ushlagich krem qatlami nima uchun?", ["Ushoqlarni ushlab, keyingi qatlam toza chiqishi uchun", "Bezak uchun"], 0),
            ("Tekislash uchun nima qulay?", ["Shpatel va aylanuvchi taglik", "Qoshiq"], 0),
            ("Tirik gul ovqatga bevosita tegishi mumkinmi?", ["Ha", "Yo'q"], 1),
        ],
    },
    {
        "title": "Chizkeyk",
        "level": "orta",
        "theory": (
            "Chizkeyk — tvorog yoki krem-pishloqdan tayyorlanadigan, mijozlar ko'p so'raydigan desert.\n\n"
            "• Barcha masalliqlar xona haroratida bo'lsin — massa silliq chiqadi.\n"
            "• Massani ko'p ko'pirtirmang — pishganda yoriladi.\n"
            "• Past haroratda, sekin pishiriladi; pech ichida asta soviydi.\n"
            "• Chizkeyk to'liq qotishi uchun kamida bir kecha muzlatgichda turadi.\n"
            "• Tez buziladigan mahsulot — har doim muzlatgichda saqlanadi va sovuq holda yetkaziladi."
        ),
        "task": "Bitta chizkeyk tayyorlang. Yuzasi yorilmaganini tekshiring va bo'laklab kesib rasmga oling.",
        "video": {"id": "vj9ecNVxBT4", "lang": "uz-latn",
                  "title": "Uy sharoitida ORIGINAL CHIZKEYK tayyorlash",
                  "channel": "CulinaryUz",
                  "why": "O'zbek tilida klassik chizkeykni ko'rsatadi."},
        "quiz": [
            ("Masalliqlar qanday haroratda bo'lishi kerak?", ["Xona haroratida", "Muzlatgichdan olingan"], 0),
            ("Massani ko'p ko'pirtirsa nima bo'ladi?", ["Pishganda yoriladi", "Yaxshiroq bo'ladi"], 0),
            ("Chizkeyk qanday yetkaziladi?", ["Sovuq holda", "Iliq holda"], 0),
        ],
    },
    {
        "title": "Buyurtma uchun bayram torti",
        "level": "orta",
        "theory": (
            "Buyurtma tortlari — asosiy daromad manbai.\n\n"
            "Buyurtma olishda so'rang va yozib oling:\n"
            "• Tadbir sanasi va vaqti, mehmonlar soni (tort og'irligi shunga qarab).\n"
            "• Ta'm, krem, bezak, yozuv.\n"
            "• Allergiya (yong'oq, sut, gluten).\n"
            "• Yetkazish yoki olib ketish.\n\n"
            "Oldindan to'lov (avans) olish odatiy amaliyot — kelishuvni yozma qiling (masalan, Telegramda yozishma).\n"
            "Tortni tadbirga yaqin kunda tayyorlang va sovuq holda topshiring."
        ),
        "task": "Tasavvurdagi mijoz uchun buyurtma anketasini tuzing (yuqoridagi savollar bilan). Keyin videodagi bayram tortini tayyorlang.",
        "video": {"id": "ReSeaDx2PBw", "lang": "uz-latn",
                  "title": "BAYRAMONA TORT Tayyorlash / Zakazga Yoki Sotishga Bo'ladigan Kamxarj Tort",
                  "channel": "Uzbek Maftuna's kitchen",
                  "why": "O'zbek tilida buyurtma va sotish uchun mos bayram tortini ko'rsatadi."},
        "quiz": [
            ("Tort og'irligi nimaga qarab belgilanadi?", ["Mehmonlar soniga", "Tasodifan"], 0),
            ("Buyurtmada nimani albatta so'rash kerak?", ["Allergiyani", "Mijozning yoshini"], 0),
            ("Kelishuv qanday qilinadi?", ["Yozma ravishda", "Faqat og'zaki"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "Tannarxni hisoblash",
        "level": "yuqori",
        "theory": (
            "Ko'p uy qandolatchilari narxni «ko'z bilan» qo'yib, zarar ko'radi.\n\n"
            "Tannarx = masalliqlar + qadoq + bezak + kommunal (gaz, elektr) ulushi + yetkazish + vaqtingiz.\n\n"
            "• Har bir masalliqning narxini grammga bo'ling: masalan, 1 kg sariyog' narxi ÷ 1000 = 1 g narxi.\n"
            "• Retseptdagi har bir masalliq miqdorini shu narxga ko'paytiring.\n"
            "• Pishirishdagi yo'qotishlarni (kesilgan chetlar, ortib qolgan krem) ham hisobga oling.\n"
            "• Platformadagi /kalkulyator bo'limi bu hisobni oson qiladi."
        ),
        "task": "Bitta tortingiz uchun to'liq tannarx jadvalini tuzing (har bir masalliq, gramm, narx). Natijani kalkulyatorga kiriting.",
        "video": {"id": "aomLkYzMfCg", "lang": "ru",
                  "title": "Как посчитать стоимость торта? Расчет себестоимости, работы и декора любого десерта за 15 минут",
                  "channel": "Продай торт - сообщество кондитеров",
                  "why": "Tort tannarxini, mehnat va bezakni hisoblashni tushuntiradi; o'zbekcha mos video topilmadi."},
        "quiz": [
            ("1 g masalliq narxi qanday topiladi?", ["Kilogramm narxi ÷ 1000", "Taxminan"], 0),
            ("Tannarxga vaqtingiz kiradimi?", ["Ha", "Yo'q"], 0),
            ("Yo'qotishlar hisobga olinadimi?", ["Ha", "Yo'q"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: narx qo'yish va uy qandolatxonasini boshlash",
        "level": "yuqori",
        "theory": (
            "Narx = tannarx + foyda. Bozordagi narxlarni ham ko'ring, lekin tannarxdan past sotmang.\n\n"
            "• O'z mehnatingizni qadrlang: arzon narx ko'proq mijoz emas, ko'proq charchoq olib kelishi mumkin.\n"
            "• Narxnoma tuzing: tort (kg uchun), keks (dona), pechenye (quti).\n"
            "• Har bir mahsulotga yorliq: nomi, tarkibi (allergenlar), tayyorlangan sana, saqlash sharti («muzlatgichda saqlang»).\n"
            "• Rasmlar va mijoz fikrlari — eng yaxshi reklama.\n\n"
            "Rasmiy tomoni: uyda oziq-ovqat tayyorlab sotish uchun ro'yxatdan o'tish (masalan, o'zini o'zi band qilgan sifatida) "
            "va sanitariya talablari bo'lishi mumkin. Aniq qoidalarni mahalla faoli, soliq yoki sanitariya idorasidan so'rang."
        ),
        "task": "To'liq narxnoma (kamida 5 ta mahsulot) va bitta yorliq namunasini tayyorlang. Buyurtmalar doskasida xizmatingizni taklif qiling.",
        "video": {"id": "ZZKEgelaObI", "lang": "ru",
                  "title": "ЭКОНОМИКА домашней кондитерской | Какую цену назвать за торт?",
                  "channel": "Два зайца",
                  "why": "Uy qandolatxonasi iqtisodi va narx qo'yishni tushuntiradi — yakuniy loyiha uchun."},
        "quiz": [
            ("Tannarxdan past sotish mumkinmi?", ["Ha, mijoz ko'p bo'ladi", "Yo'q, zarar bo'ladi"], 1),
            ("Yorliqda nima yoziladi?", ["Nomi, tarkibi, sana, saqlash sharti", "Faqat narxi"], 0),
            ("Rasmiy qoidalarni kimdan so'raysiz?", ["Mutasaddi idoralardan", "Hech kimdan"], 0),
        ],
    },
]
