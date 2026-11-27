"""Xattotlik: arab yozuvi va nasx xati - harflardan tayyor lavhagacha.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida: arab harflari darsi va
nasx xatining 1-2-darslari. Qolganlari ingliz tilida (harakatlar ko'rinib turadi).
Nuqta o'lchovlari maktabga qarab farq qiladi - darsda "taxminan" deb berilgan.
Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "xattotlik",
    "name": "Xattotlik",
    "description": "Arab harflaridan boshlab nasx xatida chiroyli yozish va devorga osiladigan lavha tayyorlashgacha.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Arab harflari bilan tanishuv",
        "level": "boshlangich",
        "theory": (
            "Xattotlik — chiroyli yozish san'ati. Arab xattotligida yozish o'ngdan chapga bo'ladi.\n\n"
            "Asosiy bilimlar:\n"
            "• Arab alifbosida 28 harf bor. Ko'p harflar so'zdagi o'rniga qarab (boshida, o'rtasida, oxirida, alohida) shaklini o'zgartiradi.\n"
            "• Ba'zi harflar faqat nuqtalari bilan farq qiladi (masalan, ب ت ث).\n"
            "• Oltita harf (ا د ذ ر ز و) keyingi harf bilan qo'shilmaydi.\n\n"
            "Xattotlikni boshlash uchun arab tilini to'liq bilish shart emas, lekin harflarni tanish va o'qiy olish kerak. "
            "Shuning uchun birinchi dars — harflar bilan tanishuv."
        ),
        "task": "Alifboning 28 harfini daftarga oddiy ruchka bilan 3 martadan yozing. Faqat nuqtalari bilan farq qiladigan "
                "harflar guruhlarini alohida belgilab chiqing.",
        "video": {"id": "ygJlc-i118c", "lang": "uz-latn",
                  "title": "ARAB TILIDA YOZISH VA O'QISH 1-DARS / MUALLIMI SONIY 1-DARS UZBEK TILIDA",
                  "channel": "Muallimi Soniy",
                  "why": "O'zbek tilida arab harflarini yozish va o'qishni noldan boshlaydi."},
        "quiz": [
            ("Arab yozuvi qaysi tomonga yoziladi?", ["Chapdan o'ngga", "O'ngdan chapga"], 1),
            ("Arab alifbosida nechta harf bor?", ["28", "33", "26"], 0),
            ("Harf shakli nimaga qarab o'zgaradi?", ["So'zdagi o'rniga", "Rangiga"], 0),
        ],
    },
    {
        "title": "Xattotlik nima: xat turlari va asboblar",
        "level": "boshlangich",
        "theory": (
            "Asosiy xat turlari: nasx (kitob xati, aniq va o'qilishi oson), suls (yirik, bezakli), ta'liq/nasta'liq "
            "(Markaziy Osiyoda keng tarqalgan), riq'a (tez yoziladigan), kufiy (burchakli).\n\n"
            "Boshlovchilarga odatda NASX tavsiya qilinadi: shakllari aniq qoidaga bo'ysunadi.\n\n"
            "Asboblar:\n"
            "• Qalam — qamish yoki bambukdan kesiladi. Boshida kalligrafiya markeri yoki yassi uchli ruchka ham bo'ladi.\n"
            "• Siyoh — maxsus xattotlik siyohi yoki tushь.\n"
            "• Qog'oz — silliq, siyohni yoymaydigan (masalan, qalinroq ofset yoki maxsus qog'oz).\n"
            "• Siyohdon ichiga ipak yoki paxta tolasi (liqa) solinadi — qalamga siyoh bir tekis olinadi."
        ),
        "task": "Xat turlarining rasmlarini (kitob yoki internetdan) topib, nasx va nasta'liqni solishtiring: farqini 3 jumlada yozing. "
                "Asboblar ro'yxatini tuzib, narxini aniqlang.",
        "video": {"id": "8qqTDBfJe2o", "lang": "en",
                  "title": "1# Arabic Calligraphy Course for Beginners | Learn Arabic Calligraphy Step by Step",
                  "channel": "Marias Art",
                  "why": "Xattotlik asoslari, xat turlari va asboblar bilan tanishtiradi; o'zbekcha mos video topilmadi."},
        "quiz": [
            ("Boshlovchilarga odatda qaysi xat tavsiya qilinadi?", ["Nasx", "Kufiy"], 0),
            ("An'anaviy qalam nimadan kesiladi?", ["Qamish yoki bambukdan", "Temirdan"], 0),
            ("Siyohdonga nima uchun tola (liqa) solinadi?", ["Qalamga siyoh bir tekis olinishi uchun", "Bezak uchun"], 0),
        ],
    },
    {
        "title": "Qalam kesish",
        "level": "boshlangich",
        "theory": (
            "Qalamning uchi qanday kesilgani — xatning sifatiga bevosita ta'sir qiladi.\n\n"
            "Umumiy tartib:\n"
            "1. Quruq, to'g'ri qamish yoki bambuk tanlang.\n"
            "2. O'tkir pichoq bilan uchini qiyalatib ochiladi.\n"
            "3. O'rtasidan ingichka yoriq (shaq) ochiladi — siyoh shu yoriqdan oqadi.\n"
            "4. Uchi qiya burchak ostida kesiladi (nasx uchun odatda o'ngga qiya).\n\n"
            "XAVFSIZLIK: pichoqni o'zingizdan tashqariga qaratib kesing, qamishni qattiq taglik ustida ushlang.\n"
            "Boshida tayyor qalam yoki yassi uchli kalligrafiya ruchkasi bilan mashq qilish ham mumkin."
        ),
        "task": "Bitta qalam kesing (yoki tayyor qalam/marker oling). Qog'ozga 20 ta qiya chiziq tortib, qalin va ingichka "
                "chiziqlar chiqishini tekshiring.",
        "video": {"id": "Lo8WS63YS5s", "lang": "en",
                  "title": "How to cut a Qalam for Arabic calligraphy | A step by step guide",
                  "channel": "Lina Atiq",
                  "why": "Qalam kesishni bosqichma-bosqich, yaqindan ko'rsatadi."},
        "quiz": [
            ("Qalamning o'rtasidagi yoriq nima uchun kerak?", ["Siyoh oqishi uchun", "Bezak uchun"], 0),
            ("Pichoqni qanday tutish kerak?", ["O'zimizdan tashqariga qaratib", "O'zimizga qaratib"], 0),
            ("Boshida tayyor qalam ishlatsa bo'ladimi?", ["Ha", "Yo'q, hech qachon"], 0),
        ],
    },
    {
        "title": "Qalamni ushlash va asosiy harakatlar",
        "level": "boshlangich",
        "theory": (
            "Qalam qog'ozga nisbatan doim BIR XIL burchakda tutiladi — qalinlik farqi qo'l harakatidan emas, shu burchakdan keladi.\n\n"
            "• Qalamni barmoqlar bilan yengil ushlang, qo'lni zo'riqtirmang.\n"
            "• Harakat yelkadan va bilakdan bo'lsin, faqat barmoqdan emas.\n"
            "• Siyohni ozgina oling, ortiqchasini siyohdon chetiga artib tashlang.\n"
            "• Avval oddiy mashqlar: gorizontal, vertikal, qiya chiziqlar va nuqta (romb shaklidagi iz).\n\n"
            "Nuqta (romb) — o'lchov birligi: harflar balandligi va kengligi nuqtalar soni bilan o'lchanadi."
        ),
        "task": "Bir varaq qog'ozni chiziqlar va nuqtalar bilan to'ldiring: har bir nuqta bir xil o'lchamda chiqishiga harakat qiling.",
        "video": {"id": "GfL1gyb0uf4", "lang": "en",
                  "title": "How to do Arabic Calligraphy with Qalam.",
                  "channel": "Strokes by Zainab",
                  "why": "Qalamni ushlash va u bilan yozishni amalda ko'rsatadi."},
        "quiz": [
            ("Qalam qanday burchakda tutiladi?", ["Doim bir xil burchakda", "Har harfda boshqacha"], 0),
            ("Harakat qayerdan bo'ladi?", ["Yelka va bilakdan", "Faqat barmoqdan"], 0),
            ("Harflar nima bilan o'lchanadi?", ["Nuqtalar (romb) soni bilan", "Santimetr bilan"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Nasx xati: 1-dars",
        "level": "orta",
        "theory": (
            "Nasx — eng aniq va o'qilishi oson xat. Kitoblar va Qur'on nusxalari ko'pincha shu xatda yozilgan.\n\n"
            "Nasxning xususiyatlari:\n"
            "• Harflar asosiy chiziq (satr) ustida turadi; ba'zilari (masalan, ر و ن) pastga tushadi.\n"
            "• Alif — tik chiziq; uning balandligi o'lchov asosi (nasxda taxminan 5 nuqta atrofida, maktabga qarab farq qiladi).\n"
            "• Harflar mutanosib: hamma harf alif balandligiga nisbatan o'lchanadi.\n\n"
            "Mashq uchun qog'ozga ingichka qalam bilan satr chizig'ini torting va alif balandligini nuqtalar bilan belgilab oling."
        ),
        "task": "Videodagi birinchi harflarni har biridan bir qator (10–15 marta) yozing. Eng yaxshi chiqqanini doira ichiga oling.",
        "video": {"id": "sWvKtHCst3I", "lang": "uz-latn",
                  "title": "naskh script-1 | nasx xati 1-dars",
                  "channel": "Arabic calligraphy",
                  "why": "O'zbek tilida nasx xatining 1-darsi, qalamda yozish (tilni tekshiring)."},
        "quiz": [
            ("Nasx xatining asosiy xususiyati?", ["Aniq va o'qilishi oson", "Burchakli va bezakli"], 0),
            ("Harflar nimaga nisbatan o'lchanadi?", ["Alif balandligiga", "Qog'oz kengligiga"], 0),
            ("Mashqdan oldin qog'ozga nima chiziladi?", ["Satr chizig'i va nuqta belgilari", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Nasx xati: 2-dars",
        "level": "orta",
        "theory": (
            "Ikkinchi darsda yangi harflar va ularning qo'shilishi o'rganiladi.\n\n"
            "Maslahatlar:\n"
            "• Har bir harfni avval alohida, keyin so'z boshida, o'rtasida va oxirida yozing.\n"
            "• Qo'shimcha chiziqlarni (masalan, ب ning asosi) bitta harakat bilan, to'xtamasdan torting.\n"
            "• Nuqtalarni harf yozilgandan keyin qo'ying — ular harfning o'lchamiga mos bo'lsin.\n"
            "• Har kuni 20–30 daqiqa muntazam mashq — haftada bir marta 3 soatdan ko'ra foydaliroq."
        ),
        "task": "2-darsdagi harflarni 4 xil holatda (alohida, boshida, o'rtasida, oxirida) yozing. Bir hafta davomida har kuni "
                "20 daqiqa mashq qilib, 1-kun va 7-kun ishlaringizni solishtiring.",
        "video": {"id": "VlkBhNdpOV4", "lang": "uz-latn",
                  "title": "naskh script-2 | nasx xati 2-dars",
                  "channel": "Arabic calligraphy",
                  "why": "O'zbek tilida nasx xatining davomi (tilni tekshiring)."},
        "quiz": [
            ("Nuqtalar qachon qo'yiladi?", ["Harf yozilgandan keyin", "Harfdan oldin"], 0),
            ("Qaysi mashq foydaliroq?", ["Har kuni 20–30 daqiqa", "Haftada bir marta 3 soat"], 0),
            ("Harfni qaysi holatlarda yozib mashq qilamiz?", ["Alohida, boshida, o'rtasida, oxirida", "Faqat alohida"], 0),
        ],
    },
    {
        "title": "Alif va Bo: nuqta o'lchov tizimi",
        "level": "orta",
        "theory": (
            "Alif va bo (ب) — nasxning poydevori. Ularni to'g'ri yozsangiz, boshqa harflar ham oson bo'ladi.\n\n"
            "• Alif: yuqoridan pastga bitta ishonchli harakat, yuqori qismi biroz qalinroq boshlanib, pastga ingichkalashadi.\n"
            "• Bo: gorizontal asos — uzunligi nuqtalar bilan o'lchanadi, ikki uchi yengil ko'tariladi, nuqtasi ostida.\n"
            "• Har bir harfning o'lchamini qog'ozga nuqtalar zinapoyasi (romb ustiga romb) chizib tekshiring.\n\n"
            "Ustoz namunasini (mashq varag'i) qo'yib, ustidan yoki yonidan nusxa ko'chirish — an'anaviy o'rganish usuli."
        ),
        "task": "Nuqta zinapoyasini chizib, alif va bo ni 30 martadan yozing. Har birini zinapoya bilan solishtirib, o'lchami "
                "to'g'ri chiqqanlarini belgilang.",
        "video": {"id": "WFG5RyksLzo", "lang": "en",
                  "title": "Arabic Calligraphy Course / Naskh Script Lesson 1: Alef and Ba'a",
                  "channel": "Calligrapher's Diaries",
                  "why": "Alif va bo ni nuqta o'lchovi bilan batafsil tushuntiradi."},
        "quiz": [
            ("Nasxning poydevori qaysi harflar?", ["Alif va bo", "Kof va lom"], 0),
            ("Harf o'lchamini qanday tekshiramiz?", ["Nuqtalar zinapoyasi bilan", "Ko'z bilan"], 0),
            ("An'anaviy o'rganish usuli qanday?", ["Ustoz namunasidan nusxa ko'chirish", "Faqat o'zicha yozish"], 0),
        ],
    },
    {
        "title": "Butun alifbo mashqi",
        "level": "orta",
        "theory": (
            "Endi barcha harflarni ketma-ket mashq qilish vaqti.\n\n"
            "• Harflarni shakli o'xshash guruhlarga bo'lib o'rganing: (ب ت ث ن ي), (ج ح خ), (د ذ), (ر ز), (س ش), (ص ض), (ط ظ), (ع غ), (ف ق).\n"
            "• Har guruhda bitta harfni yaxshi o'rgansangiz, qolganlari faqat nuqta bilan farq qiladi.\n"
            "• Xatolarni o'zingiz ko'rish uchun yozganingizni 1–2 kundan keyin qayta ko'ring yoki teskari tomondan (yorug'likka tutib) qarang.\n"
            "• Boshqalar bilan ishlaringizni bo'lishing va fikr so'rang."
        ),
        "task": "Butun alifboni guruhlarga bo'lib, toza varaqqa chiroyli yozing. Bu sizning birinchi «mashq varag'ingiz» — rasmga oling.",
        "video": {"id": "um3NbsiECqQ", "lang": "en",
                  "title": "Arabic Calligraphy Alphabet for Beginners Lesson 1 | Step by Step Practice",
                  "channel": "Kashia Naz Calligraphy",
                  "why": "Alifbo harflarini bosqichma-bosqich mashq qildiradi."},
        "quiz": [
            ("Harflarni qanday o'rgangan qulay?", ["O'xshash shakl guruhlari bo'yicha", "Tasodifiy tartibda"], 0),
            ("Bir guruhdagi harflar ko'pincha nimasi bilan farq qiladi?", ["Nuqtalari bilan", "Rangi bilan"], 0),
            ("Xatoni ko'rishning bir usuli?", ["1–2 kundan keyin qayta ko'rish", "Hech qachon qaramaslik"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "So'zlarni birlashtirish va satr mashqi",
        "level": "yuqori",
        "theory": (
            "Harflarni so'zga birlashtirish — alohida mahorat.\n\n"
            "• Harflar orasidagi masofa va qo'shilish chiziqlari bir xil bo'lsin.\n"
            "• So'zlar orasidagi bo'shliq harflar orasidagidan kattaroq bo'ladi.\n"
            "• Butun satr bitta chiziq ustida, bir xil balandlikda tursin.\n"
            "• Uzunroq matndan oldin qisqa so'zlar va iboralar bilan mashq qiling (masalan, ismlar)."
        ),
        "task": "O'z ismingizni va oila a'zolaringiz ismlarini nasx xatida yozing. Har birini 5 marta yozib, eng yaxshisini tanlang.",
        "video": {"id": "lUaoVia8yEc", "lang": "en",
                  "title": "Arabic Calligraphy Course / Naskh Script Practice",
                  "channel": "Calligrapher's Diaries",
                  "why": "Nasx xatida harflarni birlashtirib mashq qilishni ko'rsatadi."},
        "quiz": [
            ("So'zlar orasidagi bo'shliq qanday bo'ladi?", ["Harflar orasidagidan kattaroq", "Umuman bo'lmaydi"], 0),
            ("Satr qanday turishi kerak?", ["Bitta chiziq ustida, bir xil balandlikda", "To'lqinsimon"], 0),
            ("Uzun matndan oldin nima bilan mashq qilamiz?", ["Qisqa so'z va ismlar bilan", "Butun kitob bilan"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: devor lavhasi va sotish",
        "level": "yuqori",
        "theory": (
            "Xattotlik asari — qadrli sovg'a: ism, duo, hikmatli so'z yozilgan lavha.\n\n"
            "Lavha tayyorlash:\n"
            "1. Matnni tanlang va qoralama qog'ozda bir necha kompozitsiya sinab ko'ring.\n"
            "2. Yaxshi qog'ozga ko'chiring, chetlariga bo'sh joy qoldiring.\n"
            "3. Siyoh to'liq qurigach, ramkaga soling (oynali ramka changdan saqlaydi).\n\n"
            "Muhim:\n"
            "• Diniy matn (oyat, duo) yozganda imlosi va harakatlari to'g'riligini bilimli kishiga tekshirtiring va asarga hurmat bilan munosabatda bo'ling.\n"
            "• Buyurtmada matnni mijoz bilan yozma kelishib oling.\n"
            "• Narx: qog'oz, siyoh, ramka va ko'p soatlik mehnatingizni /kalkulyator bo'limida hisoblang."
        ),
        "task": "Bitta kichik lavha tayyorlang (ism yoki qisqa ibora), ramkaga soling va rasmga oling. Buyurtmalar doskasida "
                "ism yozish xizmatini taklif qilish uchun narx belgilang.",
        "video": {"id": "C4fcTLlQkXs", "lang": "en",
                  "title": "Master Arabic Calligraphy: NASKH Tutorial for beginners",
                  "channel": "Art with Saadya",
                  "why": "Nasxda to'liq yozuvni tayyorlashni ko'rsatadi — yakuniy loyiha uchun."},
        "quiz": [
            ("Diniy matn yozganda nima qilinadi?", ["Imlosi bilimli kishiga tekshirtiriladi", "Hech narsa"], 0),
            ("Lavhani qachon ramkaga solamiz?", ["Siyoh to'liq qurigach", "Darhol"], 0),
            ("Buyurtmada matn qanday kelishiladi?", ["Yozma ravishda", "Og'zaki, taxminan"], 0),
        ],
    },
]
