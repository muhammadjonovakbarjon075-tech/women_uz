"""Handmade va bisser: bisserdan bilakuzuk, gul, sirg'a va taqinchoq to'plami.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida 1 ta video (bilakuzuk yasash;
material turini admin tekshirsin), qolganlari rus tilida. Barcha darslar "unchecked" holatda kiritiladi.
2026-11-29: obodok, diadema, tillaqosh, zebigardon, zirak, uzuk va marjon bo'yicha 12 ta dars qo'shildi
(4 tasi o'zbek tilida); videolar shu kuni oEmbed orqali tekshirildi.
"""

OWNER_REQUEST_NOTE = "Platforma egasining so'rovi bilan qo'shildi (2026-11-29)."

CRAFT = {
    "slug": "handmade",
    "name": "Handmade va bisser",
    "description": "Bisserdan bilakuzuk, gulcha, sirg'a va taqinchoq to'plamlari yasash va ularni sotishga tayyorlash.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Materiallar va birinchi bilakuzuk",
        "level": "boshlangich",
        "theory": (
            "Bisser — kichik shisha yoki plastik munchoqlar. O'lchami raqam bilan belgilanadi: raqam qancha katta bo'lsa, munchoq shuncha kichik "
            "(masalan, 11/0 raqami 8/0 dan kichikroq).\n\n"
            "Kerakli narsalar:\n"
            "• Bisser va munchoqlar (boshida o'rtacha o'lchamdagi, bir xil kattalikdagi bisser oling).\n"
            "• Leska (baliq ovlash ipi) yoki maxsus bisser ipi, rezinka ip.\n"
            "• Ingichka bisser ignasi, kichik qaychi.\n"
            "• Qisqich (zamok), halqachalar, kichik ombirlar (passatijlar).\n"
            "• Munchoqlar dumalab ketmasligi uchun mato yoki maxsus gilamcha ustida ishlang.\n\n"
            "XAVFSIZLIK: bisser va mayda detallarni kichik bolalardan uzoq saqlang — yutib yuborish xavfi bor."
        ),
        "task": "Rezinka ipga munchoqlarni terib, oddiy bilakuzuk yasang. Ipning uchlarini mahkam tugun bilan bog'lab, tugunni munchoq ichiga yashiring.",
        "video": {"id": "gwdzsFPOFu4", "lang": "uz-latn",
                  "title": "Bilak uzuk yasash | Билак узук ясаш",
                  "channel": "Mohir Qo'llar",
                  "why": "O'zbek tilida bilakuzuk yasashni ko'rsatadi. Qaysi materialdan ekanini ko'rib, darsga mosligini tekshiring."},
        "quiz": [
            ("Bisser raqami katta bo'lsa, munchoq qanday?", ["Kichikroq", "Kattaroq"], 0),
            ("Munchoqlar dumalab ketmasligi uchun nima qilinadi?", ["Mato yoki gilamcha ustida ishlanadi", "Silliq stolda ishlanadi"], 0),
            ("Bisserni kimdan uzoq saqlash kerak?", ["Kichik bolalardan", "Hech kimdan"], 0),
        ],
    },
    {
        "title": "Oddiy bilakuzuklar: 3 ta sxema",
        "level": "boshlangich",
        "theory": (
            "Ko'p bilakuzuklar bir xil asosiy harakat bilan to'qiladi: leskaning ikki uchini bitta munchoq orqali qarama-qarshi tomondan o'tkazish (krest).\n\n"
            "• Sxemani avval qog'ozda ko'rib chiqing: qaysi munchoq qayerga keladi.\n"
            "• Leskani tortib turing, lekin juda qattiq emas — bilakuzuk egiluvchan bo'lishi kerak.\n"
            "• Uzunlikni bilakka o'lchab boring: odatda bilak aylanasi + 1–2 sm.\n"
            "• Leska tugagan joyda yangi leskani bir necha munchoq orqali qaytarib o'tkazib mahkamlang."
        ),
        "task": "Videodagi 3 ta sxemadan bittasini tanlab, o'z bilagingiz o'lchamida bilakuzuk to'qing. Bilak aylanasini va bilakuzuk uzunligini yozing.",
        "video": {"id": "blIlXujHNZU", "lang": "ru",
                  "title": "Простые браслеты из бисера своими руками: 3 схемы плетения для начинающих",
                  "channel": "ВсемБусики",
                  "why": "Boshlovchilar uchun 3 ta oddiy bilakuzuk sxemasini ko'rsatadi."},
        "quiz": [
            ("Asosiy harakat nima?", ["Leskaning ikki uchini bitta munchoqdan qarama-qarshi o'tkazish", "Munchoqlarni yelimlash"], 0),
            ("Bilakuzuk uzunligi odatda qancha?", ["Bilak aylanasi + 1–2 sm", "Bilak aylanasidan 5 sm qisqa"], 0),
            ("Leskani qanday tortamiz?", ["Tortib, lekin juda qattiq emas", "Iloji boricha qattiq"], 0),
        ],
    },
    {
        "title": "Marvaridli bilakuzuk va qisqich ulash",
        "level": "boshlangich",
        "theory": (
            "Qisqich (zamok) bilakuzukni chiroyli va qulay qiladi.\n\n"
            "• Leska uchini qisqich halqasidan o'tkazib, bir necha munchoq orqali qaytaring — tugun shart emas, ishqalanish ushlab turadi.\n"
            "• Qo'shimcha mustahkamlik uchun maxsus qisqich munchoq (krimp) ombir bilan siqiladi.\n"
            "• Marvarid (yoki marvaridsimon munchoq) va bisserni almashtirish oddiy, lekin nafis ko'rinish beradi.\n"
            "• Halqachani ombir bilan yon tomonga ochib yoping — cho'zib ochsangiz, shakli buziladi."
        ),
        "task": "Marvarid va bisserdan qisqichli bilakuzuk yasang. Qisqichni bir necha marta ochib-yopib, mustahkamligini tekshiring.",
        "video": {"id": "jaoE6VjEGNg", "lang": "ru",
                  "title": "Как сделать простой браслет из бисера с жемчужинками",
                  "channel": "Бисер Стаси | Stacia Beads",
                  "why": "Marvaridli bilakuzuk va qisqich ulashni bosqichma-bosqich ko'rsatadi."},
        "quiz": [
            ("Halqachani qanday ochamiz?", ["Yon tomonga", "Cho'zib"], 0),
            ("Krimp munchoq nima uchun?", ["Leskani mahkamlash uchun", "Bezak uchun"], 0),
            ("Leska uchi qisqichdan keyin nima qilinadi?", ["Bir necha munchoq orqali qaytariladi", "Kesib tashlanadi"], 0),
        ],
    },
    {
        "title": "Bisserdan gulcha",
        "level": "boshlangich",
        "theory": (
            "Gulcha — bilakuzuk, sirg'a, broshka va kiyim bezagi uchun asosiy element.\n\n"
            "• Markazga bitta yirikroq munchoq, atrofiga barglar (bir xil sondagi bisser halqachalari).\n"
            "• Barglar bir xil bo'lishi uchun har birida munchoqlar sonini sanab boring.\n"
            "• Ranglar kontrasti (masalan, oq barg + sariq markaz) gulni aniq ko'rsatadi.\n"
            "• Bir nechta gulchani zanjir qilib ulab, «gulli bilakuzuk» yasash mumkin."
        ),
        "task": "3 xil rang kombinatsiyasida 3 ta gulcha to'qing. Ulardan biri bilan oddiy uzuk yoki broshka yasang.",
        "video": {"id": "ROFI8iw6A-w", "lang": "ru",
                  "title": "ПЛЕТЕНИЕ ЦВЕТОЧЕК ДЛЯ НАЧИНАЮЩИХ из бисера",
                  "channel": "Biserinci",
                  "why": "Boshlovchilar uchun bisser gulchani ko'rsatadi."},
        "quiz": [
            ("Barglar bir xil chiqishi uchun nima qilinadi?", ["Munchoqlar soni sanaladi", "Taxminan teriladi"], 0),
            ("Gulni aniq ko'rsatadigan narsa?", ["Ranglar kontrasti", "Bir xil rang"], 0),
            ("Gulchalardan nima yasash mumkin?", ["Bilakuzuk, sirg'a, broshka", "Faqat bilakuzuk"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Mozaika to'qish",
        "level": "orta",
        "theory": (
            "Mozaika (peyot) — munchoqlar g'isht devoridek siljib joylashadigan zich to'qima. Undan naqshli bilakuzuk, "
            "brelok va sirg'alar to'qiladi.\n\n"
            "• Birinchi ikki qator eng qiyini — sabr qiling.\n"
            "• Har qatorda munchoq «chiqib turgan» munchoqlar orasiga qo'yiladi.\n"
            "• Bir xil o'lchamdagi (kalibrlangan) bisser to'qimani tekis qiladi.\n"
            "• Naqsh uchun katakli qog'ozga sxema chizib oling."
        ),
        "task": "Mozaika usulida 10 qatorli kichik namuna to'qing. Keyin katakli qog'ozda o'z ismingizning bosh harfi bilan oddiy naqsh chizing.",
        "video": {"id": "9Rq6F75fh-w", "lang": "ru",
                  "title": "Мозаичное плетение Видеоурок 1 Бисероплетение для начинающих",
                  "channel": "Давай Порукоделим",
                  "why": "Mozaika to'qishning 1-darsi, boshlovchilar uchun."},
        "quiz": [
            ("Mozaikada munchoq qayerga qo'yiladi?", ["Chiqib turgan munchoqlar orasiga", "Ustma-ust"], 0),
            ("To'qima tekis chiqishi uchun qanday bisser kerak?", ["Bir xil o'lchamdagi", "Har xil o'lchamdagi"], 0),
            ("Naqsh uchun nima chiziladi?", ["Katakli qog'ozda sxema", "Hech narsa"], 0),
        ],
    },
    {
        "title": "G'isht to'qish: kichik sirg'alar",
        "level": "orta",
        "theory": (
            "G'isht (kirpich) to'qish — munchoqlar oldingi qatordagi ip ilmoqlariga ilinadi. Undan uchburchak, romb va olmos shaklidagi sirg'alar to'qiladi.\n\n"
            "• Birinchi qator «zinapoya» usulida to'qiladi.\n"
            "• Har keyingi qatorda munchoq bittaga kamaysa, shakl torayadi — uchburchak hosil bo'ladi.\n\n"
            "SOG'LIQ: sirg'a ilgaklari quloqqa tegadi. Ba'zi odamlarda nikel allergiyasi bor — gipoallergen yoki "
            "jarrohlik po'latidan ilgak ishlating va buni mijozga ayting."
        ),
        "task": "Bir juft kichik sirg'a-gvozdik to'qing. Ikkalasi bir xil o'lcham va shaklda chiqishiga e'tibor bering.",
        "video": {"id": "J4i9NPA45zI", "lang": "ru",
                  "title": "Серьги-гвоздики (пусеты) из бисера кирпичным плетением за 10 минут",
                  "channel": "Kristina Kanivets",
                  "why": "G'isht to'qishda kichik sirg'alarni tez va aniq ko'rsatadi."},
        "quiz": [
            ("Uchburchak shakl qanday hosil bo'ladi?", ["Har qatorda munchoq bittaga kamaytirib", "Ko'paytirib"], 0),
            ("Sirg'a ilgagi qanday bo'lgani ma'qul?", ["Gipoallergen", "Har qanday arzon metall"], 0),
            ("G'isht to'qishda munchoq nimaga ilinadi?", ["Oldingi qatordagi ip ilmoqlariga", "Munchoq ichiga"], 0),
        ],
    },
    {
        "title": "Uzun sirg'alar",
        "level": "orta",
        "theory": (
            "Uzun, osilib turadigan sirg'alar — sovg'a sifatida eng ko'p sotiladigan bisser buyumlaridan.\n\n"
            "• Asosiy shakl (masalan, uchburchak) ostiga turli uzunlikdagi «popuk» (bahrom) iplar to'qiladi.\n"
            "• Popuklar markazda uzun, chetlarda qisqa bo'lsa — chiroyli to'lqin chiqadi.\n"
            "• Juda og'ir sirg'a quloqni tortadi — munchoq miqdorini me'yorida tuting.\n"
            "• Juftlik: ikkala sirg'ani bir vaqtda, bosqichma-bosqich to'qing — bir xil chiqadi."
        ),
        "task": "Bir juft uzun popukli sirg'a to'qing. Ularni tarozida tortib ko'ring va og'irligini yozing.",
        "video": {"id": "CjA3CN3f7LA", "lang": "ru",
                  "title": "Серьги из бисера. Мастер класс для начинающих",
                  "channel": "Анастасия kolombina-art",
                  "why": "Boshlovchilar uchun bisser sirg'alarni batafsil ko'rsatadi."},
        "quiz": [
            ("Chiroyli to'lqin uchun popuklar qanday bo'ladi?", ["Markazda uzun, chetlarda qisqa", "Hammasi bir xil"], 0),
            ("Juda og'ir sirg'aning muammosi?", ["Quloqni tortadi", "Muammo yo'q"], 0),
            ("Juftlik bir xil chiqishi uchun nima qilinadi?", ["Ikkalasi bir vaqtda, bosqichma-bosqich to'qiladi", "Biri tugagach ikkinchisi"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI
    {
        "title": "Yakuniy loyiha: taqinchoq to'plami va sotish",
        "level": "yuqori",
        "theory": (
            "To'plam (bilakuzuk + sirg'a yoki marjon) yakka buyumdan qimmatroq sotiladi va sovg'a uchun qulay.\n\n"
            "• Bir rang palitrasi va bir xil munchoqlar bilan to'qing — to'plam yaxlit ko'rinadi.\n"
            "• Qadoqlash: kichik quti yoki qopcha, ichida qisqa kartochka (material va parvarish: suvdan va atirdan saqlang).\n"
            "• Rasmga olish: oddiy fonda, kunduzgi yorug'likda, o'lchamni ko'rsatish uchun qo'lda yoki tanga yonida.\n"
            "• Narx: munchoqlar, furnitura, qadoq va soatlab mehnatingizni /kalkulyator bo'limida hisoblang.\n"
            "• Bolalar uchun buyum sotsangiz — mayda munchoqlar xavfi haqida ogohlantiring."
        ),
        "task": "Bir to'plam (bilakuzuk + sirg'a) yasang, qadoqlang va rasmga oling. Kalkulyatorda narxini hisoblab, Buyurtmalar doskasida taklif qiling.",
        "video": {"id": "-mZ0Hk94oyU", "lang": "ru",
                  "title": "Бисероплетение. Украшение из бисера и бусин. Пошаговый МК для начинающих.",
                  "channel": "Украшения, Деревья и Цветы из бисера",
                  "why": "Bisser va munchoqdan taqinchoqni bosqichma-bosqich ko'rsatadi — yakuniy loyiha uchun."},
        "quiz": [
            ("To'plam yaxlit ko'rinishi uchun nima kerak?", ["Bir rang palitrasi va bir xil munchoqlar", "Har xil ranglar"], 0),
            ("Parvarish kartochkasida nima yoziladi?", ["Suvdan va atirdan saqlang", "Hech narsa"], 0),
            ("O'lchamni rasmda qanday ko'rsatamiz?", ["Qo'lda yoki tanga yonida", "Ko'rsatmaymiz"], 0),
        ],
    },
    # ------------------------------------------------------------------ TAQINCHOQLAR: obodok, diadema, tillaqosh, zebigardon, zirak
    # 2026-11-29 da qo'shildi (platforma egasining so'rovi). Videolar YouTube oEmbed orqali tekshirildi.
    {
        "title": "Taqinchoq uchun materiallar va furnitura",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "boshlangich",
        "theory": (
            "Obodok, diadema, zirak va zebigardon uchun bilakuzukdagidan ko'ra ko'proq furnitura kerak bo'ladi.\n\n"
            "• Asos: metall obodok (5–8 mm enli), diadema uchun yumaloq asos yoki 0,3–0,5 mm sim.\n"
            "• Munchoqlar: marvarid taqlidi, rondel (yassi qirrali), kristall va bisser (№10–11).\n"
            "• Furnitura: zirak ilmoqlari, shtift (pin), halqachalar, zanjircha (sepochka), qisqich.\n"
            "• Asboblar: yumaloq va yassi tumshuqli ombir, kusachka, bisser ignasi, leska yoki sim.\n\n"
            "Furniturani optom (ulgurji) olsangiz, bitta buyum tannarxi ancha arzonlashadi. Nikel aralashmagan "
            "(gipoallergen) zirak ilmoqlarini tanlang — terini qichitmaydi."
        ),
        "task": "Bitta obodok va bir juft zirak uchun materiallar ro'yxatini tuzing, narxini yozing va Women UZ «Kalkulyator»ida tannarxni hisoblang.",
        "video": {"id": "Ip8HKBIAD2I", "lang": "uz-latn",
                  "title": "diadema yasash uzuk yasash zirak yasash uy sharoitida taqinchoqlar yasash va optom sotib olish",
                  "channel": "Nur Gold",
                  "why": "O'zbek tilida: uyda diadema, uzuk, zirak yasash va materiallarni ulgurji olish haqida."},
        "quiz": [
            ("Zirak ilmoqlarini qanday tanlash kerak?", ["Gipoallergen, nikelsiz", "Eng arzonini", "Farqi yo'q"], 0),
            ("Furniturani ulgurji olish nimaga yordam beradi?", ["Tannarxni arzonlashtiradi", "Hech narsaga"], 0),
            ("Simni kesish uchun qaysi asbob kerak?", ["Kusachka", "Qaychi", "Igna"], 0),
        ],
    },
    {
        "title": "Oddiy uzuk: leskada «krestik» usuli",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "boshlangich",
        "theory": (
            "Uzuk — eng tez tayyor bo'ladigan va yaxshi sotiladigan buyum. «Krestik» usulida ikki uchli leska bisserlardan "
            "qarama-qarshi o'tkaziladi va mustahkam zanjir hosil bo'ladi.\n\n"
            "• Barmoq aylanasini santimetr lenta bilan o'lchang (odatda 5–6,5 sm).\n"
            "• Leska uzunligi: uzuk aylanasining taxminan 4 baravari.\n"
            "• Oxirida leskani 2–3 marta orqaga o'tkazib, tugun qiling va uchini zajigalka bilan ehtiyotlik bilan eriting.\n\n"
            "Bir xil sxemada turli ranglarda 5–10 ta uzuk yasab, to'plam qilib sotish mumkin."
        ),
        "task": "O'z barmog'ingiz o'lchamida bitta uzuk yasang. Keyin boshqa rangda yana ikkitasini qiling.",
        "video": {"id": "fcVWtrNZv7E", "lang": "ru",
                  "title": "Самое простое кольцо из бисера на леске крестиком для начинающих / туториал на колечко из бисера",
                  "channel": "Oksy Handmade Studio",
                  "why": "Boshlovchilar uchun eng oddiy uzuk — sekin va tushunarli ko'rsatilgan."},
        "quiz": [
            ("Leska uzunligi uzuk aylanasidan taxminan necha baravar ko'p olinadi?", ["4 baravar", "1 baravar", "20 baravar"], 0),
            ("Leska oxiri qanday mahkamlanadi?", ["Orqaga o'tkazib, tugun qilib", "Shunchaki kesiladi"], 0),
            ("Ayollar uzugi uchun barmoq aylanasi odatda qancha?", ["5–6,5 sm", "15 sm"], 0),
        ],
    },
    {
        "title": "Qizlar uchun obodok",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "boshlangich",
        "theory": (
            "Obodok (soch uchun gardish) — tayyor metall asosga munchoq yoki bisserni sim bilan o'rab yasaladi.\n\n"
            "• Asosni tozalang, simning uchini asosga 3–4 marta mahkam o'rang.\n"
            "• Munchoqlarni bittadan qo'yib, har biridan keyin simni asosga bir marta o'rang — shunda qimirlamaydi.\n"
            "• Uchlarini ichki tomonga yashiring: bolaning boshini tirnamasin.\n"
            "• Bolalar uchun mayda munchoqlarni juda mahkam o'rnating va 3 yoshdan kichiklar uchun tavsiya etmang."
        ),
        "task": "Bitta bolalar obodogi yasang. Simning uchlari ichkariga yashiringanini qo'lingiz bilan tekshiring.",
        "video": {"id": "Y7FRHyUNv-c", "lang": "ru",
                  "title": "Ободок для волос девочкам. Мастер-класс. Бисероплетение. Равиля Рукодельница",
                  "channel": "Ravilya Vavilova",
                  "why": "Qizlar uchun obodokni bosqichma-bosqich ko'rsatadi, boshlovchilarga mos."},
        "quiz": [
            ("Munchoq qimirlamasligi uchun nima qilinadi?", ["Har munchoqdan keyin sim asosga o'raladi", "Yelim bilan yopishtiriladi xolos"], 0),
            ("Sim uchlari qayerga yashiriladi?", ["Ichki tomonga", "Tashqariga"], 0),
            ("Kichik bolalar uchun nimaga e'tibor berish kerak?", ["Mayda munchoqlar mahkamligi", "Hech narsaga"], 0),
        ],
    },
    {
        "title": "Bolalar uchun diadema",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "boshlangich",
        "theory": (
            "Diadema — boshning old qismini bezaydigan, o'rtasi balandroq gardish. Bolalar bayrami va to'ylar uchun ko'p so'raladi.\n\n"
            "• Avval qog'ozga shaklini chizing: o'rtasi baland, chetlari pastroq.\n"
            "• Sim bilan alohida «gulcha» yoki «tojcha» elementlarini yasang, keyin asosga o'rnating.\n"
            "• Elementlarni o'rtadan chetga qarab simmetrik joylashtiring.\n"
            "• Yengil munchoqlardan foydalaning — og'ir diadema boshdan sirpanadi."
        ),
        "task": "Qog'ozga diadema eskizini chizing va unga asoslanib bitta bolalar diademasini yasang.",
        "video": {"id": "IWwPIN85vSQ", "lang": "ru",
                  "title": "Диадема своими руками мастер класс",
                  "channel": "ВсемБусики",
                  "why": "Munchoqdan bolalar diademasini yasashni oddiy ko'rsatadi."},
        "quiz": [
            ("Diadema elementlari qanday joylashtiriladi?", ["O'rtadan chetga simmetrik", "Tartibsiz"], 0),
            ("Nega yengil munchoq tanlanadi?", ["Og'ir diadema sirpanadi", "Arzonroq bo'lgani uchun xolos"], 0),
            ("Ishni nimadan boshlash kerak?", ["Qog'ozda eskiz chizishdan", "Darhol simni kesishdan"], 0),
        ],
    },
    {
        "title": "Zirak va zanjircha: kichik to'plam",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "orta",
        "theory": (
            "Zirak (sirg'a) va unga mos zanjircha (sepochka) to'plami sovg'a sifatida yaxshi sotiladi.\n\n"
            "• Shtift (pin) uchiga munchoq tering, ombir bilan halqa qilib buking — bu «pinlash» usuli.\n"
            "• Ikkala zirakni bir vaqtda, bosqichma-bosqich yasang: uzunligi bir xil chiqadi.\n"
            "• Zanjircha uchun ham xuddi shu munchoqlardan foydalaning — to'plam yaxlit ko'rinadi.\n"
            "• Tayyor zirakni kartochkaga qadab qadoqlang."
        ),
        "task": "Bir juft zirak va unga mos zanjircha yasang. Ikkala zirak uzunligini chizg'ich bilan solishtiring.",
        "video": {"id": "8UjMCw_qjqc", "lang": "uz-latn",
                  "title": "Komplekt Sepochka Va Zirak yasash | Kumushoy taqinchoqlari 👑",
                  "channel": "Kumushoy taqinchoqlari 👑",
                  "why": "O'zbek tilida: zanjircha va zirak to'plamini yasash."},
        "quiz": [
            ("«Pinlash» nima?", ["Shtiftga munchoq terib, uchini halqa qilish", "Leskani tugish"], 0),
            ("Ziraklar bir xil chiqishi uchun nima qilinadi?", ["Ikkalasi bir vaqtda yasaladi", "Biri tugagach ikkinchisi"], 0),
            ("To'plam yaxlit ko'rinishi uchun nima kerak?", ["Bir xil munchoqlar", "Har xil munchoqlar"], 0),
        ],
    },
    {
        "title": "Obodok: munchoqdan naqsh",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "orta",
        "theory": (
            "Ikki o'lchamdagi munchoqni (masalan, 6 mm va 2,5 mm) almashtirib, obodokda chiroyli naqsh hosil qilish mumkin.\n\n"
            "• Avval naqshni stolda terib ko'ring: katta — kichik — katta.\n"
            "• Leskani asosga mahkamlab, naqshni qatorma-qator davom ettiring.\n"
            "• Har 3–4 sm da leskani asosga qo'shimcha mahkamlang.\n"
            "• Oxirida uchlarini asos ichiga yashirib, ozgina shaffof yelim bilan qotiring."
        ),
        "task": "Ikki o'lchamdagi munchoqdan naqshli obodok yasang va uni kunduzgi yorug'likda rasmga oling.",
        "video": {"id": "TraSlDzcDNI", "lang": "ru",
                  "title": "#МК - Ободок из бусин 6 и 2.5мм | #Tutorial - The rim is made of 6 and 2.5mm beads",
                  "channel": "Olesya Litvinenko",
                  "why": "Taniqli bisser ustasi Olesya Litvinenkoning batafsil master-klassi."},
        "quiz": [
            ("Naqshni boshlashdan oldin nima qilinadi?", ["Stolda terib ko'riladi", "Hech narsa"], 0),
            ("Leska qanchalik tez-tez asosga mahkamlanadi?", ["Har 3–4 sm da", "Faqat oxirida"], 0),
            ("Uchlari qanday qotiriladi?", ["Ichkariga yashirib, ozgina yelim bilan", "Tashqarida qoldiriladi"], 0),
        ],
    },
    {
        "title": "Obodok: bisserdan «kosichka»",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "orta",
        "theory": (
            "«Kosichka» (o'rim) usulida bisserdan to'qilgan tasma obodok ustiga o'raladi — natija qimmatbaho taqinchoqdek ko'rinadi.\n\n"
            "• Avval obodok uzunligiga teng bisser tasmasini to'qing.\n"
            "• Uch tasmani soch o'rgandek o'rib, kosichka hosil qiling.\n"
            "• Kosichkani asosga yelim va ip bilan mahkamlang, uchlarini lenta bilan yoping.\n\n"
            "Bir xil uslubda kelinlar va o'smir qizlar uchun obodoklar to'plamini tayyorlash mumkin."
        ),
        "task": "Obodok uzunligini o'lchang, uch tasma to'qib, kosichkali obodok yasang.",
        "video": {"id": "mOW2Xfh23is", "lang": "ru",
                  "title": "Ободок плетеный из бисера Косичка из бисера легко и просто Мастер класс\\Master diy канзаши",
                  "channel": "Валентина Славская",
                  "why": "Bisserdan kosichkali obodokni oson tushuntiradi."},
        "quiz": [
            ("Kosichka uchun nechta tasma o'riladi?", ["3 ta", "1 ta", "10 ta"], 0),
            ("Tasma uzunligi nimaga teng bo'ladi?", ["Obodok uzunligiga", "Ixtiyoriy"], 0),
            ("Uchlari nima bilan yopiladi?", ["Lenta bilan", "Ochiq qoladi"], 0),
        ],
    },
    {
        "title": "Simdan diadema",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "orta",
        "theory": (
            "Sim (0,3–0,5 mm) bilan ishlash diademaga hajm va balandlik beradi.\n\n"
            "• Sim elementlarini (barglar, gulchalar) alohida buraladi, keyin asosga o'raladi.\n"
            "• Ingichka sim munchoqlarni terish uchun, qalinroq sim karkas uchun ishlatiladi.\n"
            "• Simni burashda ombirdan foydalaning — qo'l tez charchamaydi va sim sinmaydi.\n"
            "• Tayyor diademaning ichki tomonini lenta bilan o'rang — boshni tirnamaydi."
        ),
        "task": "Simdan 5 ta element (barg yoki gul) yasang va ularni asosga o'rnatib diadema hosil qiling.",
        "video": {"id": "HHn4XbjV5MY", "lang": "ru",
                  "title": "Диадема из проволоки и бусин своими руками",
                  "channel": "Єлізавета Уманець",
                  "why": "Sim va munchoqdan diadema yasash usulini ko'rsatadi."},
        "quiz": [
            ("Karkas uchun qanday sim kerak?", ["Qalinroq", "Eng ingichka"], 0),
            ("Diademaning ichki tomoni nima bilan o'raladi?", ["Lenta bilan", "Hech nima"], 0),
            ("Simni burashda nima yordam beradi?", ["Ombir", "Qaychi"], 0),
        ],
    },
    {
        "title": "Marjon (kolye) boshlovchilar uchun",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "orta",
        "theory": (
            "Marjon — zebigardon va to'plamlarga tayyorgarlik. Bunda bisser va munchoqlar ikki ignada qatorlab teriladi.\n\n"
            "• Bo'yin aylanasini o'lchab, unga 4–6 sm qo'shing — erkin turadi.\n"
            "• Sxemani qog'ozda chizib, munchoq tartibini belgilang.\n"
            "• Qisqichni (zamochek) ikki uchiga mustahkam ulang, leskani 2 marta orqaga o'tkazing.\n"
            "• Tayyor marjonni yumshoq qopchada saqlang — leska ezilmaydi."
        ),
        "task": "O'z bo'yin o'lchamingizga bitta oddiy marjon yasang va unga mos zirakni avvalgi darsdagidek tayyorlang.",
        "video": {"id": "fvvaTYJdAyo", "lang": "ru",
                  "title": "Бисероплетение. Украшение из бисера. КОЛЬЕ. Мастер класс. Пошаговый МК для начинающих.",
                  "channel": "1.Украшения, Деревья и Цветы из бисера",
                  "why": "Marjonni boshlovchilar uchun qadamma-qadam ko'rsatadi."},
        "quiz": [
            ("Marjon uzunligi bo'yin aylanasidan qancha ko'p olinadi?", ["4–6 sm", "50 sm", "Teng"], 0),
            ("Qisqich qanday mustahkamlanadi?", ["Leska 2 marta orqaga o'tkaziladi", "Yelim bilan xolos"], 0),
            ("Marjon qayerda saqlanadi?", ["Yumshoq qopchada", "Ochiq joyda"], 0),
        ],
    },
    {
        "title": "Tillaqosh: marvaridli toj",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "yuqori",
        "theory": (
            "Tillaqosh — o'zbek kelinlari va bayramlar uchun milliy bosh bezagi. Bugun uni marvarid taqlidi va zarhal "
            "furnituradan uyda yasab, buyurtmaga sotish mumkin.\n\n"
            "• Avval eskiz: o'rtadagi asosiy element va ikki yon tomondagi simmetrik qismlar.\n"
            "• Karkasni qalin simdan yasang, marvaridlarni ingichka sim bilan qatorlab o'rang.\n"
            "• Milliy uslub uchun oltinrang furnitura va qizil yoki yashil toshchalardan foydalaning.\n"
            "• Buyurtmachi bilan o'lcham, rang va muddatni oldindan yozma kelishib oling.\n\n"
            "Tillaqosh qimmat buyum: narxni mehnat soatlarini hisobga olgan holda Kalkulyatorda hisoblang."
        ),
        "task": "Tillaqosh eskizini chizing, kerakli materiallar ro'yxatini tuzing va narxini Kalkulyatorda hisoblang. Keyin kichik o'lchamdagi namunani yasang.",
        "video": {"id": "JOAztjkC1Iw", "lang": "uz-cyrl",
                  "title": "Жемчугли тиллакош ясаш/ Корона королевы/ Crown/  Diadem /Изготовление тиллакоша",
                  "channel": "Dinar HandMade",
                  "why": "O'zbek tilida: marvaridli tillaqosh yasash."},
        "quiz": [
            ("Tillaqosh qanday buyum?", ["Milliy bosh bezagi", "Bilakuzuk", "Kamar"], 0),
            ("Milliy uslub uchun qanday furnitura mos?", ["Oltinrang", "Faqat plastmassa"], 0),
            ("Buyurtmachi bilan nimani oldindan kelishish kerak?", ["O'lcham, rang va muddatni yozma", "Hech narsani"], 0),
        ],
    },
    {
        "title": "Zebigardon: kelin bo'yinbog'i",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "yuqori",
        "theory": (
            "Zebigardon — ko'krak va bo'yinni bezaydigan keng milliy bo'yinbog', ko'pincha tillaqosh bilan to'plam qilinadi.\n\n"
            "• O'rtadagi asosiy medalyondan boshlang, keyin yon zanjirlarni simmetrik qo'shing.\n"
            "• Og'irlik bo'yinga teng tushishi uchun ikki yondagi elementlar soni bir xil bo'lsin.\n"
            "• Tillaqosh bilan bir xil rang va toshlardan foydalanib, to'plam qiling — narxi oshadi.\n"
            "• Qimmat buyumni chiroyli qutida, parvarish kartochkasi bilan topshiring."
        ),
        "task": "Zebigardon eskizini tillaqosh bilan bir uslubda chizing va o'rtadagi medalyonni yasang.",
        "video": {"id": "apHSu_QkZHs", "lang": "uz-latn",
                  "title": "Zibigardon yasash",
                  "channel": "OLMOSLAR OLAMI",
                  "why": "O'zbek tilida: kelinlar uchun zebigardon yasash."},
        "quiz": [
            ("Zebigardonni nimadan boshlash kerak?", ["O'rtadagi medalyondan", "Qisqichdan"], 0),
            ("Og'irlik teng tushishi uchun nima qilinadi?", ["Ikki yon elementlar soni teng bo'ladi", "Bir tomon og'irroq qilinadi"], 0),
            ("Narxni oshirish uchun nima qilish mumkin?", ["Tillaqosh bilan to'plam qilish", "Qadoqsiz berish"], 0),
        ],
    },
    {
        "title": "Kelin diademasi",
        "approval_note": OWNER_REQUEST_NOTE,
        "level": "yuqori",
        "theory": (
            "To'y diademasi — eng qimmat va eng ko'p vaqt talab qiladigan buyumlardan biri. Bu darsda olingan barcha ko'nikmalar birlashadi.\n\n"
            "• Kelinning soch turmagi va libosiga mos shakl tanlang (rasmini so'rang).\n"
            "• Kristall va marvaridlarni almashtirib, yorug'likda yaltiraydigan kompozitsiya tuzing.\n"
            "• Ishni bir necha kunga bo'ling va har bosqichni rasmga olib, buyurtmachiga ko'rsatib boring.\n"
            "• Oldindan to'lov va topshirish sanasini yozma kelishib oling."
        ),
        "task": "Kelin diademasi uchun eskiz va materiallar ro'yxatini tayyorlang. Videodagi 1-qismni bosqichma-bosqich takrorlang.",
        "video": {"id": "9bcTLDRcdbk", "lang": "ru",
                  "title": "Работы из бисера.  1 часть. Свадебная Диадема. Украшение для волос. Своими руками. Мастер класс.",
                  "channel": "1.Украшения, Деревья и Цветы из бисера",
                  "why": "To'y diademasining batafsil master-klassi (1-qism)."},
        "quiz": [
            ("Diadema shakli nimaga qarab tanlanadi?", ["Soch turmagi va libosga", "Tasodifan"], 0),
            ("Katta buyurtmada nima qilish foydali?", ["Har bosqichni buyurtmachiga ko'rsatish", "Oxirigacha hech narsa ko'rsatmaslik"], 0),
            ("To'lov va muddat qanday kelishiladi?", ["Yozma ravishda", "Og'zaki"], 0),
        ],
    },
]
