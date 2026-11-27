"""Handmade va bisser: bisserdan bilakuzuk, gul, sirg'a va taqinchoq to'plami.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi. O'zbek tilida 1 ta video (bilakuzuk yasash;
material turini admin tekshirsin), qolganlari rus tilida. Barcha darslar "unchecked" holatda kiritiladi.
"""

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
]
