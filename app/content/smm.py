"""SMM: ijtimoiy tarmoqlarda mahsulotni ko'rsatish va mijoz topish (Telegram, Instagram).

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. Barcha 10 ta video o'zbek tilida.
Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "smm",
    "name": "SMM: ijtimoiy tarmoqlarda sotish",
    "description": "SMM asoslari, strategiya, kontent reja, telefonda rasm va video, Telegram kanal va Instagram orqali sotish.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "SMM nima?",
        "level": "boshlangich",
        "theory": (
            "SMM (Social Media Marketing) — ijtimoiy tarmoqlar (Telegram, Instagram, TikTok va boshqalar) orqali mahsulot yoki xizmatni tanitish va sotish.\n\n"
            "SMM ikki yo'nalishda foydali:\n"
            "• O'z mahsulotingizni (tikuvchilik, tort, taqinchoq) sotish.\n"
            "• Boshqalarning sahifasini yuritib, SMM mutaxassisi sifatida daromad topish.\n\n"
            "Asosiy tushunchalar: auditoriya (kimga sotyapmiz), kontent (nima joylaymiz), faollik (izoh, layk, ulashish), "
            "konversiya (obunachi xaridorga aylanishi)."
        ),
        "task": "O'zingiz yoqtirgan 3 ta biznes sahifasini (Telegram yoki Instagram) tanlang. Har biri kimga mo'ljallangan va qanday kontent joylashini yozing.",
        "video": {"id": "nUn9bS_nmO4", "lang": "uz-latn",
                  "title": "SMM nima? 1-dars / SMM start bepul kurs",
                  "channel": "Space Academy",
                  "why": "O'zbek tilida bepul SMM start kursining 1-darsi."},
        "quiz": [
            ("SMM nima?", ["Ijtimoiy tarmoqlar orqali marketing", "Telefon ta'miri"], 0),
            ("Auditoriya nima?", ["Mahsulot mo'ljallangan odamlar", "Rasm o'lchami"], 0),
            ("Konversiya nima?", ["Obunachining xaridorga aylanishi", "Layklar soni"], 0),
        ],
    },
    {
        "title": "SMM asoslari va platformalar",
        "level": "boshlangich",
        "theory": (
            "Har bir platformaning o'z xususiyati bor:\n"
            "• Telegram — O'zbekistonda juda keng tarqalgan; kanal (e'lonlar), guruh (muhokama) va bot (avtomatik javob) bor.\n"
            "• Instagram — rasm va qisqa video (Reels) uchun; vizual mahsulotlar (kiyim, tort, taqinchoq) uchun qulay.\n"
            "• TikTok — qisqa videolar, yosh auditoriya.\n\n"
            "Boshlovchiga maslahat: hammasini birdan boshlamang. Auditoriyangiz qayerda bo'lsa, o'sha 1–2 platformadan boshlang."
        ),
        "task": "Mahsulotingiz uchun qaysi 1–2 platforma mos ekanini tanlang va nima uchunligini 3 jumlada yozing.",
        "video": {"id": "-RoWfUxCraI", "lang": "uz-latn",
                  "title": "SMM (Social Media Marketing). 1-dars",
                  "channel": "Kasana uz",
                  "why": "O'zbek tilida SMM tushunchasi bilan tanishtiradi."},
        "quiz": [
            ("Vizual mahsulotlar uchun qaysi platforma qulay?", ["Instagram", "Hech biri"], 0),
            ("Telegramda avtomatik javob nima bilan qilinadi?", ["Bot bilan", "Kanal bilan"], 0),
            ("Boshlovchi nechta platformadan boshlagani ma'qul?", ["1–2 ta", "Hammasidan birdan"], 0),
        ],
    },
    {
        "title": "SMM strategiyasi",
        "level": "boshlangich",
        "theory": (
            "Strategiya — «kimga, nima, qachon va nima uchun» degan savollarga javob.\n\n"
            "1. Maqsad: masalan, oyiga 10 ta buyurtma.\n"
            "2. Auditoriya: yoshi, qayerda yashaydi, nima qiziqtiradi, qanday muammosi bor.\n"
            "3. Raqobatchilar: ular nima qilyapti, siz nima bilan farq qilasiz.\n"
            "4. Kontent yo'nalishlari: mahsulot, jarayon, mijoz fikrlari, foydali maslahatlar.\n"
            "5. Natijani o'lchash: obunachilar, xabarlar, buyurtmalar soni."
        ),
        "task": "O'z mahsulotingiz uchun bir sahifalik strategiya yozing: maqsad, auditoriya tavsifi, 2 ta raqobatchi va sizning farqingiz.",
        "video": {"id": "bN7WAkffoM4", "lang": "uz-latn",
                  "title": "SMM'da strategiya tuzish / SMM Start kursi / 3-dars",
                  "channel": "Space Academy",
                  "why": "O'zbek tilida SMM strategiyasini tuzishni tushuntiradi."},
        "quiz": [
            ("Strategiya qaysi savollarga javob beradi?", ["Kimga, nima, qachon, nima uchun", "Faqat narx"], 0),
            ("Natijani nima bilan o'lchaymiz?", ["Obunachi, xabar, buyurtma soni", "O'lchamaymiz"], 0),
            ("Raqobatchini nima uchun o'rganamiz?", ["O'z farqimizni topish uchun", "Nusxa ko'chirish uchun"], 0),
        ],
    },
    {
        "title": "Kontent turlari",
        "level": "boshlangich",
        "theory": (
            "Faqat «sotib oling» deb yozish odamlarni zeriktiradi. Turli kontent kerak:\n"
            "• Sotuvchi — mahsulot, narx, qanday buyurtma berish.\n"
            "• Foydali — maslahatlar (masalan, «ko'ylakni qanday yuvish kerak»).\n"
            "• Jarayon — ish qanday qilinishi (odamlar buni juda yoqtiradi).\n"
            "• Ishonch — mijoz fikrlari, tayyor ishlar rasmlari.\n"
            "• Ko'ngilochar/shaxsiy — siz haqingizda, ish joyingiz.\n\n"
            "Umumiy qoida: sotuvchi postlar boshqa postlar orasida bo'lsin, faqat ulardan iborat bo'lmasin."
        ),
        "task": "Har bir kontent turidan bittadan post g'oyasini yozing (jami 5 ta).",
        "video": {"id": "ReXB7BkhByY", "lang": "uz-latn",
                  "title": "SMM (Social Media Marketing). 2-dars",
                  "channel": "Kasana uz",
                  "why": "O'zbek tilida SMM strategiyasi va kontent turlarini tushuntiradi."},
        "quiz": [
            ("Faqat sotuvchi postlar joylansa nima bo'ladi?", ["Odamlar zerikadi", "Sotuv oshadi"], 0),
            ("Jarayon kontenti nima?", ["Ish qanday qilinishini ko'rsatish", "Narx ro'yxati"], 0),
            ("Ishonch kontentiga nima kiradi?", ["Mijoz fikrlari va tayyor ishlar", "Reklama"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Kontent reja tuzish",
        "level": "orta",
        "theory": (
            "Kontent reja — qaysi kuni qanday post joylashingizning jadvali.\n\n"
            "• Haftasiga nechta post qila olishingizni realistik belgilang (masalan, 3–4 ta) — muntazamlik ko'plikdan muhimroq.\n"
            "• Jadvalda: sana, platforma, kontent turi, mavzu, rasm/video, matn, holat (tayyor/tayyor emas).\n"
            "• Bayramlar va mavsumni hisobga oling (8-mart, Navro'z, maktab mavsumi, to'ylar).\n"
            "• Postlarni oldindan tayyorlab qo'ysangiz, ish kunlari stress kam bo'ladi."
        ),
        "task": "Keyingi 2 hafta uchun kontent reja tuzing (jadval shaklida): kamida 6 ta post, har xil turlardan.",
        "video": {"id": "dC2k4Y2c3U8", "lang": "uz-latn",
                  "title": "Kontent reja / SMM Start kursi / 6-dars",
                  "channel": "Space Academy",
                  "why": "O'zbek tilida kontent va kontent rejani tushuntiradi."},
        "quiz": [
            ("Nima muhimroq?", ["Muntazamlik", "Kuniga 10 ta post"], 0),
            ("Kontent rejaga nima kiradi?", ["Sana, platforma, tur, mavzu, matn", "Faqat sana"], 0),
            ("Rejada nimani hisobga olish kerak?", ["Bayram va mavsumlarni", "Hech narsani"], 0),
        ],
    },
    {
        "title": "Kontent reja amaliyoti",
        "level": "orta",
        "theory": (
            "Rejani hayotga tatbiq etish:\n"
            "• Bir kunni «kontent kuni» qiling: bir haftalik rasm va videolarni bir yo'la oling.\n"
            "• Post matni: birinchi qatorda e'tiborni torting, keyin foyda, oxirida aniq harakat («Buyurtma uchun @... ga yozing»).\n"
            "• Auditoriyaning savollari — eng yaxshi mavzular manbai.\n"
            "• Har oy oxirida qaysi postlar ko'proq javob olganini ko'ring va rejani shunga qarab o'zgartiring."
        ),
        "task": "Kontent rejangizdagi 3 ta postni to'liq tayyorlang (rasm + matn). Matnda e'tibor tortuvchi birinchi qator va aniq harakat bo'lsin.",
        "video": {"id": "rGtTko9GL0c", "lang": "uz-latn",
                  "title": "Kontent reja | Azizbek Umaraliyev",
                  "channel": "Marketing Club",
                  "why": "O'zbek tilida auditoriyaga mos kontent tuzishni amaliy tushuntiradi."},
        "quiz": [
            ("Post matni qanday tugaydi?", ["Aniq harakat chaqirig'i bilan", "Hech narsa bilan"], 0),
            ("Mavzular uchun yaxshi manba?", ["Auditoriya savollari", "Tasodifiy g'oyalar"], 0),
            ("Rejani qachon qayta ko'rib chiqamiz?", ["Har oy oxirida natijaga qarab", "Hech qachon"], 0),
        ],
    },
    {
        "title": "Telefonda chiroyli suratga olish",
        "level": "orta",
        "theory": (
            "Yaxshi rasm uchun qimmat kamera shart emas.\n\n"
            "• Yorug'lik: deraza yonida, kunduzgi tabiiy yorug'lik eng yaxshisi. To'g'ridan-to'g'ri quyosh emas, yoyilgan yorug'lik.\n"
            "• Fon: oddiy, tinch (oq mato, yog'och stol). Ortiqcha narsalarni olib tashlang.\n"
            "• Linzani artib oling.\n"
            "• Kompozitsiya: kamerada «to'r» (setka)ni yoqing; mahsulotni markazga yoki chiziqlar kesishmasiga qo'ying.\n"
            "• Bir mahsulotni turli burchakdan oling: umumiy, yaqindan (detal), qo'lda yoki ishlatilayotgan holda.\n"
            "• Rasmni haddan tashqari filtrlamang — mijoz mahsulotni haqiqiy rangida ko'rishi kerak."
        ),
        "task": "Bitta mahsulotni 5 xil usulda (umumiy, yaqindan, qo'lda, boshqa fon, boshqa burchak) suratga oling. Eng yaxshisini tanlang va nima uchunligini yozing.",
        "video": {"id": "PDsKbyLuVlY", "lang": "uz-latn",
                  "title": "Telefonga Chiroyli Suratga Olish Sirlari? 1-dars",
                  "channel": "Coozin Education uz",
                  "why": "O'zbek tilida telefonda chiroyli suratga olish sirlarini o'rgatadi."},
        "quiz": [
            ("Eng yaxshi yorug'lik qaysi?", ["Deraza yonidagi kunduzgi yorug'lik", "Qorong'i xona"], 0),
            ("Rasmni kuchli filtrlash nima uchun yomon?", ["Mijoz haqiqiy rangni ko'rmaydi", "Yomon emas"], 0),
            ("Kompozitsiya uchun kamerada nima yoqiladi?", ["To'r (setka)", "Chiroq"], 0),
        ],
    },
    {
        "title": "Telefonda video montaj (Reels va qisqa videolar)",
        "level": "orta",
        "theory": (
            "Qisqa videolar ko'proq odamga yetib boradi.\n\n"
            "• Vertikal (9:16) formatda oling.\n"
            "• Birinchi 2–3 soniyada qiziqtiring: natijani yoki eng chiroyli lahzani boshida ko'rsating.\n"
            "• Qisqa: 15–30 soniya ko'pincha yetarli.\n"
            "• Matn yozuvlari qo'shing — ko'p odam videoni ovozsiz ko'radi.\n"
            "• Musiqa: platformaning o'z kutubxonasidagi musiqadan foydalaning — boshqa birovning musiqasi mualliflik huquqi sababli o'chirilishi mumkin."
        ),
        "task": "Mahsulotingiz tayyorlanish jarayoni haqida 15–30 soniyalik vertikal video oling va montaj qiling: boshida natija, matn yozuvlari bilan.",
        "video": {"id": "lx32cnX6iB4", "lang": "uz-latn",
                  "title": "Telefonda Videolarni Qanday Montaj Qilish Mumkin? 6-dars",
                  "channel": "Coozin Education uz",
                  "why": "O'zbek tilida telefonda video montajni o'rgatadi."},
        "quiz": [
            ("Qisqa video qanday formatda olinadi?", ["Vertikal (9:16)", "Gorizontal"], 0),
            ("Birinchi 2–3 soniyada nima ko'rsatiladi?", ["Natija yoki eng chiroyli lahza", "Logo"], 0),
            ("Nima uchun matn yozuvlari kerak?", ["Ko'p odam ovozsiz ko'radi", "Kerak emas"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "Telegram kanal ochish va do'kon sifatida sozlash",
        "level": "yuqori",
        "theory": (
            "Telegram kanal — O'zbekistonda kichik biznes uchun eng qulay «do'kon».\n\n"
            "• Nom: qisqa, eslab qolinadigan, nima sotishingizni bildiradi.\n"
            "• Rasm (avatar) va tavsif: nima sotasiz, qayerda (hudud), qanday buyurtma berish, aloqa uchun foydalanuvchi nomi.\n"
            "• Birinchi qadalgan (pin) post: narxlar, yetkazish shartlari, to'lov usuli, ko'p beriladigan savollar.\n"
            "• Mahsulot postlari: rasm + nom + narx + o'lcham/tarkib + buyurtma usuli.\n\n"
            "XAVFSIZLIK: hisobingizga ikki bosqichli tasdiqlash (parol) qo'ying; begona havolalarni bosmang; "
            "«obunachi sotib olish» xizmatlaridan foydalanmang — ular soxta va sahifaga zarar keltiradi."
        ),
        "task": "Telegram kanal oching (yoki mavjudini sozlang): nom, avatar, tavsif va qadalgan post. Kamida 3 ta mahsulot postini joylang.",
        "video": {"id": "7BGWMlCGgVw", "lang": "uz-latn",
                  "title": "Telegramda kanal ochish va sozlash | Telegram kanal sirlari",
                  "channel": "Asilbek Normuminov",
                  "why": "O'zbek tilida Telegram kanalni ochish va to'g'ri sozlashni to'liq ko'rsatadi."},
        "quiz": [
            ("Qadalgan postda nima bo'ladi?", ["Narxlar, yetkazish, to'lov, savollar", "Faqat salomlashish"], 0),
            ("Obunachi sotib olish yaxshimi?", ["Ha", "Yo'q, ular soxta va zarar keltiradi"], 1),
            ("Hisobni qanday himoya qilamiz?", ["Ikki bosqichli tasdiqlash bilan", "Himoya kerak emas"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: Instagram kontenti va sotish",
        "level": "yuqori",
        "theory": (
            "Instagram'da sotish:\n"
            "• Profil: tushunarli nom, rasm, bio (nima, kimga, qayerda, qanday buyurtma) va havola (masalan, Telegram).\n"
            "• Lenta: bir uslubdagi rasmlar sahifani professional ko'rsatadi.\n"
            "• Stories: kundalik jarayon, so'rovnomalar, savol-javob — auditoriya bilan aloqa.\n"
            "• Reels: yangi odamlarga yetib borish.\n\n"
            "Halollik va odob:\n"
            "• Mahsulotni haqiqiy rangida va o'lchamida ko'rsating; «kafolatlangan» kabi bajara olmaydigan va'dalar bermang.\n"
            "• Mijoz rasmini yoki yozishmasini faqat uning roziligi bilan joylang.\n"
            "• Boshqalarning rasmini o'zingiznikidek ishlatmang.\n\n"
            "SMM mutaxassisi bo'lsangiz: xizmatlaringiz (oylik sahifa yuritish, kontent reja, suratga olish) narxini /kalkulyator bilan hisoblang."
        ),
        "task": "Instagram profilingizni sozlang, 9 ta post (bir uslubda), 3 ta Stories va 1 ta Reels joylang. Bir oydan keyin qaysi kontent ko'proq javob olganini tahlil qiling.",
        "video": {"id": "Ksp11pXDA8M", "lang": "uz-latn",
                  "title": "SMM. 11-dars. Instagram kontentlari",
                  "channel": "Milliy ta'lim resurslari",
                  "why": "O'zbek tilida Instagram kontentlarini tushuntiradi — yakuniy loyiha uchun."},
        "quiz": [
            ("Bio'da nima bo'lishi kerak?", ["Nima, kimga, qayerda, qanday buyurtma", "Faqat ism"], 0),
            ("Mijoz rasmini joylash uchun nima kerak?", ["Uning roziligi", "Hech narsa"], 0),
            ("Yangi odamlarga yetib borish uchun qaysi format?", ["Reels", "Faqat bio"], 0),
        ],
    },
]
