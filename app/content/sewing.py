"""Tikuvchilik kursi: 0 dan mukammal darajagacha (boshlang'ich -> o'rta -> yuqori).

Videolar: faqat YouTube ID saqlanadi, sahifada iframe orqali ko'rsatiladi.
Har bir video 2026-11-26 da YouTube oEmbed orqali tekshirildi: mavjud va joylashtirishga ruxsat bor.
Sarlavha va kanal nomi oEmbed javobidan olingan. Davomiylik oEmbed'da yo'q - admin tekshiruvda kiritadi.
Barcha darslar "unchecked" holatda kiritiladi: admin ko'rib tasdiqlamaguncha foydalanuvchilarga ko'rinmaydi.

Har dars: title, level, theory, task, video (id, lang, title, channel, why), quiz [(savol, [variantlar], to'g'ri_indeks)].
"""

CRAFT = {
    "slug": "tikuvchilik",
    "name": "Tikuvchilik",
    "description": "Igna-ipdan boshlab o'z o'lchamingizga ko'ylak, yubka va shim tikishgacha.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Tikuvchilikka kirish: nimadan boshlaymiz",
        "level": "boshlangich",
        "theory": (
            "Tikuvchilik — matoni o'lchab, bichib, bo'laklarni chok bilan biriktirib kiyim yasash hunari.\n\n"
            "Ish tartibi har doim bir xil:\n"
            "1. O'lchov olish.\n"
            "2. Andoza (qog'ozdagi chizma) tayyorlash.\n"
            "3. Andozani matoga qo'yib bichish.\n"
            "4. Bo'laklarni tikish va dazmollash.\n\n"
            "Boshida qimmat mashina shart emas: igna, ip, qaychi, santimetr lenta va arzon paxta mato bilan "
            "qo'lda tikishni o'rganish mumkin. Eng muhimi — shoshilmaslik va har bir bosqichni tushunib bajarish."
        ),
        "task": "Daftar oching va «Tikuvchilik daftari» deb nomlang. Unga ish tartibining 4 bosqichini yozing va "
                "birinchi tikmoqchi bo'lgan kiyimingizni (masalan, uy ko'ylagi) yozib qo'ying.",
        "video": {"id": "fVnH5MvEQsg", "lang": "uz-latn",
                  "title": "Tikuvchilikni 0 dan o‘rganamiz | 1-dars | Boshlovchilar uchun",
                  "channel": "Xafiza Maxmutova",
                  "why": "Aynan boshlovchilar uchun mo'ljallangan kursning 1-darsi, o'zbek tilida."},
        "quiz": [
            ("Tikuvchilikda birinchi bosqich qaysi?", ["Bichish", "O'lchov olish", "Dazmollash"], 1),
            ("Andoza nima?", ["Matoning turi", "Kiyim bo'laklarining qog'ozdagi chizmasi", "Tikuv mashinasining qismi"], 1),
            ("O'rganishni boshlash uchun qimmat mashina shartmi?", ["Ha, albatta", "Yo'q, qo'lda tikishdan boshlasa bo'ladi"], 1),
        ],
    },
    {
        "title": "Kerakli ish qurollari",
        "level": "boshlangich",
        "theory": (
            "Asosiy asboblar:\n"
            "• Bichish qaychisi — faqat mato uchun. Qog'oz kesilsa tez o'tmaslashadi.\n"
            "• Santimetr lenta — tana o'lchovlari uchun (150 sm).\n"
            "• Chizg'ich va lekalo — andoza chizish uchun.\n"
            "• Tikuvchi bo'ri yoki sovun bo'lagi — matoga chizish uchun, keyin yuviladi.\n"
            "• To'g'nag'ich (bulavka) — bo'laklarni tikishdan oldin ushlab turadi.\n"
            "• Qo'l ignalari va angishvona.\n"
            "• Chok so'kgich — xato chokni matoni yirtmasdan olib tashlaydi.\n"
            "• Dazmol — har bir chokdan keyin dazmollash kiyimni chiroyli qiladi."
        ),
        "task": "Uyingizdagi asboblarni tekshiring va daftaringizga ikki ro'yxat yozing: «Bor» va «Sotib olish kerak». "
                "Bichish qaychisiga lenta bog'lab qo'ying — u faqat mato uchun.",
        "video": {"id": "P8xPD3aPHFg", "lang": "uz-latn",
                  "title": "Tikuvchilikni boshlaganda eng kerakli ish qurollar!",
                  "channel": "Muqaddas Komilova",
                  "why": "Boshlovchiga kerakli asboblar va ularni qanday ishlatishni ko'rsatadi."},
        "quiz": [
            ("Nega bichish qaychisi bilan qog'oz kesmaslik kerak?", ["Qaychi tez o'tmaslashadi", "Qog'oz yirtiladi", "Farqi yo'q"], 0),
            ("Xato chokni nima bilan olib tashlaymiz?", ["Pichoq bilan", "Chok so'kgich bilan", "Dazmol bilan"], 1),
            ("Matoga chizish uchun nima ishlatiladi?", ["Ruchka", "Tikuvchi bo'ri yoki sovun bo'lagi", "Marker"], 1),
        ],
    },
    {
        "title": "Tikuv mashinasi turlari va qismlari",
        "level": "boshlangich",
        "theory": (
            "Uy uchun mashinalar:\n"
            "• Maishiy (uy) mashinasi — to'g'ri chok, zigzag va bir nechta bezak choki. Boshlovchi uchun eng qulay.\n"
            "• To'g'ri chokli sanoat mashinasi — tez va mustahkam, lekin faqat to'g'ri chok tikadi.\n"
            "• Overlok — mato chetini yo'rmab, titilishdan saqlaydi.\n\n"
            "Asosiy qismlar: g'altak ushlagich, ip taranglash moslamasi, igna, panja (lapka), "
            "pastki ip uchun mokki (shpulka), tish (matoni oldinga suradi), pedal va chok uzunligi regulyatori."
        ),
        "task": "Mashinangiz bo'lsa, unda yuqoridagi qismlarni topib, rasmga oling yoki daftarga chizib nomlab chiqing. "
                "Mashina bo'lmasa, videodagi mashinaning qismlarini daftaringizga yozing.",
        "video": {"id": "gbM7QzRrwIE", "lang": "uz-latn",
                  "title": "Tikuvchilik . 2-dars",
                  "channel": "Kasana uz",
                  "why": "Mashina turlari va tikuv uchun zarur asboblar bilan tanishtiradi."},
        "quiz": [
            ("Mato chetini titilishdan saqlaydigan mashina qaysi?", ["Overlok", "To'g'ri chokli mashina", "Dazmol"], 0),
            ("Matoni igna ostida oldinga nima suradi?", ["Pedal", "Tish", "G'altak"], 1),
            ("Boshlovchi uchun qaysi mashina qulayroq?", ["Maishiy (uy) mashinasi", "Faqat sanoat mashinasi"], 0),
        ],
    },
    {
        "title": "Mashinaga ip o'tkazish",
        "level": "boshlangich",
        "theory": (
            "Ko'p muammolar (ip uzilishi, chok ilmoqlanishi) noto'g'ri ip o'tkazishdan bo'ladi.\n\n"
            "Umumiy qoida:\n"
            "1. Ip o'tkazishdan oldin panjani ko'taring — shunda taranglash disklari ochiladi va ip ular orasiga to'g'ri tushadi.\n"
            "2. Ipni mashinadagi raqamli yo'nalish bo'yicha o'tkazing.\n"
            "3. Ignaga ip odatda chok tomondan emas, mashina ko'rsatgan tomondan o'tkaziladi.\n"
            "4. Pastki ipni mokkiga o'rab, qo'lda g'ildirakni aylantirib tortib chiqaring.\n\n"
            "Har bir mashinaning tartibi biroz farq qiladi — o'z mashinangiz yo'riqnomasiga qarang."
        ),
        "task": "Mashinangizga ipni to'liq chiqarib, qaytadan o'tkazing. Keyin bir parcha matoga 10 sm to'g'ri chok tiking. "
                "Chokning ikki tomoni ham tekis chiqqanini tekshiring.",
        "video": {"id": "IGLpHnE9R5g", "lang": "uz-latn",
                  "title": "To'g'richok mashinkalariga ip o'tkazish",
                  "channel": "JACK Uzbekistan",
                  "why": "Ip o'tkazishni bosqichma-bosqich, ip uzilish sabablari bilan tushuntiradi."},
        "quiz": [
            ("Ip o'tkazishdan oldin panja qanday turishi kerak?", ["Tushirilgan", "Ko'tarilgan"], 1),
            ("Chok ilmoqlanib qolsa, birinchi nimani tekshirasiz?", ["Ip to'g'ri o'tkazilganini", "Mato rangini", "Pedalni"], 0),
            ("Ip o'tkazish tartibi barcha mashinalarda bir xilmi?", ["Ha, mutlaqo bir xil", "Yo'q, yo'riqnomaga qarash kerak"], 1),
        ],
    },
    {
        "title": "Mashinani to'g'ri ishlatish va asrash",
        "level": "boshlangich",
        "theory": (
            "Mashina uzoq xizmat qilishi uchun:\n"
            "• Matoni tortmang — tish o'zi suradi. Tortsangiz igna sinadi.\n"
            "• Igna ostida to'g'nag'ich qoldirmang, uni tikish oldidan oling.\n"
            "• Ishni tugatgach tozalang: mokki atrofidagi chang va ip qoldiqlarini cho'tka bilan oling.\n"
            "• Mato qalinligiga mos igna tanlang; o'tmas igna matoni tortadi.\n"
            "• Ishlatmaganda mashinani yopib qo'ying.\n\n"
            "Xavfsizlik: barmoqlaringizni igna yo'lidan uzoq tuting, elektr simini ko'ndalang qoldirmang."
        ),
        "task": "Mashinangizni ochib, mokki atrofini tozalang. Keyin 3 xil chok uzunligida (qisqa, o'rta, uzun) "
                "bir parcha matoga chok tikib, farqini daftarga yozing.",
        "video": {"id": "6BxtOC4szRI", "lang": "uz-latn",
                  "title": "\"TIKUV MASHINASINI QANDAY BUZIB QO'YMAYSIZ\" yo'riqnomasi",
                  "channel": "Hopshop Uzbekistan",
                  "why": "Boshlovchilar ko'p qiladigan, mashinani buzadigan xatolarni ko'rsatadi."},
        "quiz": [
            ("Tikayotganda matoni qo'l bilan tortish kerakmi?", ["Ha, tezroq tikiladi", "Yo'q, igna sinishi mumkin"], 1),
            ("Mashinani qanday tozalaymiz?", ["Suv bilan yuvib", "Mokki atrofini cho'tka bilan"], 1),
            ("Qalin mato uchun igna qanday bo'lishi kerak?", ["Matoga mos (qalinroq) igna", "Har qanday igna bo'laveradi"], 0),
        ],
    },
    {
        "title": "Asosiy qo'l choklari",
        "level": "boshlangich",
        "theory": (
            "Mashina bo'lsa ham qo'l choklari kerak: tugma qadash, etak bukish, yo'rmash uchun.\n\n"
            "• Oldinga chok (smetka) — oddiy, uzun choklar. Bo'laklarni vaqtincha biriktirish uchun.\n"
            "• Orqaga chok — mustahkam, mashina chokiga o'xshaydi.\n"
            "• Yashirin chok — etak bukishda tashqaridan deyarli ko'rinmaydi.\n"
            "• Yo'rma chok — mato chetini titilishdan saqlaydi.\n\n"
            "Ipni 50–60 sm dan uzun olmang — chigallashadi. Oxirida tugun qilib mahkamlang."
        ),
        "task": "Bir parcha matoga 4 xil chokdan 10 sm dan tiking. Har birining yoniga nomini yozib, "
                "rasmga oling. (Video ingliz tilida, lekin choklar ko'rinib turadi — ovozsiz ham tushunarli.)",
        "video": {"id": "xvxqtc8thRg", "lang": "en",
                  "title": "Learn How to Sew by Hand: Six Basic Hand Stitches",
                  "channel": "Homedit",
                  "why": "6 ta asosiy qo'l chokini aniq, yaqindan ko'rsatadi; o'zbekcha mos video topilmadi."},
        "quiz": [
            ("Bo'laklarni vaqtincha biriktirish uchun qaysi chok?", ["Oldinga chok (smetka)", "Yashirin chok"], 0),
            ("Etak bukishda tashqaridan ko'rinmaydigan chok?", ["Orqaga chok", "Yashirin chok", "Yo'rma chok"], 1),
            ("Qo'l bilan tikishda ip uzunligi qancha bo'lgani ma'qul?", ["50–60 sm", "2 metr"], 0),
        ],
    },
    {
        "title": "Mato turlari va tanlash",
        "level": "boshlangich",
        "theory": (
            "Matolar ikki katta guruhga bo'linadi:\n"
            "• To'qima (tkan) — iplar to'g'ri burchak ostida to'qilgan, cho'zilmaydi: chit, satin, bo'z, kostyumbop.\n"
            "• Trikotaj — ilmoqlardan iborat, cho'ziladi: futbolka matosi, ribana.\n\n"
            "Boshlovchiga: o'rtacha qalinlikdagi paxta (chit, poplin) — sirpanmaydi, oson bichiladi va tikiladi.\n"
            "Ipak, shifon, trikotaj — keyinroq, tajriba bilan.\n\n"
            "Mato eni (kengligi) odatda 140–150 sm bo'ladi; xarid qilganda enini albatta so'rang — mato miqdori shunga bog'liq.\n"
            "Paxta mato yuvilganda kirishishi mumkin: bichishdan oldin yuvib, dazmollab oling."
        ),
        "task": "Uyingizdagi 3 xil matoni (eski kiyim bo'lsa ham) tekshiring: cho'ziladimi? sirpanadimi? "
                "Har birini «to'qima» yoki «trikotaj» deb daftarga yozing.",
        "video": {"id": "A4AAG65ST7o", "lang": "en",
                  "title": "FABRIC Guide: What to Use (and What to Avoid) Beginner Sewing",
                  "channel": "Ginger Patch Designs",
                  "why": "Boshlovchi uchun qaysi mato oson, qaysi qiyinligini ko'rsatadi; o'zbekcha mos video topilmadi."},
        "quiz": [
            ("Qaysi mato cho'ziladi?", ["Trikotaj", "Chit", "Bo'z"], 0),
            ("Boshlovchi uchun eng qulay mato?", ["Shifon", "O'rtacha qalinlikdagi paxta", "Ipak"], 1),
            ("Nega paxta matoni bichishdan oldin yuvamiz?", ["Rangi ochilishi uchun", "Keyin kirishib qolmasligi uchun"], 1),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "O'lchov olish",
        "level": "orta",
        "theory": (
            "To'g'ri o'lchov — chiroyli kiyimning yarmi.\n\n"
            "Qoidalar:\n"
            "• Yupqa kiyimda o'lchang, lentani tortmang va bo'sh ham qo'ymang.\n"
            "• Belga ip bog'lab oling — bel chizig'i aniq ko'rinadi.\n\n"
            "Asosiy o'lchovlar:\n"
            "• Ko'krak aylanasi — ko'krakning eng bo'rtiq joyidan.\n"
            "• Bel aylanasi — eng ingichka joyidan.\n"
            "• Son (bo'ksa) aylanasi — eng keng joyidan.\n"
            "• Orqa uzunligi belgacha, yelka kengligi, yeng uzunligi, kiyim uzunligi.\n\n"
            "Ko'p andozalarda aylana o'lchovlarning yarmi ishlatiladi — daftarga to'liq va yarim qiymatini yozing."
        ),
        "task": "O'zingizdan yoki oila a'zosidan barcha asosiy o'lchovlarni oling va jadval qilib daftarga yozing. "
                "Har bir o'lchovni ikki marta oling — farq 1 sm dan oshmasin.",
        "video": {"id": "jjKHxvQuRa0", "lang": "uz-latn",
                  "title": "1-dars. O'lchov olish",
                  "channel": "TIKUVCHILIK SIRLARI",
                  "why": "Andoza uchun kerakli o'lchovlarni qayerdan va qanday olishni ko'rsatadi."},
        "quiz": [
            ("Ko'krak aylanasi qayerdan o'lchanadi?", ["Eng bo'rtiq joyidan", "Ko'krak ostidan"], 0),
            ("Bel chizig'ini aniq topish uchun nima qilinadi?", ["Belga ip bog'lanadi", "Taxminan o'lchanadi"], 0),
            ("O'lchayotganda lenta qanday turishi kerak?", ["Qattiq tortilgan", "Tortilmagan, lekin bo'sh ham emas"], 1),
        ],
    },
    {
        "title": "Asos andoza chizish",
        "level": "orta",
        "theory": (
            "Asos andoza — tanangizga mos, bezaksiz oddiy chizma. Barcha fasonlar shu asosdan modellashtiriladi.\n\n"
            "Asos andozada:\n"
            "• Old va orqa bo'lak (odatda yarmi chiziladi, mato buklab bichiladi).\n"
            "• Ko'krak, bel va son chiziqlari.\n"
            "• Erkinlik qo'shimchasi — kiyim tanaga yopishib qolmasligi uchun o'lchovga qo'shiladigan bir necha santimetr.\n\n"
            "Andoza qog'ozda chiziladi (millimetrovka, gazeta yoki oboy qog'ozi). Chizmaga tikuv zaxirasi keyin qo'shiladi."
        ),
        "task": "Videodagi usul bo'yicha o'z o'lchovlaringiz bilan asos andozani qog'ozga chizing. "
                "Har bir chiziq yoniga qaysi o'lchovdan olinganini yozing.",
        "video": {"id": "5lV6ojIdU5k", "lang": "uz-cyrl",
                  "title": "Асос андоза. Энг оддий осон усулда.",
                  "channel": "Tikuvchilik Sanati",
                  "why": "Asos andozani eng oddiy usulda chizishni ko'rsatadi."},
        "quiz": [
            ("Asos andoza nima uchun kerak?", ["Undan turli fasonlar modellashtiriladi", "Faqat bezak uchun"], 0),
            ("Erkinlik qo'shimchasi nima?", ["Kiyim erkin turishi uchun qo'shiladigan santimetrlar", "Tikuv zaxirasi"], 0),
            ("Nega odatda bo'lakning yarmi chiziladi?", ["Qog'oz tejash uchun va mato buklab bichiladi", "Shunchaki odat"], 0),
        ],
    },
    {
        "title": "Vitochkalar (vitochka) va modellashtirish",
        "level": "orta",
        "theory": (
            "Vitochka — matoni uchburchak shaklida tikib, tekis matoni tananing bo'rtiq joylariga (ko'krak, bel, son) moslashtiruvchi chok.\n\n"
            "• Ko'krak vitochkasi — ko'krak bo'rtig'iga qarab yo'naladi, uning uchi bo'rtiqqa 2–3 sm yetmay tugaydi.\n"
            "• Bel vitochkasi — kiyimni belga yopishtiradi.\n\n"
            "Modellashtirishda vitochkani boshqa joyga ko'chirish (masalan, yon chokka) mumkin — fason o'zgaradi, lekin moslik saqlanadi.\n"
            "Vitochka uchini tugun bilan mahkamlang va ko'krak vitochkasini pastga qaratib dazmollang."
        ),
        "task": "Bir parcha matoda 2 ta vitochka tikib mashq qiling: uchi silliq chiqishi kerak (ko'pchimasin). "
                "Asos andozangizda vitochkalar joyini belgilang.",
        "video": {"id": "un9ROeazPyU", "lang": "uz-latn",
                  "title": "Modellashtirish. Vitochkalar haqida",
                  "channel": "Красивая любовь",
                  "why": "Vitochka nima ekanini va modellashtirishda qanday ko'chirilishini tushuntiradi."},
        "quiz": [
            ("Vitochka nima uchun kerak?", ["Matoni tana shakliga moslash uchun", "Bezak uchun"], 0),
            ("Ko'krak vitochkasining uchi qayerda tugaydi?", ["Aynan bo'rtiq ustida", "Bo'rtiqqa 2–3 sm yetmay"], 1),
            ("Vitochkani boshqa joyga ko'chirish mumkinmi?", ["Ha, modellashtirishda", "Yo'q, hech qachon"], 0),
        ],
    },
    {
        "title": "Birinchi kiyim: uyda kiyish uchun oddiy ko'ylak",
        "level": "orta",
        "theory": (
            "Birinchi kiyim uchun oddiy, keng fasonli ko'ylak tanlang: kam bo'lak, vitochkasiz yoki kam vitochkali.\n\n"
            "Tartib:\n"
            "1. Matoni yuvib, dazmollang.\n"
            "2. Andozani ip yo'nalishi bo'yicha (mato chetiga parallel) joylashtiring.\n"
            "3. Andoza atrofiga tikuv zaxirasini (odatda 1–1.5 sm, etakka 3–4 sm) chizib biching.\n"
            "4. Yelka choklari → yon choklar → bo'yin o'mizi → yeng o'mizi → etak.\n"
            "5. Har bir chokdan keyin dazmollang va chetlarini yo'rmang.\n\n"
            "Xato qilsangiz qo'rqmang — chok so'kgich shu uchun bor."
        ),
        "task": "Arzon paxta matodan oddiy uy ko'ylagini tiking. Tayyor ko'ylakni kiyib rasmga oling va "
                "daftarga qaysi bosqich qiyin bo'lganini yozing.",
        "video": {"id": "TOGS8pVavp4", "lang": "uz-latn",
                  "title": "UYDA KIYISH UCHUN KO'YLAK tikishni o'rganish",
                  "channel": "AYOLLAR HUDUDI",
                  "why": "Oddiy uy ko'ylagini bichishdan tikishgacha to'liq ko'rsatadi."},
        "quiz": [
            ("Andoza matoga qanday joylashtiriladi?", ["Ip yo'nalishi bo'yicha, mato chetiga parallel", "Qanday bo'lsa ham"], 0),
            ("Odatdagi tikuv zaxirasi qancha?", ["1–1.5 sm", "10 sm", "Zaxira kerak emas"], 0),
            ("Har bir chokdan keyin nima qilish kerak?", ["Dazmollash", "Yuvish"], 0),
        ],
    },
    {
        "title": "Yubka: tahlamali yubka bichish va tikish",
        "level": "orta",
        "theory": (
            "Yubka — eng oson kiyimlardan biri, bu yerda bel, son o'lchovlari va etak uzunligi kerak.\n\n"
            "Tahlama (skladka) — matoni bir xil oraliqda buklab, belda tikish. Tahlamali yubka uchun mato son aylanasidan "
            "2–3 baravar kengroq olinadi (tahlama chuqurligiga qarab).\n\n"
            "Muhim: tahlamalarni avval to'g'nag'ich bilan belgilab, dazmollab, keyin belbog'ga tiking. "
            "Yubkani kiyish uchun zamok yoki rezinka kerak bo'ladi."
        ),
        "task": "Tahlamalar sonini va chuqurligini hisoblang: bel aylanangizni tahlamalar soniga bo'ling. "
                "Hisobni daftarga yozing va bir parcha matoda 5 ta tahlama qilib dazmollang.",
        "video": {"id": "9JSYLwAKaAI", "lang": "uz-latn",
                  "title": "Tahlamali yubka tikamiz 2-qism. Bichilishi va tikilishi",
                  "channel": "Modern Lady",
                  "why": "Tahlamali yubkaning bichilishi va tikilishini ko'rsatadi."},
        "quiz": [
            ("Tahlamali yubka uchun mato qanday kenglikda olinadi?", ["Son aylanasiga teng", "Son aylanasidan 2–3 baravar keng"], 1),
            ("Tahlamalarni tikishdan oldin nima qilinadi?", ["Belgilanadi va dazmollanadi", "Darhol tikiladi"], 0),
            ("Yubkani kiyish uchun nima kerak bo'ladi?", ["Zamok yoki rezinka", "Hech narsa"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "Yeng bichish va o'miziga tikish",
        "level": "yuqori",
        "theory": (
            "Yeng — eng ko'p xato qilinadigan qism. Yeng boshining (okat) aylanasi yeng o'mizi aylanasidan biroz kattaroq bo'ladi — "
            "bu farq tikishda «yig'ib» moslanadi, shunda yelka chiroyli turadi.\n\n"
            "• Avval yeng choki tikiladi, keyin yeng o'miziga to'g'nag'ich bilan biriktiriladi.\n"
            "• Yeng chokini kiyimning yon chokiga moslang, yeng boshining o'rtasini yelka chokiga.\n"
            "• Avval qo'lda smetka qilib, kiyib ko'ring, keyin mashinada tiking."
        ),
        "task": "Eski kiyimdan yoki arzon matodan bitta yeng bichib, ko'ylakning o'miziga smetka qiling. "
                "Yelka qismida burma qolmasligiga erishing.",
        "video": {"id": "FXcWh5W5vjw", "lang": "uz-latn",
                  "title": "ENG TO'G'RI USULDA Yeng Bichib Tikishni O'rganish",
                  "channel": "Tikuvchilik Sirlari",
                  "why": "Yeng formulasi va o'miziga to'g'ri tikishni tushuntiradi."},
        "quiz": [
            ("Yeng boshi aylanasi o'miz aylanasiga nisbatan qanday?", ["Biroz kattaroq", "Ancha kichik"], 0),
            ("Yeng boshining o'rtasi nimaga moslanadi?", ["Yelka chokiga", "Yon chokka"], 0),
            ("Mashinada tikishdan oldin nima qilish tavsiya etiladi?", ["Smetka qilib kiyib ko'rish", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Zamok (molniya) tikish",
        "level": "yuqori",
        "theory": (
            "Zamok turlari: oddiy (ko'rinadigan), yashirin (potaynoy) va ajraladigan (kurtkalar uchun).\n\n"
            "• Zamok uchun maxsus panja ishlatiladi — u igna zamok tishlariga yaqin yurishiga imkon beradi.\n"
            "• Zamok joyini avval yopishqoq material (dublerin) bilan mustahkamlash mumkin.\n"
            "• Avval to'g'nag'ich yoki smetka bilan joylab, keyin tikiladi.\n"
            "• Zamok uzunligi kiyim ochilishidan 1–2 sm uzunroq bo'lgani qulay."
        ),
        "task": "Bir parcha matoga oddiy zamokni tiking. Zamok tekis yotishi va ochilib-yopilishi qiyin bo'lmasligini tekshiring. "
                "(Video ingliz tilida, harakatlar ko'rinib turadi.)",
        "video": {"id": "JVJeDmtcets", "lang": "en",
                  "title": "How to Sew a Partial Zipper / How to sew a zip collar",
                  "channel": "My sewing tutorial",
                  "why": "Zamokni bosqichma-bosqich tikishni yaqindan ko'rsatadi; o'zbekcha mos video topilmadi."},
        "quiz": [
            ("Zamok tikish uchun qanday panja ishlatiladi?", ["Maxsus zamok panjasi", "Har qanday panja"], 0),
            ("Zamok joyini nima bilan mustahkamlash mumkin?", ["Dublerin bilan", "Yelim bilan"], 0),
            ("Kurtkalarda qanday zamok ishlatiladi?", ["Ajraladigan", "Yashirin"], 0),
        ],
    },
    {
        "title": "Shim uchun asos andoza",
        "level": "yuqori",
        "theory": (
            "Shim andozasi murakkabroq: bel, son aylanasi, o'tirish balandligi (bel chizig'idan o'rindiqqacha), "
            "shim uzunligi va pastki kenglik kerak.\n\n"
            "• Old va orqa bo'laklar har xil: orqa bo'lak o'tirish qismida kengroq va chuqurroq.\n"
            "• O'tirish balandligi noto'g'ri olinsa, shim tortib qoladi yoki osilib turadi.\n"
            "• Avval arzon matodan sinov nusxa (maket) tiking."
        ),
        "task": "O'tirish balandligini o'lchang (stulda tik o'tirib, beldan stulgacha yon tomondan). "
                "Videodagi usulda shim asos andozasini qog'ozga chizing.",
        "video": {"id": "Jj0HATBkQLQ", "lang": "uz-cyrl",
                  "title": "Классик Шим Учун Асос Андоза Чизиш",
                  "channel": "Tikuvchilik Sirlari",
                  "why": "Klassik shim asos andozasini o'lchovlardan chizishni ko'rsatadi."},
        "quiz": [
            ("Shimning qaysi bo'lagi o'tirish qismida kengroq?", ["Orqa", "Old"], 0),
            ("O'tirish balandligi qanday o'lchanadi?", ["Stulda o'tirib, beldan o'rindiqqacha", "Tik turib, oyoq uzunligi"], 0),
            ("Qimmat matodan oldin nima tikish tavsiya etiladi?", ["Arzon matodan sinov nusxa", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Shim bichishdagi xatolar va ularni tuzatish",
        "level": "yuqori",
        "theory": (
            "Ko'p uchraydigan muammolar:\n"
            "• Old tomonda qiyshiq burmalar — o'tirish chizig'i noto'g'ri.\n"
            "• Orqada ortiqcha mato osilib turadi — orqa o'tirish chizig'i chuqur.\n"
            "• Shim oyoqda buriladi — mato ip yo'nalishiga qarshi bichilgan.\n\n"
            "Har doim sinov nusxada kiyib, muammo joyini to'g'nag'ich bilan belgilab, andozaga tuzatish kiriting."
        ),
        "task": "Sinov shimingizni (yoki eski shimni) kiyib, oynada 3 tomondan ko'ring. Burma va tortilish joylarini "
                "to'g'nag'ich bilan belgilab, sabablarini daftarga yozing.",
        "video": {"id": "soVAtm_NGyg", "lang": "uz-cyrl",
                  "title": "Шим Бичишдаги Хатолар!",
                  "channel": "Tikuvchilik Sirlari",
                  "why": "Shim bichishdagi odatiy xatolarni va tuzatish yo'llarini ko'rsatadi."},
        "quiz": [
            ("Shim oyoqda burilsa, sababi ko'pincha nima?", ["Ip yo'nalishiga qarshi bichilgan", "Ip rangi"], 0),
            ("Muammo joylarini qanday belgilaymiz?", ["Kiyib, to'g'nag'ich bilan", "Taxminan"], 0),
            ("Tuzatish qayerga kiritiladi?", ["Andozaga", "Faqat tayyor shimga"], 0),
        ],
    },
    {
        "title": "Mashinani sozlash: tish va chok sifati",
        "level": "yuqori",
        "theory": (
            "Tajribali tikuvchi mashinasining oddiy sozlamalarini o'zi qila oladi:\n"
            "• Ip taranglash — yuqori va pastki ip chokning o'rtasida uchrashishi kerak.\n"
            "• Tish balandligi — mato bir tekis surilishi uchun.\n"
            "• Panja bosimi — yupqa va qalin matoga qarab.\n\n"
            "Muhim: murakkab ta'mirni (vaqt sozlamasi, motor) usta qilgani ma'qul. "
            "Har bir sozlashdan oldin mashinani tokdan uzing va o'zgartirishni yozib qo'ying — kerak bo'lsa qaytarasiz."
        ),
        "task": "Bir parcha matoga chok tikib, ikki tomondan qarang. Ip tugunlari qaysi tomonda ko'rinadi? "
                "Shunga qarab yuqori ip taranglashini ozgina o'zgartirib, natijani daftarga yozing.",
        "video": {"id": "Qmkf_Rju6mY", "lang": "uz-latn",
                  "title": "TIKUV MASHINKA TUZATISH (nastroyka) SOZLASH tish sozlamasi",
                  "channel": "Mokkiuz",
                  "why": "Tish sozlamasini qanday tekshirish va sozlashni ko'rsatadi."},
        "quiz": [
            ("To'g'ri chokda yuqori va pastki ip qayerda uchrashadi?", ["Matoning o'rtasida", "Matoning ustida"], 0),
            ("Sozlashdan oldin nima qilish kerak?", ["Mashinani tokdan uzish", "Hech narsa"], 0),
            ("Motor ta'mirini kim qilgani ma'qul?", ["Usta", "Har kim"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: o'z andozangiz bilan kostyum",
        "level": "yuqori",
        "theory": (
            "Endi siz o'lchov olish, asos andoza, vitochka, yeng, zamok va kiyimni yig'ishni bilasiz. "
            "Yakuniy loyiha — erkin andoza asosida kostyum yoki ko'ylak-yubka to'plami.\n\n"
            "Reja:\n"
            "1. Fason tanlang va rasmini chizing.\n"
            "2. Asos andozadan modellashtiring.\n"
            "3. Mato miqdorini hisoblang (mato eni bo'yicha bo'laklarni qog'ozda joylashtirib ko'ring).\n"
            "4. Avval sinov nusxa, keyin asl matodan tiking.\n\n"
            "Tayyor ishingizni oila va do'stlaringizga ko'rsating — bu sizning birinchi portfolioingiz."
        ),
        "task": "Yakuniy kiyimni tiking va 3 tomondan rasmga oling. Buyurtmalar doskasida o'z xizmatingizni taklif qilishda "
                "shu rasmlardan foydalanishingiz mumkin.",
        "video": {"id": "754J0PT6T2U", "lang": "uz-latn",
                  "title": "Kostyum bichish! Erkin andoza asos !",
                  "channel": "Muqaddas Komilova",
                  "why": "Erkin andoza asosida kostyum bichishni ko'rsatadi — yakuniy loyiha uchun mos."},
        "quiz": [
            ("Mato miqdorini qanday aniqlaymiz?", ["Bo'laklarni mato eni bo'yicha joylashtirib", "Taxminan 5 metr olamiz"], 0),
            ("Asl matodan oldin nima tikiladi?", ["Sinov nusxa", "Hech narsa"], 0),
            ("Fasonni nimadan modellashtiramiz?", ["Asos andozadan", "Tayyor kiyimdan nusxa ko'chirib"], 0),
        ],
    },
]
