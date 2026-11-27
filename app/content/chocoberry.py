"""Chocoberry va chocobox kursi: shokoladli qulupnaydan sovg'a qutisi yig'ish va sotishgacha.

Videolar 2026-11-26 da YouTube oEmbed orqali tekshirildi (mavjud, joylashtirishga ruxsat bor).
O'zbek tilida mos video juda kam topildi; ko'pchiligi rus tilida. Video tili sarlavhaga qarab
taxmin qilingan - admin "Kontent tekshiruvi" sahifasida tilni to'g'rilashi mumkin.
Barcha darslar "unchecked" holatda kiritiladi.

Oziq-ovqat xavfsizligi bo'yicha raqamlar (temperlash harorati, saqlash muddati) umumiy qabul qilingan
qiymatlar; darsda "shokolad qadog'idagi ko'rsatmaga qarang" va "taxminiy" deb yozilgan.
"""

CRAFT = {
    "slug": "chocoberry",
    "name": "Chocoberry va chocobox",
    "description": "Shokoladli qulupnay tayyorlash, bezash, sovg'a qutisi (chocobox) yig'ish va buyurtmaga sotish.",
}

LESSONS = [
    # ------------------------------------------------------------------ BOSHLANG'ICH
    {
        "title": "Chocoberry nima va nimalar kerak",
        "level": "boshlangich",
        "theory": (
            "Chocoberry — shokoladga botirilgan yangi qulupnay. Chocobox — shunday qulupnaylar (ba'zan boshqa mevalar, "
            "shirinliklar va gullar bilan) chiroyli qutiga terilgan sovg'a.\n\n"
            "Boshlash uchun kerak:\n"
            "• Yangi, qattiq qulupnay (bandi bilan).\n"
            "• Shokolad: qora, sutli yoki oq.\n"
            "• Ikki idish (suv hammomi uchun) yoki mikroto'lqinli pech uchun idish.\n"
            "• Silikon kurakcha, pergament (pishirish qog'ozi), shpajkalar yoki tish kovlagich.\n"
            "• Oshxona termometri — temperlash uchun juda foydali (keyingi darslarda).\n"
            "• Bezak: sepmalar (posipka), maydalangan yong'oq, kokos qirindisi.\n\n"
            "Eng muhim qoida: ish joyi, idishlar va qo'llar toza va QURUQ bo'lsin. Shokoladga bir tomchi suv tushsa, u quyulib, ishdan chiqadi."
        ),
        "task": "Daftaringizga «Chocoberry daftari» oching. Kerakli narsalar ro'yxatini yozib, uyingizda bor-yo'qligini belgilang. "
                "Yaqin bozor yoki do'kondagi qulupnay va shokolad narxlarini yozib qo'ying — keyin narx hisoblashda kerak bo'ladi.",
        "video": {"id": "v94pw-AFhlo", "lang": "uz-latn",
                  "title": "Easy Chocolate Covered Strawberries😍Oson Shokoladli Qulupnaylar😍",
                  "channel": "Nilufar Cocina",
                  "why": "Eng oddiy usulni boshidan oxirigacha ko'rsatadi; sarlavhasi o'zbekcha (tilni tekshiring)."},
        "quiz": [
            ("Shokoladga suv tushsa nima bo'ladi?", ["Yaxshiroq eriydi", "Quyulib, ishdan chiqadi", "Hech narsa"], 1),
            ("Chocobox nima?", ["Shokolad turi", "Shokoladli qulupnaylar terilgan sovg'a qutisi", "Qulupnay navi"], 1),
            ("Temperlash uchun qaysi asbob juda foydali?", ["Oshxona termometri", "Tarozi", "Mikser"], 0),
        ],
    },
    {
        "title": "Qulupnayni tanlash va tayyorlash",
        "level": "boshlangich",
        "theory": (
            "Chiroyli chocoberry yaxshi qulupnaydan boshlanadi.\n\n"
            "Tanlash:\n"
            "• Qattiq, yaltiroq, bir xil kattalikdagi, dog'siz va ezilmagan qulupnay oling.\n"
            "• Yashil bandi (yaprog'i) yangi bo'lsin — u ushlash uchun ham, ko'rinish uchun ham kerak.\n\n"
            "Tayyorlash:\n"
            "1. Bandini yulmasdan, sovuq suvda ehtiyotkorlik bilan yuving.\n"
            "2. Qog'oz sochiq ustiga yoyib, har birini artib chiqing va to'liq quriting (kamida 30–60 daqiqa).\n"
            "3. Qulupnay juda sovuq bo'lmasin: muzlatgichdan to'g'ridan-to'g'ri olingan mevada namlik paydo bo'lib, "
            "shokolad yaxshi yopishmaydi yoki yorilishi mumkin.\n\n"
            "Esda tuting: ozgina namlik ham shokoladni buzadi — quritish eng muhim bosqich."
        ),
        "task": "500 g qulupnay oling: eng chiroyli 10–12 tasini tanlab, yuving va quriting. Qolganlarini oila uchun qoldiring. "
                "Quritishga qancha vaqt ketganini daftarga yozing.",
        "video": {"id": "7luroSSZGCo", "lang": "uz-latn",
                  "title": "Клубника В Шоколаде. Shokolad bilan Qoplangan Qulupnay.",
                  "channel": "Rano’s Kitchen",
                  "why": "Qulupnayni tayyorlash va qoplashni ko'rsatadi; sarlavha o'zbek-rus tilida (tilni tekshiring)."},
        "quiz": [
            ("Qulupnayni qachon yuvamiz?", ["Bandini yulgandan keyin", "Bandi bilan, ehtiyotkorlik bilan"], 1),
            ("Botirishdan oldin qulupnay qanday bo'lishi kerak?", ["Ho'l", "To'liq quruq"], 1),
            ("Muzlatgichdan to'g'ridan-to'g'ri olingan qulupnayning muammosi?", ["Ustida namlik paydo bo'ladi", "Mazasi yo'qoladi"], 0),
        ],
    },
    {
        "title": "Shokolad turlari: haqiqiy shokolad va glazur",
        "level": "boshlangich",
        "theory": (
            "Do'konda ikki xil mahsulot sotiladi:\n\n"
            "• Haqiqiy shokolad — tarkibida kakao moyi bor. Mazasi yaxshi, lekin yaltiroq va qarsillaydigan bo'lishi uchun "
            "temperlash kerak (5–6-darslar). Temperlanmasa, xira bo'lib, oq dog'lar paydo bo'lishi mumkin.\n"
            "• Glazur (kompound, «konditer glazuri») — kakao moyi o'rniga o'simlik yog'i ishlatilgan. Temperlash shart emas, "
            "oson ishlanadi, arzon. Lekin mazasi va sifati pastroq.\n\n"
            "Qadoqdagi tarkibni o'qing: «kakao moyi» birinchi o'rinlarda bo'lsa — haqiqiy shokolad; «o'simlik yog'i», "
            "«kakao moyi ekvivalenti» bo'lsa — glazur.\n\n"
            "Boshlovchilar ko'pincha glazurdan boshlaydi, keyin haqiqiy shokoladga o'tadi. Mijozga qaysi birini "
            "ishlatganingizni halol ayting."
        ),
        "task": "Do'konda 2 xil shokolad va 1 ta glazurning tarkibini o'qing (rasmga oling). Qaysi biri haqiqiy shokolad "
                "ekanini daftarga yozing va narxlarini solishtiring.",
        "video": {"id": "0VgFb3KTQiI", "lang": "ru",
                  "title": "Как сделать клубнику в шоколаде в домашних условиях",
                  "channel": "Кулинарные практики",
                  "why": "Uy sharoitida shokolad tanlash va qulupnay qoplashni tushuntiradi."},
        "quiz": [
            ("Qaysi mahsulot temperlashni talab qiladi?", ["Haqiqiy shokolad (kakao moyi bilan)", "Glazur (kompound)"], 0),
            ("Glazurda kakao moyi o'rniga nima bor?", ["O'simlik yog'i", "Sariyog'"], 0),
            ("Temperlanmagan haqiqiy shokoladda nima bo'lishi mumkin?", ["Xira bo'ladi, oq dog'lar chiqadi", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Shokoladni eritish va birinchi botirish",
        "level": "boshlangich",
        "theory": (
            "Eritishning ikki usuli:\n\n"
            "1. Suv hammomi: kastryulda suvni qaynamasdan ilitib, ustiga quruq idishda maydalangan shokoladni qo'ying. "
            "Idish tubi suvga tegmasin, bug' shokoladga kirmasin. Kurakcha bilan aralashtirib turing.\n"
            "2. Mikroto'lqinli pech: 15–20 soniyadan qizdirib, har safar aralashtiring. Ko'p qizdirsangiz shokolad kuyadi.\n\n"
            "Botirish:\n"
            "• Qulupnayni bandidan ushlab, 3/4 qismigacha botiring.\n"
            "• Ortiqcha shokoladni idish chetiga tegizib, aylantirib to'king.\n"
            "• Pergament ustiga yotqizing va qotguncha qo'zg'atmang.\n\n"
            "Shokolad juda quyuq bo'lsa, qatlam qalin va notekis chiqadi; juda issiq bo'lsa, oqib ketadi."
        ),
        "task": "Glazur yoki shokolad bilan 6 ta qulupnay tayyorlang. Qaysi biri eng chiroyli chiqqanini va nima uchunligini "
                "daftarga yozing. Rasmga oling — bu sizning birinchi portfolioingiz.",
        "video": {"id": "_trA7JDRSK0", "lang": "ru",
                  "title": "клубника в шоколаде. Подробно, понятно и просто!!!",
                  "channel": "tortocake",
                  "why": "Eritish va botirish jarayonini batafsil, sekin ko'rsatadi."},
        "quiz": [
            ("Suv hammomida nimaga yo'l qo'ymaslik kerak?", ["Bug' va suv shokoladga tushishiga", "Aralashtirishga"], 0),
            ("Mikroto'lqinli pechda qanday eritiladi?", ["15–20 soniyadan, aralashtirib", "Bir marta 5 daqiqa"], 0),
            ("Botirilgan qulupnayni qayerga qo'yamiz?", ["Pergament ustiga", "To'g'ridan-to'g'ri likopchaga ho'l holda"], 0),
        ],
    },
    # ------------------------------------------------------------------ O'RTA
    {
        "title": "Temperlash: nima uchun va qanday",
        "level": "orta",
        "theory": (
            "Temperlash — haqiqiy shokoladni ma'lum haroratlarda eritib-sovutish. Shunda kakao moyi to'g'ri kristallanadi: "
            "shokolad yaltiroq, qarsillaydigan bo'ladi va qo'lda tez erimaydi.\n\n"
            "Eng oson usul — «urug'» (podmes) usuli:\n"
            "1. Shokoladning taxminan 2/3 qismini to'liq eriting.\n"
            "2. Qolgan 1/3 maydalangan shokoladni qo'shib, u erib, massa ishchi haroratgacha soviguncha aralashtiring.\n\n"
            "Taxminiy haroratlar (aniq qiymat shokolad qadog'ida yoziladi):\n"
            "• Qora: eritish 45–50 °C → ishchi 31–32 °C.\n"
            "• Sutli: eritish 40–45 °C → ishchi 29–30 °C.\n"
            "• Oq: eritish 40 °C atrofida → ishchi 28–29 °C.\n\n"
            "Tekshirish: kurakcha uchini shokoladga botirib, stolga qo'ying. Xona haroratida 3–5 daqiqada tekis va "
            "yaltiroq qotsa — temperlash muvaffaqiyatli."
        ),
        "task": "100 g haqiqiy shokoladni urug' usulida temperlang va kurakcha testini qiling. Natijani (yaltiroqmi, xirami, "
                "qancha vaqtda qotdi) daftarga yozing.",
        "video": {"id": "3MWYls3_21o", "lang": "ru",
                  "title": "Темперирование Шоколада ✧ Самый Простой и Быстрый Способ",
                  "channel": "Готовим с Ириной Хлебниковой",
                  "why": "Temperlashning eng oddiy usulini aniq ko'rsatadi."},
        "quiz": [
            ("Temperlashdan maqsad nima?", ["Shokolad yaltiroq va qarsillaydigan bo'lishi", "Shokoladni shirinroq qilish"], 0),
            ("«Urug'» usulida nima qilinadi?", ["Erigan shokoladga maydalangan shokolad qo'shiladi", "Suv qo'shiladi"], 0),
            ("Temperlashni qanday tekshiramiz?", ["Kurakcha testi bilan", "Ta'mini ko'rib"], 0),
        ],
    },
    {
        "title": "Qulupnay uchun temperlash amaliyoti",
        "level": "orta",
        "theory": (
            "Temperlangan shokolad ishchi haroratda tez quyuqlashadi, shuning uchun:\n"
            "• Hammasini oldindan tayyorlang: quruq qulupnay, pergament, bezaklar.\n"
            "• Shokolad soviy boshlasa, 5–10 soniya ilitib oling, lekin ishchi haroratdan oshirmang — aks holda "
            "qayta temperlash kerak bo'ladi.\n"
            "• Xona salqin bo'lsin (taxminan 18–22 °C). Issiq xonada shokolad sekin qotadi va xira bo'ladi.\n"
            "• Qotgan qulupnayni muzlatgichga darhol qo'ymang: haroratning keskin o'zgarishi namlik va dog' beradi."
        ),
        "task": "Temperlangan shokolad bilan 10 ta qulupnay tayyorlang. 1 soatdan keyin ularni 3-darsdagi temperlanmagan "
                "variant bilan solishtiring va farqni yozing.",
        "video": {"id": "qzIelk5jE0Y", "lang": "ru",
                  "title": "Темперирование шоколада для клубники!",
                  "channel": "Алина Черенцова",
                  "why": "Aynan qulupnay uchun temperlashni amalda ko'rsatadi."},
        "quiz": [
            ("Shokolad soviy boshlasa nima qilinadi?", ["Biroz ilitiladi, ishchi haroratdan oshirilmaydi", "Qaynatiladi"], 0),
            ("Ish uchun xona harorati qanday bo'lgani ma'qul?", ["Salqin, taxminan 18–22 °C", "Iloji boricha issiq"], 0),
            ("Qotgan qulupnayni darhol muzlatgichga qo'yish mumkinmi?", ["Ha, tezroq qotadi", "Yo'q, namlik va dog' paydo bo'ladi"], 1),
        ],
    },
    {
        "title": "Ko'p uchraydigan xatolar va sirlar",
        "level": "orta",
        "theory": (
            "Muammo → sabab:\n"
            "• Shokolad oqib ketdi, qulupnay tagida «oyoq» paydo bo'ldi → ortiqcha shokolad to'kilmagan.\n"
            "• Qulupnay atrofida suyuqlik chiqdi → meva ho'l edi yoki ezilgan edi.\n"
            "• Shokolad yorildi → qulupnay juda sovuq edi.\n"
            "• Oq chiziqlar, xiralik → shokolad temperlanmagan yoki qizib ketgan.\n"
            "• Shokolad quyulib, donador bo'ldi → suv yoki bug' tushgan, yoki kuygan.\n\n"
            "Sirlar: bir xil kattalikdagi qulupnay tanlang; bezakni shokolad qotmasidan sepib qo'ying; "
            "ortiqcha shokoladni tashlamang — keyingi safar ishlatsa bo'ladi."
        ),
        "task": "O'zingizning oldingi ishlaringizni ko'rib chiqing va eng ko'p uchragan 2 ta xatoni toping. "
                "Sababini yozib, tuzatilgan holda 6 ta qulupnay qayta tayyorlang.",
        "video": {"id": "gjqyFZczaLI", "lang": "ru",
                  "title": "КЛУБНИКА в ШОКОЛАДЕ ☆ Все СЕКРЕТЫ",
                  "channel": "Yuliya Small",
                  "why": "Ko'p uchraydigan xatolar va ularni oldini olish sirlarini jamlagan."},
        "quiz": [
            ("Qulupnay atrofida suyuqlik chiqsa, sababi?", ["Meva ho'l yoki ezilgan edi", "Shokolad juda shirin"], 0),
            ("Shokolad yorilishining sababi ko'pincha nima?", ["Qulupnay juda sovuq", "Qulupnay juda katta"], 0),
            ("Bezak qachon sepiladi?", ["Shokolad qotmasidan oldin", "Shokolad to'liq qotgandan keyin"], 0),
        ],
    },
    {
        "title": "Bezash: chiziqlar, sepmalar va sovg'abop ko'rinish",
        "level": "orta",
        "theory": (
            "Bezak — mahsulotni sovg'aga aylantiradi va narxini oshiradi.\n\n"
            "Usullar:\n"
            "• Chiziqlar: boshqa rangdagi (masalan, oq) shokoladni kichik qopchaga (kornetik) solib, uchini kesib, "
            "qotgan qulupnay ustiga ingichka chiziqlar torting.\n"
            "• Sepmalar: shokolad qotmasidan oldin qulupnayni sepma, maydalangan yong'oq yoki kokosga tekkizing.\n"
            "• Ikki rang: avval bir rangga botirib qotiring, keyin pastki qismini ikkinchi rangga.\n"
            "• Rangli oq shokolad: faqat yog'da eriydigan (shokolad uchun) bo'yoq ishlating — suvli bo'yoq shokoladni buzadi.\n\n"
            "Allergiya: yong'oq, sut, kunjut ishlatgan bo'lsangiz, mijozga albatta ayting."
        ),
        "task": "3 xil bezakda 9 ta qulupnay tayyorlang (har biridan 3 tadan). Rasmga olib, qaysi birini mijoz ko'proq "
                "tanlashi mumkinligini oila a'zolaringizdan so'rang.",
        "video": {"id": "73RusjME4cE", "lang": "ru",
                  "title": "~КЛУБНИКА В ШОКОЛАДЕ• оригинальный подарок ~ Shokoladli qulupnaylar",
                  "channel": "La cucina Uz",
                  "why": "Sovg'abop bezashni ko'rsatadi; o'zbek kanali, sarlavha rus-o'zbek tilida (tilni tekshiring)."},
        "quiz": [
            ("Oq shokoladni bo'yash uchun qanday bo'yoq kerak?", ["Yog'da eriydigan", "Suvli"], 0),
            ("Chiziqlar nima bilan tortiladi?", ["Kornetik (kichik qopcha) bilan", "Cho'tka bilan"], 0),
            ("Yong'oq ishlatsangiz mijozga nima deysiz?", ["Allergiya haqida ogohlantiraman", "Hech narsa"], 0),
        ],
    },
    # ------------------------------------------------------------------ YUQORI: CHOCOBOX
    {
        "title": "Chocobox uchun quti tanlash va yig'ish",
        "level": "yuqori",
        "theory": (
            "Quti — chocobox narxining muhim qismi.\n\n"
            "Turlari:\n"
            "• Oynali (shaffof qopqoqli) konditer qutisi — qulupnay ko'rinib turadi, eng ko'p ishlatiladi.\n"
            "• Shlyapa qutisi (dumaloq) — qulupnay va gullar bilan.\n"
            "• Kichik qutichalar — 4–6 dona uchun, arzon sovg'a.\n\n"
            "Muhim:\n"
            "• Faqat oziq-ovqat uchun mo'ljallangan quti va ichki qog'oz ishlating.\n"
            "• Qulupnay har biri kapsula (qog'oz stakancha) ichida tursa, bir-biriga yopishmaydi va chiroyli ko'rinadi.\n"
            "• Qutining o'lchami qulupnay soniga mos bo'lsin: bo'sh joy qolsa, yo'lda siljiydi."
        ),
        "task": "Bitta oynali quti va kapsulalar sotib oling (yoki narxini aniqlang). Qutini yig'ib, ichiga 9 yoki 12 ta "
                "joylashuvni qog'ozda chizib ko'ring. Quti va kapsula narxini daftarga yozing.",
        "video": {"id": "JXchhT_E_Iw", "lang": "ru",
                  "title": "Сборка кондитерской коробки для клубники в шоколаде с окном и съемной крышкой",
                  "channel": "KOROBKI39",
                  "why": "Shokoladli qulupnay uchun oynali qutini yig'ishni ko'rsatadi."},
        "quiz": [
            ("Chocobox uchun qanday quti ishlatiladi?", ["Oziq-ovqat uchun mo'ljallangan", "Har qanday karton"], 0),
            ("Kapsula (qog'oz stakancha) nima uchun kerak?", ["Qulupnaylar yopishmasligi va chiroyli turishi uchun", "Shunchaki"], 0),
            ("Qutida bo'sh joy qolsa nima bo'ladi?", ["Yo'lda qulupnaylar siljiydi", "Hech narsa"], 0),
        ],
    },
    {
        "title": "Berry box: shlyapa qutida kompozitsiya",
        "level": "yuqori",
        "theory": (
            "Kompozitsiya — qulupnaylarni rang va shakl bo'yicha chiroyli joylashtirish.\n\n"
            "Qoidalar:\n"
            "• Avval eng katta va chiroyli qulupnaylarni markazga yoki old tomonga qo'ying.\n"
            "• Ranglarni almashtirib joylang (qora–oq–pushti), bir xil rang yonma-yon ko'p bo'lmasin.\n"
            "• Bo'sh joylarni yangi rezavorlar (ko'k, malina), makaron yoki kichik shirinliklar bilan to'ldiring.\n"
            "• Tirik gul ishlatsangiz, oziq-ovqatga bevosita tegmasin — plyonka yoki alohida qism bilan ajrating.\n\n"
            "Yig'ishni yetkazishdan oldin, imkon qadar kech qiling — mahsulot yangi tursin."
        ),
        "task": "Bitta kichik berry box yig'ing (9–12 qulupnay + boshqa rezavor). Yuqoridan va yon tomondan rasmga oling. "
                "Ranglar muvozanatini baholang.",
        "video": {"id": "Pl6-OpffZTQ", "lang": "ru",
                  "title": "Клубника в шоколаде с ягодами в шляпной коробке. Мастер-класс.",
                  "channel": "Фруктовый мастер",
                  "why": "Shlyapa qutida qulupnay va rezavorlardan kompozitsiya yig'ishni ko'rsatadi."},
        "quiz": [
            ("Eng chiroyli qulupnaylar qayerga qo'yiladi?", ["Markazga yoki old tomonga", "Tagiga"], 0),
            ("Tirik gul ishlatganda nimaga e'tibor beriladi?", ["Oziq-ovqatga bevosita tegmasligiga", "Ko'proq gul qo'yishga"], 0),
            ("Qutini qachon yig'gan ma'qul?", ["Yetkazishdan oldin, imkon qadar kech", "Bir hafta oldin"], 0),
        ],
    },
    {
        "title": "Qulupnay buketi",
        "level": "yuqori",
        "theory": (
            "Buket — shpajkalarga o'rnatilgan shokoladli qulupnaylardan gul guldastasiga o'xshash sovg'a. "
            "Bu eng qimmat sotiladigan mahsulotlardan biri.\n\n"
            "Asosiy qadamlar:\n"
            "1. Qulupnaylarni shpajkaga bandi tomondan emas, pastdan mahkam o'rnating (shokolad qotgach).\n"
            "2. Asos sifatida gubka yoki zich qog'oz ishlatiladi; oziq-ovqatga tegadigan qismini plyonka bilan o'rang.\n"
            "3. Markazdan chetga qarab, bir oz qiyalatib terib chiqing.\n"
            "4. Tashqarisini o'rash qog'ozi va lenta bilan bezang.\n\n"
            "Buket og'ir bo'ladi — mijozga uni qanday ushlash va saqlashni tushuntiring."
        ),
        "task": "7–9 qulupnaydan kichik buket yasang. Unga ketgan vaqt va materiallar narxini yozing — keyingi darsda narx hisoblaysiz.",
        "video": {"id": "u0x1hsL_u94", "lang": "ru",
                  "title": "ШИКАРНЫЙ БУКЕТ из клубники своими руками. Клубника в шоколаде Мастер-класс.",
                  "channel": "Я хозяйка",
                  "why": "Qulupnay buketini bosqichma-bosqich yig'ishni ko'rsatadi."},
        "quiz": [
            ("Buket asosidagi gubka oziq-ovqatga tegsa nima qilinadi?", ["Plyonka bilan o'raladi", "Hech narsa"], 0),
            ("Qulupnaylar qanday tartibda teriladi?", ["Markazdan chetga, biroz qiyalatib", "Tasodifiy"], 0),
            ("Mijozga nimani tushuntirish kerak?", ["Qanday ushlash va saqlashni", "Hech narsani"], 0),
        ],
    },
    {
        "title": "Yakuniy loyiha: sotishga tayyorlash — saqlash, gigiyena va narx",
        "level": "yuqori",
        "theory": (
            "Buyurtma bilan ishlash uchun:\n\n"
            "Saqlash (taxminiy):\n"
            "• Shokoladli qulupnayni imkon qadar o'sha kuni yeyish yaxshi. Muzlatgichda yopiq qutida odatda 1–2 kungacha saqlanadi.\n"
            "• Mijozga «Bugun yoki ertaga yeng, muzlatgichda saqlang» deb yozilgan kichik kartochka qo'shing.\n\n"
            "Gigiyena:\n"
            "• Qo'lni yuving, sochni yoping, toza fartuk va bir martalik qo'lqop ishlating.\n"
            "• Ish stoli va idishlar toza; xom go'sht bilan bir joyda ishlamang.\n"
            "• Tarkibni (shokolad turi, yong'oq, sut, sepmalar) mijozga yozma bering.\n\n"
            "Rasmiy tomoni: uyda tayyorlangan oziq-ovqatni sotish uchun ro'yxatdan o'tish (masalan, o'zini o'zi band qilgan "
            "sifatida) va sanitariya talablari bo'lishi mumkin. Biz bu yerda aniq qoidalarni bera olmaymiz — "
            "mahalla faoli yoki soliq idorasidan so'rang.\n\n"
            "Narx: qulupnay, shokolad, quti, kapsula, bezak, yetkazish va vaqtingizni hisoblang — "
            "buning uchun platformadagi /kalkulyator bo'limidan foydalaning."
        ),
        "task": "To'liq chocobox tayyorlang: qulupnay, bezak, quti va saqlash kartochkasi bilan. Kalkulyatorda tannarx va sotish "
                "narxini hisoblang. Rasmlar va narxni Buyurtmalar doskasida xizmat taklif qilishda ishlating.",
        "video": {"id": "lq0D2gGHILg", "lang": "ru",
                  "title": "Композиция из клубники в шоколаде — съедобный букет своими руками",
                  "channel": "КЕЙКО | Кондитерская онлайн-школа",
                  "why": "Konditer maktabidan tayyor kompozitsiyani boshidan oxirigacha ko'rsatadi — yakuniy loyiha uchun."},
        "quiz": [
            ("Shokoladli qulupnay muzlatgichda taxminan qancha saqlanadi?", ["1–2 kun", "2 hafta", "1 oy"], 0),
            ("Mijozga yozma ravishda nima beriladi?", ["Tarkib va saqlash qoidasi", "Hech narsa"], 0),
            ("Narxni qanday hisoblaymiz?", ["Barcha xarajat va vaqtni kalkulyatorda", "Taxminan, ko'z bilan"], 0),
        ],
    },
]
