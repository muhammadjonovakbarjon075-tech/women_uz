"""Ayol mentorlar: moliyaviy mustaqillik va biznes fikrlash (Shohida Ibragimova va boshqa ayol mentorlar).

Videolar 2026-11-29 da YouTube oEmbed orqali tekshirildi: mavjud va joylashtirishga ruxsat bor.
Sarlavha va kanal nomi oEmbed javobidan olingan. Ko'rishlar soni kanalning RSS lentasidan olingan
(layk va izohlar soni ochiq manbada berilmaydi). Kurs platforma egasining so'rovi bilan qo'shildi.
Nazariya matni videoning qisqa mazmuni emas — shu mavzu bo'yicha mustaqil qo'llanma; videoni admin
tekshiruvda ko'rib chiqishi mumkin.
"""

POSITION = -1  # Academy sahifasida birinchi kurs
GUIDE = True  # kasb emas: biznesga qadam qo'yuvchilar uchun qo'llanma (alohida dizaynda ko'rsatiladi)
MENTORS = ["Shohida Ibragimova", "Nargiz Sattarova"]
APPROVAL_NOTE = "Platforma egasining so'rovi bilan qo'shildi (2026-11-29)."

CRAFT = {
    "slug": "ayol-mentorlar",
    "name": "Ayol mentorlar: moliya va biznes",
    "description": "Shohida Ibragimova (Moliya.uz asoschisi) va boshqa ayol mentorlardan: moliyaviy mustaqillik, pulni boshqarish, maqsad qo'yish va savdo.",
}

_SHOHIDA = "Shohida Ibragimova"

