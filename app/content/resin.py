"""Epoksid smoladan buyumlar: suvenir, brelok, stakan ostiligi, lavha va soat, yog'och-smola javon va stol.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida 2 ta mos dars topildi,
qolganlari rus tilida. Video tili sarlavhaga qarab taxmin qilingan - admin tekshiruvda to'g'rilaydi.

Xavfsizlik bo'limlari umumiy qabul qilingan qoidalar asosida yozilgan. Har bir smola uchun aniq
nisbat, qotish vaqti va himoya vositalari ishlab chiqaruvchining yorlig'i va xavfsizlik varag'ida (SDS) beriladi -
darslarda shunga yo'naltiriladi. Barcha darslar "unchecked" holatda kiritiladi.
"""

CRAFT = {
    "slug": "epoksid-smola",
    "name": "Epoksid smoladan buyumlar",
    "description": "Brelok va suvenirlardan boshlab stakan ostiligi, lavha, soat va yog'och-smola javon/stolgacha.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Epoksid smola nima va xavfsizlik qoidalari",
        "level": "boshlangich",
        "theory": (
            "Epoksid smola ikki qismdan iborat: smola (A) va qotirgich (B). Ular aralashtirilganda kimyoviy reaksiya boshlanadi "
            "va suyuqlik qattiq, shaffof plastikka aylanadi.\n\n"
            "XAVFSIZLIK — eng muhim dars:\n"
            "• Teriga tegmasin: har doim nitril qo'lqop kiying. Smola teriga qayta-qayta tegsa, allergiya paydo bo'lishi mumkin "
            "va u umrbod qolishi mumkin.\n"
            "• Teriga tegsa — sovun va suv bilan yuving. Atseton yoki erituvchi bilan artmang: ular smolani teriga chuqurroq olib kiradi.\n"
            "• Ko'zoynak taqing, uzun yengli eski kiyim kiying.\n"
            "• Xonani yaxshi shamollating. Katta hajmda ishlaganda va qotgan smolani jilvirlaganda organik bug'larga qarshi "
            "filtrli respirator va chang niqobi kerak.\n"
            "• Oshxonada va ovqat yeyiladigan joyda ishlamang. Bolalar va uy hayvonlari yaqin kelmasin.\n"
            "• Ishlatayotgan smolangizning yorlig'ini va xavfsizlik varag'ini (SDS) o'qing.\n"
            "• Homiladorlik yoki allergiya bo'lsa, smola bilan ishlashdan oldin shifokor bilan maslahatlashing."
        ),
        "task": "Ish joyingizni tanlang (balkon yoki shamollatiladigan xona). Xavfsizlik ro'yxatini daftarga yozing va "
                "qo'lqop, ko'zoynak, niqob bor-yo'qligini belgilang. Bularsiz keyingi darslarga o'tmang.",
        "video": {"id": "tukgArc-ikw", "lang": "uz-latn",
                  "title": "Epoksit qatron bilan ishlash | [7-DARS]",
                  "channel": "Qizlar akademiyasi",
                  "why": "O'zbek tilida: smola bilan ishlashning asosiy qoidalari va xavfsizligi."},
        "quiz": [
            ("Smola bilan ishlaganda qanday qo'lqop kerak?", ["Nitril qo'lqop", "Qo'lqop shart emas", "Mato qo'lqop"], 0),
            ("Smola teriga tegsa nima qilinadi?", ["Atseton bilan artiladi", "Sovun va suv bilan yuviladi"], 1),
            ("Smola bilan qayerda ishlash mumkin emas?", ["Shamollatiladigan xonada", "Oshxonada va ovqat yeyiladigan joyda"], 1),
        ],
    },
    {
        "title": "Kerakli materiallar va asboblar",
        "level": "boshlangich",
        "theory": (
            "Boshlash uchun:\n"
            "• Smola va qotirgich (kichik to'plamdan boshlang).\n"
            "• Elektron tarozi (0.1–1 g aniqlikda) — nisbatni o'lchash uchun.\n"
            "• Bir martalik plastik stakanlar va aralashtirish tayoqchalari.\n"
            "• Silikon qoliplar (brelok, kulon, stakan ostiligi).\n"
            "• Ish stolini yopish uchun plyonka yoki silikon gilamcha.\n"
            "• Pufakchalarni yo'qotish uchun qurilish feni yoki kichik gorelka.\n"
            "• Qotish paytida changdan saqlash uchun qopqoq yoki quti.\n"
            "• Bezaklar: pigment, slyuda kukuni, quritilgan gullar, blestka.\n\n"
            "Ishchi xona harorati odatda 20–25 °C atrofida bo'lishi kerak: sovuqda smola quyuqlashadi va sekin qotadi."
        ),
        "task": "Kichik boshlang'ich to'plam uchun xarid ro'yxatini tuzing va narxlarni yozing. Qaysi narsalar uyda borligini belgilang.",
        "video": {"id": "TzhRS3Tm9f8", "lang": "uz-cyrl",
                  "title": "\"Эпоксидная смола\" (Эпоксид смола билан ишлаш учун нималар керак)",
                  "channel": "ДОМ СТРОЙ",
                  "why": "Smola bilan ishlash uchun kerakli narsalarni ko'rsatadi; qidiruvda o'zbekcha sarlavha bilan chiqdi (tilni tekshiring)."},
        "quiz": [
            ("Nisbatni nima bilan o'lchaymiz?", ["Ko'z bilan", "Elektron tarozi yoki o'lchov stakani bilan"], 1),
            ("Sovuq xonada smola qanday bo'ladi?", ["Quyuqlashadi va sekin qotadi", "Tezroq qotadi"], 0),
            ("Pufakchalarni yo'qotish uchun nima ishlatiladi?", ["Qurilish feni yoki gorelka (qisqa vaqt)", "Suv"], 0),
        ],
    },
    {
        "title": "Smola turlari: qaysi ish uchun qaysi biri",
        "level": "boshlangich",
        "theory": (
            "Barcha smolalar bir xil emas:\n"
            "• Zargarlik (yupqa quyma) smolasi — brelok, kulon, kichik suvenirlar. Odatda 1–2 sm gacha qalinlikda quyiladi.\n"
            "• Qalin quyma (deep pour) smolasi — stol, «daryo», qalin buyumlar. Sekin qotadi, kam qiziydi.\n"
            "• Qoplama smolasi — rasm, panno, stol yuzasini yupqa qoplash uchun.\n\n"
            "Muhim: qalin buyumni yupqa quyma smolasi bilan quysangiz, u kuchli qizib, sarg'ayishi, yorilishi yoki tutun chiqarishi mumkin. "
            "Yorliqda yozilgan maksimal qalinlikka amal qiling.\n\n"
            "Ko'p smolalar vaqt o'tishi bilan quyosh nuridan sarg'ayadi. UV-himoyali smola tanlash bu jarayonni sekinlashtiradi."
        ),
        "task": "Do'konda yoki internetda 3 xil smolaning yorlig'ini toping va har biri uchun yozing: nisbat, maksimal qalinlik, "
                "ishlash vaqti, to'liq qotish vaqti.",
        "video": {"id": "7GHM2ICqmFo", "lang": "ru",
                  "title": "Работа с эпоксидной смолой для начинающих. Обзор смолы. Какую смолу выбрать?",
                  "channel": "Лаборатория покраски и ремонтных материалов",
                  "why": "Smola turlari va boshlovchi uchun qaysi birini tanlashni tushuntiradi."},
        "quiz": [
            ("Stol uchun qanday smola kerak?", ["Qalin quyma (deep pour)", "Zargarlik smolasi"], 0),
            ("Qalin buyumni noto'g'ri smola bilan quysangiz nima bo'lishi mumkin?", ["Qizib, yorilib, sarg'ayishi mumkin", "Hech narsa"], 0),
            ("Sarg'ayishni nima sekinlashtiradi?", ["UV-himoyali smola", "Ko'proq qotirgich qo'shish"], 0),
        ],
    },
    {
        "title": "To'g'ri nisbat va aralashtirish",
        "level": "boshlangich",
        "theory": (
            "Smola faqat to'g'ri nisbatda to'liq qotadi. Nisbat har bir smolada boshqacha bo'ladi (masalan, 1:1, 2:1 yoki 100:10) "
            "va og'irlik yoki hajm bo'yicha yoziladi — aynan yorliqdagidek o'lchang.\n\n"
            "• Qotirgichni «ko'proq qo'shsam tezroq qotadi» deb ko'paytirmang — buyum yopishqoq qoladi yoki mo'rt bo'ladi.\n"
            "• Sekin, 3–5 daqiqa aralashtiring (yorliqqa qarang). Stakanning devori va tubini ham qirib turing — aralashmagan qism "
            "keyin yopishqoq dog' bo'lib qoladi.\n"
            "• Juda tez aralashtirsangiz, ko'p havo pufakchasi kiradi.\n"
            "• Aralashma qiziy boshlaydi: stakanda uzoq ushlab turmang, ishlash vaqti ichida quying.\n\n"
            "Ortib qolgan suyuq smolani kanalizatsiyaga to'kmang: stakanda qotib qolsin, keyin chiqindiga tashlang."
        ),
        "task": "Kichik miqdorda (masalan, 30–50 g) smolani yorliqdagi nisbatda o'lchab aralashtiring va 1 ta stakan tubiga quyib qo'ying. "
                "24 soatdan keyin yopishqoq joy bor-yo'qligini tekshirib, natijani yozing.",
        "video": {"id": "R56j8acrT6E", "lang": "ru",
                  "title": "Правильное смешивание компонентов А и B в эпоксидке",
                  "channel": "Мария Леви",
                  "why": "A va B qismlarni to'g'ri aralashtirishni alohida ko'rsatadi."},
        "quiz": [
            ("Qotirgichni ko'proq qo'shsa nima bo'ladi?", ["Tezroq va yaxshiroq qotadi", "Buyum yopishqoq yoki mo'rt bo'lib qoladi"], 1),
            ("Aralashtirganda stakan devorini qirish nima uchun kerak?", ["Aralashmagan qism qolmasligi uchun", "Shunchaki"], 0),
            ("Ortib qolgan suyuq smolani nima qilamiz?", ["Kanalizatsiyaga to'kamiz", "Qotirib, chiqindiga tashlaymiz"], 1),
        ],
    },
    {
        "title": "Birinchi ish: brelok qolipda",
        "level": "boshlangich",
        "theory": (
            "Brelok — eng yaxshi birinchi loyiha: kam smola ketadi va tez natija ko'rasiz.\n\n"
            "Qadamlar:\n"
            "1. Qolip toza va quruq bo'lsin, changni skotch bilan oling.\n"
            "2. Smolani aralashtiring va bir necha daqiqa tindiring — pufakchalar yuzaga chiqadi.\n"
            "3. Qolipni yarmigacha to'ldiring, bezakni qo'ying, keyin to'liq to'ldiring.\n"
            "4. Yuzadagi pufakchalarni fen bilan 1–2 soniya qizdirib yo'qoting (uzoq qizdirmang — qolip va smola buziladi).\n"
            "5. Qopqoq bilan yopib, yorliqda yozilgan vaqtgacha qotiring, keyin chiqaring.\n"
            "6. Teshik ochib, halqa va zanjir taqing."
        ),
        "task": "3 ta brelok quying: biri shaffof, biri pigmentli, biri blestkali. Qaysi biri chiroyli chiqqanini va qanday "
                "xato bo'lganini yozing.",
        "video": {"id": "ZFIEct_6AK8", "lang": "ru",
                  "title": "Брелоки из эпоксидной смолы / Мастер-класс по эпоксидной смоле для новичков",
                  "channel": "MOONLIANA",
                  "why": "Boshlovchilar uchun 4 xil brelokni bosqichma-bosqich ko'rsatadi."},
        "quiz": [
            ("Qolipni quyishdan oldin nima qilinadi?", ["Toza va quruq qilinadi", "Suv bilan namlanadi"], 0),
            ("Pufakchalarni fen bilan qancha qizdiramiz?", ["1–2 soniya", "5 daqiqa"], 0),
            ("Qotish paytida qolipni nima uchun yopamiz?", ["Chang tushmasligi uchun", "Tezroq qotishi uchun"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Quritilgan gullar bilan suvenirlar",
        "level": "orta",
        "theory": (
            "Gul, barg va o'simliklar smola ichida juda chiroyli ko'rinadi, lekin ular TO'LIQ quruq bo'lishi kerak. "
            "Namlik qolsa, gul qorayadi, pufakcha chiqaradi yoki chiriydi.\n\n"
            "• Gullarni kitob orasida yoki maxsus silikagelda quriting (bir necha kundan haftagacha).\n"
            "• Avval gulni yupqa smola bilan bo'yab qo'ysangiz (germetizatsiya), ichidan havo chiqmaydi.\n"
            "• Gulni qolipga yuzasi pastga qaratib joylang — chiqarganda u old tomonda bo'ladi.\n"
            "• Gul suzib chiqmasligi uchun avval yupqa qatlam quyib, biroz qotgach, gulni qo'yib, ustidan to'ldiring."
        ),
        "task": "5 xil gul yoki barg quriting. Ulardan brelok yoki magnit yasang. Qaysi gul rangini yaxshi saqlaganini yozing.",
        "video": {"id": "VV9mli3aaro", "lang": "ru",
                  "title": "Брелок из эпоксидной смолы с сухоцветами",
                  "channel": "Lutoha Самоделкина",
                  "why": "Quritilgan gullarni smola ichiga joylashni ko'rsatadi."},
        "quiz": [
            ("Smolaga qo'yiladigan gul qanday bo'lishi kerak?", ["To'liq quruq", "Yangi uzilgan"], 0),
            ("Gul suzib chiqmasligi uchun nima qilinadi?", ["Qatlamlab quyiladi", "Ko'proq qotirgich qo'shiladi"], 0),
            ("Gulni avval yupqa smola bilan bo'yash nima beradi?", ["Ichidan havo chiqmaydi", "Rang o'zgaradi"], 0),
        ],
    },
    {
        "title": "Ko'p uchraydigan xatolar va ularni tuzatish",
        "level": "orta",
        "theory": (
            "Muammo → sabab:\n"
            "• Buyum yopishqoq qoldi → nisbat noto'g'ri, yaxshi aralashtirilmagan yoki xona sovuq.\n"
            "• Ichida ko'p pufakcha → tez aralashtirilgan, smola sovuq, yoki bezak/gul nam.\n"
            "• Yuzasi to'lqinli, chuqurchali → chang yoki yog' tushgan; qolip iflos.\n"
            "• Sarg'aydi yoki yorildi → juda qalin quyilgan yoki smola turi noto'g'ri.\n"
            "• Xira yuza → namlik yuqori xonada qotgan.\n\n"
            "Sir: smola idishini quyishdan oldin iliq suvda 5–10 daqiqa ushlab tursangiz, u suyuqroq bo'lib, pufakchalar kamroq bo'ladi. "
            "Idishga suv tushmasligiga ehtiyot bo'ling."
        ),
        "task": "Oldingi ishlaringizni ko'rib chiqing va eng ko'p uchragan 2 ta xatoni toping. Sababini yozing va 2 ta buyumni "
                "shu xatolarsiz qayta quying.",
        "video": {"id": "h84ZYKyvGcg", "lang": "ru",
                  "title": "Мастер-класс: кулоны из эпоксидной смолы с цветной подложкой. Три ошибки при заливке.",
                  "channel": "Яна Нигматуллина",
                  "why": "Kulon yasash bilan birga quyishdagi 3 ta odatiy xatoni tahlil qiladi."},
        "quiz": [
            ("Buyum yopishqoq qolishining asosiy sababi?", ["Noto'g'ri nisbat yoki yomon aralashtirish", "Qolip rangi"], 0),
            ("Pufakchalarni kamaytirish siri?", ["Smola idishini iliq suvda ushlab turish", "Muzlatgichda saqlash"], 0),
            ("Yuzada chuqurchalar paydo bo'lsa, sabab nima bo'lishi mumkin?", ["Chang yoki yog'", "Ko'p pigment"], 0),
        ],
    },
    {
        "title": "Stakan ostiligi (kostyor) to'plami",
        "level": "orta",
        "theory": (
            "Stakan ostiligi — eng ko'p sotiladigan smola buyumlaridan biri. Odatda 4 yoki 6 tadan to'plam qilib sotiladi.\n\n"
            "• Barcha buyumlar bir xil qalinlikda bo'lishi uchun tarozida bir xil miqdor quying.\n"
            "• Pigment, slyuda va oq rang bilan «dengiz to'lqini» yoki marmar effekti olinadi.\n"
            "• Tagiga kigiz (fetr) yoki silikon oyoqcha yopishtiring — stolni chizmaydi.\n"
            "• Smola issiqdan yumshaydi: mijozga «issiq qozon va choynak uchun emas, stakan uchun» deb ayting."
        ),
        "task": "4 ta bir xil uslubdagi stakan ostiligi to'plamini quying. Har biriga necha gramm smola ketganini yozib, "
                "to'plam tannarxini hisoblang.",
        "video": {"id": "ee_1qE00oXM", "lang": "ru",
                  "title": "Подставки под бокалы (подстаканники, костеры) из эпоксидной смолы. Мастер-класс.",
                  "channel": "Яна Нигматуллина",
                  "why": "Stakan ostiligi to'plamini to'liq jarayon bilan ko'rsatadi."},
        "quiz": [
            ("Bir xil qalinlik uchun nima qilinadi?", ["Har biriga tarozida bir xil miqdor quyiladi", "Ko'z bilan quyiladi"], 0),
            ("Smola stakan ostiligini issiq qozon uchun ishlatish mumkinmi?", ["Ha", "Yo'q, smola issiqdan yumshaydi"], 1),
            ("Tagiga nima yopishtiriladi?", ["Kigiz yoki silikon oyoqcha", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Lavha va panno: «dengiz» texnikasi",
        "level": "orta",
        "theory": (
            "Panno (devor bezagi) va lavhalar asos (yog'och, MDF yoki qalin karton) ustiga smola quyib yasaladi.\n\n"
            "• Asos tekis turishi shart — suv o'lchagich (uroven) bilan tekshiring, aks holda smola bir tomonga oqib ketadi.\n"
            "• Yog'och asosni avval yupqa smola yoki grunt bilan qoplang — yog'och ichidagi havo pufakcha bo'lib chiqmaydi.\n"
            "• Rangli smolalarni ketma-ket quyib, fen bilan yoyib, to'lqin va ko'pik effekti olinadi.\n"
            "• Chetlardan oqqan smola tomchilarini ostiga qo'yilgan plyonka yig'adi; qotmasdan oldin pastki chetini artib turing.\n"
            "• Lavhaga yozuv: shablon (trafaret) yoki shaffof plyonkaga chop etilgan yozuvni qatlamlar orasiga qo'yish mumkin."
        ),
        "task": "Kichik (20×20 sm atrofida) asosda «dengiz» panno yasang. Asosni tekislash va qatlamlarni qanday quyganingizni "
                "rasmga olib boring.",
        "video": {"id": "xowJtWEeV0g", "lang": "ru",
                  "title": "DIY Как сделать ПАННО из ЭПОКСИДНОЙ СМОЛЫ. Море эпоксидной смолой",
                  "channel": "DIY with Vadik",
                  "why": "«Dengiz» panno texnikasini bosqichma-bosqich ko'rsatadi."},
        "quiz": [
            ("Asos qanday turishi kerak?", ["Tekis (uroven bilan tekshirilgan)", "Qiya"], 0),
            ("Yog'och asosni nima uchun avval qoplaymiz?", ["Ichidagi havo pufakcha bo'lib chiqmasligi uchun", "Rang uchun"], 0),
            ("Lavhaga yozuvni qanday qo'shish mumkin?", ["Trafaret yoki plyonkadagi yozuv qatlamlar orasiga", "Smolaga ruchka bilan yozib"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "O'z silikon qolipingizni yasash",
        "level": "yuqori",
        "theory": (
            "Tayyor qolip topilmasa yoki noyob buyum kerak bo'lsa, qolipni o'zingiz yasaysiz.\n\n"
            "• Namuna (master-model) — plastilin, yog'och, 3D bosma yoki tayyor buyum.\n"
            "• Qolip silikoni ham ikki qismli; nisbat yorliqda. Smola uchun «platina» asosidagi silikon ko'proq tavsiya etiladi.\n"
            "• Namuna atrofiga qutichadan devor yasang (opalubka), namunani tubiga yopishtiring.\n"
            "• Silikonni bir burchakdan ingichka oqim bilan quying — pufakcha kam bo'ladi.\n"
            "• Qotgach qutichani buzib, namunani chiqaring.\n\n"
            "Silikon qimmat — avval opalubka hajmini hisoblang: uzunlik × kenglik × balandlik."
        ),
        "task": "Kichik namuna (masalan, toshcha yoki plastilin yurak) uchun silikon qolip yasang va unga bitta smola buyum quying.",
        "video": {"id": "UFV7lCnE9XQ", "lang": "ru",
                  "title": "Как сделать силиконовую форму для эпоксидной смолы",
                  "channel": "Foxy Studio",
                  "why": "Smola uchun silikon qolip yasashni boshidan oxirigacha ko'rsatadi."},
        "quiz": [
            ("Namuna atrofidagi devor nima deyiladi?", ["Opalubka", "Asos"], 0),
            ("Silikonni qanday quygan ma'qul?", ["Bir burchakdan ingichka oqim bilan", "Hammasini birdan markazga"], 0),
            ("Silikon hajmini qanday hisoblaymiz?", ["Uzunlik × kenglik × balandlik", "Taxminan"], 0),
        ],
    },
    {
        "title": "Yog'och va smola: devor soati",
        "level": "yuqori",
        "theory": (
            "Yog'och va smola birikmasi — qimmat sotiladigan buyumlar. Soat yaxshi boshlang'ich loyiha.\n\n"
            "• Yog'och TO'LIQ quruq bo'lsin: nam yog'och pufakcha chiqaradi va keyin yoriladi.\n"
            "• Yog'ochni avval yupqa smola bilan qoplang (germetizatsiya).\n"
            "• Opalubka (qolip) silikon yoki yopishmaydigan plyonka bilan qoplangan bo'lsin.\n"
            "• Qotgach: jilvirlash (avval qo'pol, keyin mayda zımpara), keyin silliqlash pastasi yoki lak.\n"
            "• Jilvirlashda changga qarshi niqob va ko'zoynak SHART.\n"
            "• Markazga teshik ochib, soat mexanizmini o'rnating."
        ),
        "task": "Soat uchun eskiz chizing: yog'och va smola qayerda bo'ladi, qaysi rang. Materiallar va mexanizm narxini "
                "hisoblang. Imkon bo'lsa, kichik soat yasang.",
        "video": {"id": "3jUyoIlw98g", "lang": "ru",
                  "title": "Часы из эпоксидной смолы и дерева своими руками",
                  "channel": "INTERTOOL",
                  "why": "Yog'och va smoladan soat yasashni, jilvirlashgacha, ko'rsatadi."},
        "quiz": [
            ("Yog'och qanday bo'lishi kerak?", ["To'liq quruq", "Biroz nam"], 0),
            ("Jilvirlashda nima shart?", ["Changga qarshi niqob va ko'zoynak", "Hech narsa"], 0),
            ("Jilvirlash tartibi qanday?", ["Avval qo'pol, keyin mayda zımpara", "Faqat qo'pol zımpara"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: javon (etajerka) va stol — «daryo» texnikasi, sotish",
        "level": "yuqori",
        "theory": (
            "«Daryo» — ikki yog'och taxta orasidagi bo'shliqni smola bilan to'ldirish. Shu texnika bilan javon (etajerka) "
            "polkalari, stol, lavha va kesish taxtasi ko'rinishidagi bezaklar yasaladi.\n\n"
            "• Qalin quyma (deep pour) smola ishlating va yorliqdagi maksimal qatlam qalinligiga amal qiling — "
            "kerak bo'lsa, bir necha qatlamda quying.\n"
            "• Opalubka mustahkam va germetik bo'lsin — smola juda kichik tirqishdan ham oqib chiqadi.\n"
            "• Katta hajmda ishlaganda shamollatish va respirator ayniqsa muhim.\n"
            "• Javon uchun: polka qalinligi va mahkamlagichlar og'irlikka mos bo'lsin.\n\n"
            "Sotishdan oldin:\n"
            "• OZIQ-OVQAT: ko'pchilik hunarmandchilik smolalari oziq-ovqat bilan aloqa uchun sertifikatlanmagan. "
            "Smola yuzali taxta yoki patnisni «ovqat uchun» deb sotmang — faqat smolaning o'zi oziq-ovqat uchun "
            "sertifikatlangan va to'liq qotgan bo'lsa, buni hujjat bilan ko'rsata olsangiz.\n"
            "• Mijozga yozing: issiqdan va to'g'ridan-to'g'ri quyosh nuridan saqlang (yumshaydi, sarg'ayadi), nam latta bilan arting.\n"
            "• Narx: smola (gramm bo'yicha), yog'och, qolip eskirishi, himoya vositalari va vaqtingizni /kalkulyator bo'limida hisoblang."
        ),
        "task": "Kichik javon polkasi yoki lavha uchun «daryo» loyihasini rejalashtiring: o'lchamlar, kerakli smola hajmi "
                "(uzunlik × kenglik × qalinlik), narx. Mijoz uchun parvarish kartochkasini yozing.",
        "video": {"id": "9DVx4wRkCLs", "lang": "ru",
                  "title": "Стол река из эпоксидной смолы и слэба карагача с волнами своими руками / River Table!",
                  "channel": "Resin Art Mary",
                  "why": "«Daryo» texnikasini opalubkadan jilvirlashgacha to'liq ko'rsatadi; javon polkasi uchun ham xuddi shu usul."},
        "quiz": [
            ("«Daryo» uchun qanday smola kerak?", ["Qalin quyma (deep pour)", "Zargarlik smolasi"], 0),
            ("Smolali taxtani «ovqat uchun» deb sotish mumkinmi?", ["Ha, har doim", "Faqat smola oziq-ovqat uchun sertifikatlangan va to'liq qotgan bo'lsa"], 1),
            ("Mijozga qanday parvarish maslahati beriladi?", ["Issiqdan va quyosh nuridan saqlash", "Idish yuvish mashinasida yuvish"], 0),
        ],
    },
]
