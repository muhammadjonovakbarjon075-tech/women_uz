"""Gipsdan buyumlar: kashpo, shamdon, idishchalar, patnis, suvenir va dekor.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida mos video topilmadi -
hammasi rus tilida. Ukrain tilidagi nomzod olib tashlandi.
Gips/suv nisbati va qotish vaqtlari gips turiga qarab farq qiladi - darsda "qadoqqa qarang" deb yozilgan.
Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "gips",
    "name": "Gipsdan buyumlar",
    "description": "Gipsdan kashpo, shamdon, idishcha, patnis va suvenirlar quyish, bo'yash va sotishga tayyorlash.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Gips turlari va xavfsizlik",
        "level": "boshlangich",
        "theory": (
            "Dekor uchun asosan quyidagilar ishlatiladi:\n"
            "• Qurilish gipsi (alebastr) — arzon, lekin mo'rtroq va g'ovakli.\n"
            "• Skulptura yoki yuqori mustahkam gips — silliqroq, mustahkamroq, dekor uchun yaxshiroq.\n"
            "• Akril gips (va shunga o'xshash aralashmalar, masalan jesmonit) — mustahkam, namlikka chidamliroq, lekin qimmat.\n\n"
            "XAVFSIZLIK:\n"
            "• Gips kukunini to'kayotganda va qotgan buyumni jilvirlayotganda chang niqobi taqing — changni nafas bilan olmang.\n"
            "• Gips qotayotganda qiziydi. Hech qachon qo'l, barmoq yoki tananing biror qismini gipsga botirib qolip olmang — "
            "jiddiy kuyish xavfi bor.\n"
            "• Qolgan gipsni rakovinaga to'kmang — quvurni tiqib qo'yadi. Idishda qotirib, chiqindiga tashlang.\n"
            "• Gipsdan yasalgan buyum oziq-ovqat uchun emas: g'ovakli va yuvib bo'lmaydi."
        ),
        "task": "Do'konda 2 xil gipsning qadog'ini o'qing: qaysi turi, suv nisbati, qotish vaqti va narxi. Daftarga yozing. "
                "Chang niqobi va eski idishlar tayyorlang.",
        "video": {"id": "SoRFpvC8dlQ", "lang": "ru",
                  "title": "Гипс для заливки форм и молдов",
                  "channel": "Преобразователь гипса СВВ-500",
                  "why": "Qolipga quyish uchun gips turlarini tushuntiradi. Diqqat: kanal qo'shimcha sotadi — reklama qismlari bo'lishi mumkin."},
        "quiz": [
            ("Gips kukuni bilan ishlaganda nima taqiladi?", ["Chang niqobi", "Hech narsa"], 0),
            ("Qo'lni gipsga botirib qolip olish mumkinmi?", ["Ha", "Yo'q, gips qiziydi va kuydiradi"], 1),
            ("Qolgan gipsni qayerga tashlaymiz?", ["Rakovinaga", "Qotirib, chiqindiga"], 1),
        ],
    },
    {
        "title": "Gips qorish: nisbat va texnika",
        "level": "boshlangich",
        "theory": (
            "To'g'ri qorilgan gips silliq, pufakchasiz va mustahkam bo'ladi.\n\n"
            "• Nisbat qadoqda yoziladi va tarozida o'lchanadi. Masalan, ko'p dekor gipslari uchun 100 g gipsga taxminan 60–70 g suv, "
            "lekin sizning gipsingiz uchun qadoqqa qarang.\n"
            "• DOIM gipsni suvga seping, suvni gipsga emas. Kukun suvga botib, 1–2 daqiqa tursin.\n"
            "• Keyin sekin, havo kiritmasdan aralashtiring — qaymoq quyuqligida bo'lsin.\n"
            "• Gips bir necha daqiqada quyuqlasha boshlaydi — qolipni oldindan tayyorlab qo'ying.\n"
            "• Quygandan keyin qolipni stolga yengil urib-chayqating — pufakchalar yuzaga chiqadi.\n"
            "• Suv ko'p bo'lsa, buyum mo'rt bo'ladi; kam bo'lsa, quyib bo'lmaydi."
        ),
        "task": "Bir xil miqdordagi gipsni 3 xil suv miqdorida (kamroq, qadoqdagidek, ko'proq) qoring va kichik stakanlarga quying. "
                "Qotgach, qaysi biri mustahkam va silliq ekanini solishtiring.",
        "video": {"id": "1HcP3whONVg", "lang": "ru",
                  "title": "Как залить гипс в форму? Молд шкатулка Карусель",
                  "channel": "Свечи с любовью | Self love",
                  "why": "Gipsni qorish va qolipga to'g'ri quyishni ko'rsatadi."},
        "quiz": [
            ("Gips va suv qanday aralashtiriladi?", ["Gips suvga sepiladi", "Suv gipsga quyiladi"], 0),
            ("Pufakchalarni qanday chiqaramiz?", ["Qolipni yengil urib-chayqatib", "Fen bilan"], 0),
            ("Suv juda ko'p bo'lsa nima bo'ladi?", ["Buyum mo'rt bo'ladi", "Mustahkamroq bo'ladi"], 0),
        ],
    },
    {
        "title": "Birinchi buyum: kashpo silikon qolipda",
        "level": "boshlangich",
        "theory": (
            "Kashpo (gul tuvagi) — gipsdan eng ko'p yasaladigan buyum.\n\n"
            "• Silikon qolipni toza va quruq qiling; kerak bo'lsa, qolip uchun ajratuvchi vosita ishlating.\n"
            "• Ichki qolip (ichidagi bo'shliq uchun) qalqib chiqmasligi uchun uni yuk bilan bosib qo'ying.\n"
            "• Gips qotgach (odatda 30–60 daqiqa, qadoqqa qarang) ehtiyotkorlik bilan chiqaring.\n\n"
            "Muhim: gips suvni o'tkazadi va namdan yumshaydi. Tirik o'simlik uchun ichiga plastik tuvak qo'ying yoki "
            "ichini suvga chidamli qoplama bilan qoplang."
        ),
        "task": "Bitta kichik kashpo quying. Qolipdan chiqarishgacha qancha vaqt o'tganini yozing.",
        "video": {"id": "HZwcwcnU7tQ", "lang": "ru",
                  "title": "Кашпо из гипса своими руками",
                  "channel": "Soap making",
                  "why": "Gipsdan kashpo quyishni boshidan ko'rsatadi."},
        "quiz": [
            ("Ichki qolip qalqib chiqmasligi uchun nima qilinadi?", ["Yuk bilan bosib qo'yiladi", "Ko'proq suv qo'shiladi"], 0),
            ("Tirik o'simlik uchun gips kashpoga nima qo'yiladi?", ["Ichiga plastik tuvak", "Hech narsa"], 0),
            ("Gips namdan qanday bo'ladi?", ["Yumshaydi", "Mustahkamlashadi"], 0),
        ],
    },
    {
        "title": "Qolipdan chiqarish, quritish va tozalash",
        "level": "boshlangich",
        "theory": (
            "Gips qolipdan chiqqanda hali nam bo'ladi.\n\n"
            "• To'liq quritish bir necha kundan bir haftagacha davom etadi (buyum qalinligiga qarab). Issiq batareya ustiga qo'ymang — yoriladi.\n"
            "• Qirralardagi ortiqcha gipsni hali biroz nam paytida pichoq yoki mayda zımpara bilan oling.\n"
            "• Jilvirlashni ochiq havoda yoki niqob bilan qiling.\n"
            "• Kichik teshik va pufakchalarni suyuq gips bilan to'ldirib, qotgach silliqlang.\n"
            "• Bo'yash va lak faqat to'liq quruq buyumga surtiladi."
        ),
        "task": "Oldingi kashpongizning qirralarini tozalang va silliqlang. Quritish kunlarini sanab, daftarga yozing.",
        "video": {"id": "8B9ztcEEvxk", "lang": "ru",
                  "title": "Изготовление кашпо из гипса \"открытая книга\".",
                  "channel": "Вера Плеханова: ВА SOAP",
                  "why": "Quyishdan tayyor buyumgacha ishlov berishni ko'rsatadi."},
        "quiz": [
            ("Gipsni batareya ustida quritish mumkinmi?", ["Ha, tezroq", "Yo'q, yorilishi mumkin"], 1),
            ("Ortiqcha qirralarni qachon olish osonroq?", ["Biroz nam paytida", "Bir yildan keyin"], 0),
            ("Bo'yoq qachon surtiladi?", ["Buyum to'liq quriganda", "Darhol"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Rangli gips: pigmentni massaga qo'shish",
        "level": "orta",
        "theory": (
            "Gipsni ikki yo'l bilan rangli qilish mumkin: massaga pigment qo'shish yoki tayyor buyumni bo'yash.\n\n"
            "Massaga qo'shish:\n"
            "• Quruq pigment (masalan, temir oksidi pigmentlari) yoki suyuq koler ishlatiladi.\n"
            "• Pigmentni avval suvga yaxshilab aralashtiring, keyin gipsni seping — rang bir tekis chiqadi.\n"
            "• Pigmentni oz-ozdan qo'shing: ko'p pigment gipsni bo'shashtiradi. Qancha qo'shishni pigment ko'rsatmasidan bilib oling.\n"
            "• Nam gips quriganda rangi ancha ochroq bo'ladi — sinov namunasi quyib ko'ring.\n"
            "• Har bir partiyada aynan bir xil miqdor tortib qo'shing, aks holda to'plamdagi buyumlar har xil rangda chiqadi."
        ),
        "task": "Bitta pigment bilan 3 xil to'yinganlikdagi kichik namunalar quying va quriganda rangini rasmga oling. "
                "Har birida necha gramm pigment ishlatganingizni yozing.",
        "video": {"id": "9uRVGlZQJGI", "lang": "ru",
                  "title": "Как сделать цветной гипс? Сухой или жидкий пигмент?",
                  "channel": "Сила творчества с Ольгой Лысенко",
                  "why": "Quruq va suyuq pigmentni solishtirib, rangli gips tayyorlashni ko'rsatadi."},
        "quiz": [
            ("Pigment qachon qo'shiladi?", ["Avval suvga, keyin gips sepiladi", "Gips qotgandan keyin"], 0),
            ("Ko'p pigment qo'shilsa nima bo'ladi?", ["Gips bo'shashadi", "Mustahkamlashadi"], 0),
            ("Gips quriganda rangi qanday bo'ladi?", ["Ochroq", "To'qroq"], 0),
        ],
    },
    {
        "title": "Kolerlar va pigmentlar, marmar effekti",
        "level": "orta",
        "theory": (
            "Suyuq kolerlar — oson aralashadi, och va pastel ranglar uchun qulay.\n"
            "Quruq pigmentlar — to'yingan rang beradi, yorug'likka chidamli, tejamkor.\n\n"
            "Marmar effekti:\n"
            "1. Oq gipsni qoring.\n"
            "2. Uning bir qismiga boshqa rang qo'shing.\n"
            "3. Rangli qismni oq gipsga bir-ikki marta aralashtirib (to'liq emas!) qolipga quying — tomirli naqsh hosil bo'ladi.\n\n"
            "Ko'p aralashtirsangiz, naqsh yo'qolib, bir xil kulrang chiqadi. Har bir buyum noyob bo'ladi — bu uning qiymati."
        ),
        "task": "2 ta marmar effektli buyum (masalan, idishcha va kichik patnis) quying. Qaysi biri chiroyliroq chiqqanini va "
                "nima uchunligini yozing.",
        "video": {"id": "C5o_JUCxZCU", "lang": "ru",
                  "title": "ОКРАШИВАНИЕ ГИПСА | КОЛЕРЫ или ПИГМЕНТЫ для гипса",
                  "channel": "Ekaterina Inozemtseva",
                  "why": "Kolerlar va pigmentlarning farqini va gipsni bo'yashni tushuntiradi."},
        "quiz": [
            ("To'yingan rang uchun nima yaxshiroq?", ["Quruq pigment", "Suv"], 0),
            ("Marmar effekti uchun ranglar qanday aralashtiriladi?", ["Oz, to'liq emas", "Bir xil bo'lguncha"], 0),
            ("Ko'p aralashtirsangiz nima bo'ladi?", ["Naqsh yo'qoladi", "Naqsh aniqroq bo'ladi"], 0),
        ],
    },
    {
        "title": "To'plam quyish: patnis, shamdon va idishchalar",
        "level": "orta",
        "theory": (
            "Bir uslubdagi to'plam (patnis + shamdon + idishcha) yakka buyumdan qimmatroq sotiladi.\n\n"
            "• To'plam uchun bir partiya gipsni bitta rangda qoring yoki aniq tortib, bir xil rangni takrorlang.\n"
            "• Qoliplarni oldindan qatorlab qo'ying — gips tez qotadi.\n"
            "• Shamdon: sham faqat metall yoki shisha stakanchada (masalan, choy shami) turishi kerak. "
            "Gips yonmaydi, lekin issiqdan yorilishi mumkin. Yonib turgan shamni qarovsiz qoldirmaslikni mijozga yozing.\n"
            "• Patnis va idishchalar — taqinchoq, kalit, sovun uchun; oziq-ovqat uchun emas."
        ),
        "task": "3 qismli to'plam quying (patnis, shamdon, idishcha). Ularni birga rasmga oling va to'plam tannarxini hisoblang.",
        "video": {"id": "OdIxITMgY9Q", "lang": "ru",
                  "title": "Сухие пигменты для окрашивания гипса | Заливка графитового набора | подробный мастер-класс",
                  "channel": "Dariya Gentle Art",
                  "why": "Bir rangdagi to'plamni pigment bilan quyishni batafsil ko'rsatadi."},
        "quiz": [
            ("Gips shamdonda sham qanday turishi kerak?", ["Metall yoki shisha stakanchada", "To'g'ridan-to'g'ri gipsda"], 0),
            ("Gips patnisni nima uchun ishlatish mumkin?", ["Taqinchoq, kalit, sovun uchun", "Ovqat uchun"], 0),
            ("To'plamda bir xil rang uchun nima qilinadi?", ["Pigment aniq tortib qo'shiladi", "Taxminan qo'shiladi"], 0),
        ],
    },
    {
        "title": "Tayyor buyumni bo'yash va lak bilan qoplash",
        "level": "orta",
        "theory": (
            "Tayyor gips buyumni akril bo'yoqlar bilan bo'yash va qoplash mumkin.\n\n"
            "• Buyum to'liq quruq bo'lsin.\n"
            "• Gips bo'yoqni shimadi — avval grunt surtsangiz, bo'yoq kam ketadi va rang tekis chiqadi.\n"
            "• Oltin yoki kumush chiziqlar uchun metall effektli akril bo'yoq yoki varaq (potal) ishlatiladi.\n"
            "• Oxirida himoya qatlami: akril lak (mat yoki yaltiroq) yoki mum. Bu changdan va dog'dan saqlaydi, lekin "
            "buyumni oziq-ovqat uchun xavfsiz qilmaydi.\n"
            "• Aerozol lakni faqat ochiq havoda yoki yaxshi shamollatiladigan joyda ishlating."
        ),
        "task": "Bitta oq buyumni akril bo'yoq va oltin chiziq bilan bezang, keyin lak bilan qoplang. Lakli va laksiz "
                "namunani suv tomchisi bilan sinab, farqini yozing.",
        "video": {"id": "BYifVfRRQ_o", "lang": "ru",
                  "title": "Акриловый гипс, окраска фигурки. ЧАСТЬ 2",
                  "channel": "Lenka-Penka",
                  "why": "Gips buyumni akril bo'yoq va lak bilan bo'yashni ko'rsatadi."},
        "quiz": [
            ("Bo'yashdan oldin nima surtiladi?", ["Grunt", "Suv"], 0),
            ("Lak buyumni oziq-ovqat uchun xavfsiz qiladimi?", ["Ha", "Yo'q"], 1),
            ("Aerozol lak qayerda ishlatiladi?", ["Ochiq havoda yoki shamollatiladigan joyda", "Yopiq xonada"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "O'z silikon qolipingizni yasash",
        "level": "yuqori",
        "theory": (
            "Noyob buyumlar uchun o'z qolipingiz kerak bo'ladi.\n\n"
            "• Namuna (master-model): tayyor stakan, idish, plastilin yoki 3D bosma buyum.\n"
            "• Namuna atrofiga opalubka (devor) yasang — karton, plastik yoki LEGO.\n"
            "• Namunaga ajratuvchi vosita surting — silikon yopishib qolmasin.\n"
            "• Ikki qismli silikonni yorliqdagi nisbatda aralashtirib, bir burchakdan ingichka oqim bilan quying.\n"
            "• Qotgach chiqaring va qolipni bir marta sinov quyish bilan tekshiring.\n\n"
            "Kashpo uchun ikki qolip kerak: tashqi va ichki (bo'shliq uchun)."
        ),
        "task": "Oddiy stakan yoki plastik idishdan kashpo uchun silikon qolip yasang va unga bitta buyum quying.",
        "video": {"id": "VSuvSuPrlCg", "lang": "ru",
                  "title": "Делаем силиконовую форму для изготовления кашпо своими руками",
                  "channel": "Силиконика СПб",
                  "why": "Kashpo uchun silikon qolip yasashni bosqichma-bosqich ko'rsatadi."},
        "quiz": [
            ("Silikon namunaga yopishmasligi uchun nima surtiladi?", ["Ajratuvchi vosita", "Yelim"], 0),
            ("Kashpo uchun nechta qolip kerak?", ["Ikki: tashqi va ichki", "Bitta"], 0),
            ("Yangi qolipni qanday tekshiramiz?", ["Sinov quyish bilan", "Tekshirmaymiz"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: sotishga tayyor dekor to'plami",
        "level": "yuqori",
        "theory": (
            "Endi siz gips qorish, rang berish, bo'yash va qolip yasashni bilasiz. Yakuniy loyiha — sotishga tayyor to'plam.\n\n"
            "Qadoqlash:\n"
            "• Gips mo'rt — har bir buyumni pufakchali plyonka yoki qog'oz bilan o'rang, qutida qimirlamasin.\n"
            "• Kichik kartochka qo'shing: «Gipsdan qo'lda yasalgan. Oziq-ovqat uchun emas. Namdan saqlang. Quruq latta bilan arting». "
            "Shamdon bo'lsa: «Shamni faqat stakanchada ishlating, qarovsiz qoldirmang».\n\n"
            "Narx:\n"
            "• Gips, pigment, lak, qolip eskirishi, qadoq va vaqtingizni /kalkulyator bo'limida hisoblang.\n"
            "• Brak (singan, yorilgan) buyumlarni ham hisobga oling — ayniqsa boshida ular ko'p bo'ladi.\n\n"
            "Rasmga olish: kunduzgi yorug'likda, oddiy fonda, o'simlik yoki sham bilan — buyum qanday ishlatilishini ko'rsating."
        ),
        "task": "To'liq to'plam tayyorlang: 3–4 buyum, qadoq va parvarish kartochkasi bilan. Rasmga oling va kalkulyatorda "
                "sotish narxini hisoblang. Rasmlarni Buyurtmalar doskasida ishlating.",
        "video": {"id": "K-L4SYyaGKw", "lang": "ru",
                  "title": "Мастер класс - декор из гипса | окрашиваем гипс пигментами | заработок дома",
                  "channel": "Anna Mnogogranna",
                  "why": "Uyda sotish uchun gips dekor tayyorlashni ko'rsatadi — yakuniy loyiha uchun mos."},
        "quiz": [
            ("Gips buyumni qanday qadoqlaymiz?", ["Pufakchali plyonkada, qutida qimirlamasdan", "Oddiy paketda"], 0),
            ("Parvarish kartochkasida nima yoziladi?", ["Oziq-ovqat uchun emas, namdan saqlang", "Hech narsa"], 0),
            ("Narxga nima qo'shiladi?", ["Material, qadoq, vaqt va brak", "Faqat gips narxi"], 0),
        ],
    },
]