LESSONS = [
    {
        "title": "Ayolning moliyaviy mustaqilligi nega muhim",
        "level": "boshlangich",
        "theory": (
            "Moliyaviy mustaqillik — o'z ehtiyojlaringiz va oilangiz uchun kerakli pulni topa olish, uni boshqara olish "
            "va qiyin kunga zaxira qilish imkoniyati. Bu oilaga qarshi turish emas, aksincha oilani mustahkamlaydi.\n\n"
            "Nega muhim:\n"
            "• Kutilmagan holatda (kasallik, ishsizlik) oila qiynalmaydi.\n"
            "• Farzandlar ta'limi va o'z rivojlanishingiz uchun imkoniyat paydo bo'ladi.\n"
            "• Qaror qabul qilishda o'zingizga ishonch ortadi.\n\n"
            "Boshlash uchun katta pul shart emas: kichik daromad manbai (hunar, uyda xizmat), oylik xarajatlarni yozib borish "
            "va har oy oz bo'lsa ham zaxiraga ajratish odatini shakllantirish yetarli."
        ),
        "task": "Daftarga uchta ustun chizing: «Hozirgi daromadim», «Oylik majburiy xarajatlar», «Har oy zaxiraga qancha ajrata olaman». "
                "Bir oy davomida shu jadvalni to'ldirib boring.",
        "video": {"id": "WBrmNHYTjss", "lang": "uz-latn",
                  "title": "Ayollarning moliyaviy mustaqilligi nega bunchalik muhim? 🤔💸",
                  "channel": _SHOHIDA,
                  "why": "Moliya.uz asoschisi Shohida Ibragimovaning ayollar moliyaviy mustaqilligi haqidagi qisqa videosi."},
        "quiz": [
            ("Moliyaviy mustaqillik nimani anglatadi?",
             ["Faqat ko'p pul topishni", "Pulni topa olish, boshqara olish va zaxira qilishni", "Oiladan alohida yashashni"], 1),
            ("Moliyaviy mustaqillikni boshlash uchun katta sarmoya shartmi?",
             ["Ha, albatta", "Yo'q, kichik daromad va hisob yuritishdan boshlasa bo'ladi"], 1),
            ("Zaxira pul nima uchun kerak?",
             ["Kutilmagan holatlar uchun", "Faqat bayramlar uchun", "Kerak emas"], 0),
        ],
    },
    {
        "title": "Vaqt va pul qayerga ketyapti",
        "level": "boshlangich",
        "theory": (
            "Ko'pchilik oyning oxirida «pul qayerga ketdi?» deb hayron qoladi. Sababi — mayda, rejasiz xarajatlar va "
            "daromad keltirmaydigan ishlarga ketgan vaqt.\n\n"
            "Oddiy usul:\n"
            "• Bir hafta davomida har bir xarajatni (hatto non va yo'l haqini ham) yozing.\n"
            "• Xarajatlarni uch guruhga ajrating: zarur, foydali, keraksiz.\n"
            "• Vaqtingizni ham shunday yozing: qancha soat daromadli ishga, qancha soat telefonga ketyapti.\n\n"
            "Keraksiz xarajat va vaqtning yarmini qisqartirsangiz, hunar o'rganish yoki kichik biznes uchun imkoniyat paydo bo'ladi."
        ),
        "task": "Bir hafta har kungi xarajat va vaqtni yozing. Hafta oxirida «keraksiz» deb belgilanganlarni sanang va keyingi hafta "
                "ulardan qaysi ikkitasini kamaytirishingizni yozing.",
        "video": {"id": "wUqkEyTgucM", "lang": "uz-latn",
                  "title": "90% odamlar vaqtini va pulini qayerga yo‘qotyapti? 🤔📉",
                  "channel": _SHOHIDA,
                  "why": "Vaqt va pulni behuda sarflash haqida Shohida Ibragimovaning qisqa videosi."},
        "quiz": [
            ("Xarajatlarni nazorat qilishning birinchi qadami nima?",
             ["Hamma xarajatlarni yozib borish", "Darhol kredit olish", "Hech narsa sotib olmaslik"], 0),
            ("Xarajatlarni qanday guruhlarga ajratish tavsiya etildi?",
             ["Arzon va qimmat", "Zarur, foydali, keraksiz", "Bugungi va ertangi"], 1),
            ("Nega vaqtni ham yozish kerak?",
             ["Vaqt ham pul kabi qimmatli resurs", "Shunchaki qiziq uchun"], 0),
        ],
    },
    {
        "title": "Moliyaviy chegarani oshirish va maqsad qo'yish",
        "level": "boshlangich",
        "theory": (
            "Har bir odamda ichki «moliyaviy chegara» bor: «menga shuncha yetadi», «bundan ko'p topa olmayman» degan fikr. "
            "Bu chegara ko'pincha tajriba va atrofdagilar fikridan kelib chiqadi.\n\n"
            "Chegarani oshirish uchun:\n"
            "• Maqsadni aniq yozing: nima, qancha, qachongacha (masalan, «6 oyda tikuv mashinasi uchun 3 mln so'm»).\n"
            "• Katta maqsadni kichik qadamlarga bo'ling: haftalik va oylik reja.\n"
            "• Yangi ko'nikma o'rganing — daromadni oshirishning eng ishonchli yo'li.\n"
            "• Natijani har oy tekshiring va rejani moslashtiring.\n\n"
            "Maqsad qog'ozga yozilganda unga erishish ehtimoli ortadi."
        ),
        "task": "Bitta moliyaviy maqsadingizni «nima, qancha, qachongacha» shaklida yozing va uni 4 ta haftalik qadamga bo'ling.",
        "video": {"id": "b6zeqxPzqzk", "lang": "uz-latn",
                  "title": "Qanday qilib moliyaviy chegarani oshirib va maqsadlarga erishishingiz mumkin? | @Shohida_ibragimova",
                  "channel": "Nargiz Sattarova | Hayot Akademiyasi",
                  "why": "Ikki ayol mentor — Nargiz Sattarova va Shohida Ibragimova suhbati: moliyaviy chegara va maqsadlar."},
        "quiz": [
            ("Yaxshi maqsad qanday yoziladi?",
             ["«Ko'p pul topaman»", "Nima, qancha, qachongacha — aniq", "Yozish shart emas"], 1),
            ("Katta maqsadga qanday erishiladi?",
             ["Kichik qadamlarga bo'lib", "Bir kunda", "Faqat omad bilan"], 0),
            ("Daromadni oshirishning eng ishonchli yo'li qaysi?",
             ["Yangi ko'nikma o'rganish", "Hech narsa qilmaslik", "Faqat tejash"], 0),
        ],
    },
    {
        "title": "Pulga munosabat: baraka va rizq",
        "level": "boshlangich",
        "theory": (
            "Pul bilan munosabat faqat hisob-kitob emas: halollik, minnatdorlik va saxovat ham muhim. Ko'p oilalarda "
            "«baraka» tushunchasi tejamkorlik, isrof qilmaslik va halol mehnat bilan bog'lanadi.\n\n"
            "Amaliy odatlar:\n"
            "• Daromadni halol yo'l bilan topish va va'dalarga vafo qilish — mijoz ishonchining asosi.\n"
            "• Isrofni kamaytirish: ovqat, kiyim, elektr.\n"
            "• Oilada pul masalasini ochiq va hurmat bilan muhokama qilish.\n"
            "• Imkon bo'lsa, daromadning bir qismini yaxshilikka ajratish.\n\n"
            "Bu odatlar oilaviy moliyani tartibga soladi va xotirjamlik beradi."
        ),
        "task": "Oilangiz bilan bir oylik byudjetni birga muhokama qiling: daromad, majburiy xarajatlar va zaxira. Kelishilgan rejani yozib qo'ying.",
        "video": {"id": "6kuzTwCXXFM", "lang": "uz-latn",
                  "title": "Baraka va rizq sirlari #moliya #shohidaibragimova",
                  "channel": _SHOHIDA,
                  "why": "Shohida Ibragimovaning podkasti: baraka, rizq va oilada pul munosabatlari."},
        "quiz": [
            ("Mijoz ishonchining asosi nima?",
             ["Halollik va va'daga vafo", "Eng arzon narx", "Ko'p reklama"], 0),
            ("Oilada pul masalasini qanday muhokama qilgan ma'qul?",
             ["Ochiq va hurmat bilan", "Umuman gapirmaslik", "Faqat janjal paytida"], 0),
            ("Isrofni kamaytirish nimaga yordam beradi?",
             ["Oilaviy byudjetni tartibga solishga", "Hech narsaga"], 0),
        ],
    },
    {
        "title": "Tavakkal yoki aniq hisob-kitob",
        "level": "orta",
        "theory": (
            "Biznes boshlashda ikki xato ko'p uchraydi: haddan tashqari qo'rqib hech narsa qilmaslik yoki hisob-kitobsiz katta tavakkal qilish.\n\n"
            "To'g'ri yo'l — hisoblangan tavakkal:\n"
            "• Boshlashdan oldin tannarx, narx va oylik xarajatni hisoblang (Women UZ «Kalkulyator»idan foydalaning).\n"
            "• Kichikdan boshlang: avval 5–10 ta mahsulot qilib, talabni tekshiring.\n"
            "• Yo'qotishga tayyor bo'lgan summadan ortig'ini tikmang.\n"
            "• Kredit olishdan oldin oylik to'lovni haqiqiy daromadingiz bilan solishtiring.\n\n"
            "Raqamlar his-tuyg'udan ko'ra ishonchliroq maslahatchi."
        ),
        "task": "Bitta mahsulotingiz (yoki rejalashtirgan mahsulot) uchun Women UZ «Kalkulyator»ida tannarx va narxni hisoblang. "
                "Natijani daftarga yozib, birinchi 5 ta mahsulotni qayerda sotishingizni rejalang.",
        "video": {"id": "VVzmLrbFvSU", "lang": "uz-latn",
                  "title": "Katta tavakkalmi yoki aniq hisob-kitob? Qaysi biri to‘g‘ri? 👀💼",
                  "channel": _SHOHIDA,
                  "why": "Biznesda tavakkal va hisob-kitob haqida Shohida Ibragimovaning qisqa videosi."},
        "quiz": [
            ("Hisoblangan tavakkal nima?",
             ["Hisob-kitobsiz hamma pulni tikish", "Raqamlarni hisoblab, kichikdan boshlash", "Hech qachon boshlamaslik"], 1),
            ("Talabni tekshirishning oson yo'li qaysi?",
             ["Avval oz miqdorda qilib sotib ko'rish", "Darhol 1000 dona ishlab chiqarish"], 0),
            ("Kredit olishdan oldin nima qilish kerak?",
             ["Oylik to'lovni daromad bilan solishtirish", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Savdo: mijozga «sotmang», yordam bering",
        "level": "orta",
        "theory": (
            "Mijoz bosim bilan sotishni yoqtirmaydi. U o'z muammosiga yechim va ishonch izlaydi.\n\n"
            "Savdoni oshiradigan yondashuv:\n"
            "• Avval so'rang va tinglang: mijozga nima kerak, qachonga, qancha byudjet bor.\n"
            "• Mahsulotning foydasini tushuntiring, faqat xususiyatlarini emas («bu ko'ylak yozda terlatmaydi»).\n"
            "• Halol bo'ling: mahsulot mos kelmasa, buni ayting — mijoz qaytib keladi va boshqalarga tavsiya qiladi.\n"
            "• Sotuvdan keyin hol-ahvol so'rang va fikr-mulohaza oling.\n\n"
            "Mamnun mijozning tavsiyasi eng arzon va eng kuchli reklama."
        ),
        "task": "Oxirgi 3 ta mijozingizga (yoki tanishlaringizga) qo'ng'iroq qilib, mahsulotingiz haqida fikr so'rang. "
                "Javoblarni yozing va bitta yaxshilanishni rejalang.",
        "video": {"id": "ZbcqWgK0uDM", "lang": "uz-latn",
                  "title": "\"Mijozga sotmang!\" — Savdoni oshirishning kutilmagan siri 🛑📈",
                  "channel": _SHOHIDA,
                  "why": "Savdo va mijoz bilan ishlash haqida Shohida Ibragimovaning qisqa videosi."},
        "quiz": [
            ("Mijoz bilan suhbatni nimadan boshlash kerak?",
             ["Narxni aytishdan", "So'rash va tinglashdan", "Chegirma berishdan"], 1),
            ("Mahsulot mijozga mos kelmasa nima qilgan ma'qul?",
             ["Baribir sotish", "Halol aytish", "Indamaslik"], 1),
            ("Eng arzon va kuchli reklama qaysi?",
             ["Mamnun mijozning tavsiyasi", "Qimmat banner"], 0),
        ],
    },
    {
        "title": "Xatolardan saboq: biznesdagi qimmat xatolar",
        "level": "orta",
        "theory": (
            "Har bir tadbirkor xato qiladi. Muhimi — xatoni takrorlamaslik va undan saboq olish.\n\n"
            "Ko'p uchraydigan xatolar va ulardan saqlanish:\n"
            "• Hujjatsiz kelishuv — har qanday hamkorlik va qarzni yozma rasmiylashtiring.\n"
            "• Hamma pulni bitta ishga tikish — zaxirani alohida saqlang.\n"
            "• Hisobni yuritmaslik — kirim-chiqimni har kuni yozing.\n"
            "• Shoshilib kengayish — avval bitta yo'nalishda barqaror natijaga erishing.\n\n"
            "Xatoni yashirmasdan tahlil qilish — o'sishning eng tez yo'li."
        ),
        "task": "O'zingiz yoki tanishingiz qilgan bitta moliyaviy xatoni yozing: nima bo'ldi, nega bo'ldi va keyingi safar nima qilasiz.",
        "video": {"id": "O24sOckd9nk", "lang": "uz-latn",
                  "title": "Eng katta xatoyim odamlarga ishonganim | Shohida Ibragimova",
                  "channel": "MFaktorUz",
                  "why": "Shohida Ibragimova bilan suhbat: biznesdagi xatolar va ulardan olingan saboqlar."},
        "quiz": [
            ("Hamkorlik va qarzni qanday rasmiylashtirish kerak?",
             ["Og'zaki kelishuv yetarli", "Yozma ravishda"], 1),
            ("Nega hamma pulni bitta ishga tikmaslik kerak?",
             ["Zaxira yo'qolib qolmasligi uchun", "Farqi yo'q"], 0),
            ("Xatoga qanday munosabatda bo'lish kerak?",
             ["Yashirish", "Tahlil qilib, saboq olish", "Unutish"], 1),
        ],
    },
    {
        "title": "Hayotingizni o'zgartiradigan qaror",
        "level": "orta",
        "theory": (
            "Ko'p ayollar «keyinroq», «bolalar katta bo'lsin», «hali vaqt bor» deb o'z rivojlanishini kechiktiradi. "
            "Aslida eng muhim qaror — bugun kichik bo'lsa ham birinchi qadamni qo'yish.\n\n"
            "Qaror qabul qilishga yordam beradigan savollar:\n"
            "• Bir yildan keyin qayerda bo'lishni xohlayman?\n"
            "• Buning uchun qanday ko'nikma kerak?\n"
            "• Kuniga 30 daqiqa ajrata olamanmi?\n"
            "• Kim meni qo'llab-quvvatlaydi (oila, mahalla faoli, mentor)?\n\n"
            "Women UZ'da shu qadamni qo'yishingiz mumkin: Akademiyada kasb tanlang, Kalkulyatorda narx hisoblang, "
            "Imkoniyatlar bo'limidan grant va kurslarni kuzating."
        ),
        "task": "Yuqoridagi 4 savolga javob yozing. Keyin Akademiyadan bitta kasbni tanlab, bugun uning birinchi darsini boshlang.",
        "video": {"id": "w9ULydJOgLQ", "lang": "uz-latn",
                  "title": "Ayol kishining hayotini 180 gradusga o‘zgartiradigan qaror! 📈✨",
                  "channel": _SHOHIDA,
                  "why": "Ayollarni harakatga undovchi qisqa video — kursning yakuniy darsi."},
        "quiz": [
            ("Rivojlanish uchun eng muhim qadam qaysi?",
             ["Ideal vaqtni kutish", "Bugun kichik bo'lsa ham boshlash"], 1),
            ("Har kuni o'rganishga qancha vaqt ajratish tavsiya etildi?",
             ["Kamida 30 daqiqa", "Kuniga 8 soat", "Haftada bir marta 5 daqiqa"], 0),
            ("Kim qo'llab-quvvatlashi mumkin?",
             ["Oila, mahalla faoli, mentor", "Hech kim"], 0),
        ],
    },
]
