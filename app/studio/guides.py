"""Static how-to content for the studio: taking measurements and simple clothing repairs."""
from __future__ import annotations

# Numbers match the labels drawn on the figure in studio/measure.html.
MEASURE_STEPS = [
    ("bust", "Lentani ko'krakning eng bo'rtiq joyidan, orqada kurak ustidan gorizontal o'tkazing."),
    ("waist", "Belning eng ingichka joyi. Topish uchun yonga egiling: burilgan joy — bel."),
    ("hip", "Sonning eng keng joyidan, dumba ustidan. Lenta pol bilan parallel bo'lsin."),
    ("shoulder", "Orqa tomondan, bir yelka uchidagi suyakdan ikkinchisigacha."),
    ("back_length", "Bo'yinni oldinga egsangiz chiqadigan suyakdan belgacha, umurtqa bo'ylab."),
    ("sleeve_length", "Yelka uchidan, qo'l biroz bukilgan holda, istalgan yeng uchigacha."),
    ("skirt_length", "Bel chizig'idan istalgan etak uzunligigacha, yon tomondan."),
]

MEASURE_TIPS = [
    "Yupqa kiyimda yoki ichki kiyimda o'lchang — qalin kiyim 2–4 sm qo'shib yuboradi.",
    "Tik turing, nafasni ushlamang, qorinni ichga tortmang.",
    "Lentani tortmang: lenta tanaga tegib tursin, ostiga bitta barmoq sig'sin.",
    "Belga ingichka ip yoki rezinka bog'lab qo'ying — bel chizig'i aniq ko'rinadi.",
    "Boshqa odam o'lchasa aniqroq chiqadi. Har bir o'lchamni darhol yozib qo'ying.",
    "Shubha bo'lsa, ikki marta o'lchang. Bir necha oyda bir o'lchamlarni yangilang.",
]

REPAIRS = [
    {
        "slug": "tugma",
        "title": "Tugma qadash",
        "time": "5 daqiqa",
        "tools": ["Igna", "Ip (kiyim rangida)", "Qaychi", "Gugurt cho'pi yoki to'g'nag'ich"],
        "steps": [
            "Ipni ikki qavat qilib ignaga o'tkazing, uchini tugun qiling.",
            "Tugma turadigan joyni belgilang. Ignani ichkaridan chiqarib, tugma teshigidan o'tkazing.",
            "Tugma ustiga gugurt cho'pini qo'ying va teshiklar orqali 5–6 marta tiking — tugma ostida bo'sh joy qoladi.",
            "Cho'pni oling. Ipni tugma ostiga 3–4 marta o'rab, 'oyoqcha' qiling.",
            "Ignani ichkariga chiqarib, 2–3 marta mahkamlab tugun qiling va ipni kesing.",
        ],
    },
    {
        "slug": "shim-qisqartirish",
        "title": "Shim uzunligini qisqartirish",
        "time": "30 daqiqa",
        "tools": ["Bo'r", "To'g'nag'ichlar", "Santimetr lenta", "Qaychi", "Ip", "Dazmol"],
        "steps": [
            "Shimni kiyib, kerakli uzunlikni to'g'nag'ich bilan belgilang (poyabzalda o'lchang).",
            "Shimni yechib, belgidan bir xil masofada bo'r bilan chiziq torting. Ikkala pochani solishtiring.",
            "Chiziqdan pastga 4 sm zaxira qoldirib, ortiqchasini kesing.",
            "Chetini yo'rmang yoki 1 sm bukib tiking.",
            "Yana 3 sm ichkariga bukib, dazmollang va yashirin chok yoki mashinada tiking.",
        ],
    },
    {
        "slug": "yeng-qisqartirish",
        "title": "Yengni qisqartirish",
        "time": "30 daqiqa",
        "tools": ["Bo'r", "To'g'nag'ichlar", "Qaychi", "Ip", "Dazmol"],
        "steps": [
            "Kiyimni kiyib, qo'lni tushirgan holda kerakli uzunlikni belgilang.",
            "Yeng uchida manjet yoki kesik bo'lsa, uni ehtiyotlik bilan so'kib oling.",
            "Belgidan pastga 3 sm zaxira qoldirib kesing.",
            "Chetini yo'rmang, 2–3 sm bukib dazmollang va tiking (manjet bo'lsa, joyiga qaytarib tiking).",
        ],
    },
    {
        "slug": "zamok",
        "title": "Zamok almashtirish",
        "time": "1 soat",
        "tools": ["Yangi zamok (eski bilan bir xil uzunlikda)", "Chok so'kgich", "To'g'nag'ichlar", "Zamok panjasi", "Ip"],
        "steps": [
            "Eski zamokning qanday tikilganini rasmga oling yoki eslab qoling.",
            "Chok so'kgich bilan eski zamokni ehtiyotlik bilan so'kib oling.",
            "Yangi zamokni o'sha joyga qo'yib, to'g'nag'ich bilan qadang. Zamok yopiq bo'lsin.",
            "Avval qo'lda yirik choklar bilan smetka qiling, ochib-yopib ko'ring.",
            "Mashinada zamok panjasi bilan tiking, smetka ipini oling.",
        ],
    },
    {
        "slug": "yamash",
        "title": "Yirtiq joyni yamash",
        "time": "20 daqiqa",
        "tools": ["Yamoq uchun mato yoki dazmol bilan yopishadigan yamoq", "Ip", "Igna yoki mashina", "Dazmol"],
        "steps": [
            "Yirtiq chetidagi chiqib turgan iplarni qirqing.",
            "Ichki tomondan yirtiqdan har tomonga 2 sm katta yamoq qo'ying (dazmol bilan yopishadigan bo'lsa, dazmollang).",
            "Tashqi tomondan yirtiq chetlarini bir-biriga yaqinlashtirib, zig-zag yoki mayda choklar bilan yamoqqa tiking.",
            "Bolalar kiyimida tashqi tomonga chiroyli applikatsiya yamoq qo'yish ham mumkin.",
        ],
    },
    {
        "slug": "chok",
        "title": "So'kilgan chokni tikish",
        "time": "10 daqiqa",
        "tools": ["Ip (kiyim rangida)", "Igna yoki mashina", "To'g'nag'ichlar"],
        "steps": [
            "Kiyimni teskari ag'daring va so'kilgan joyni toping.",
            "Chok chetlarini to'g'nag'ich bilan qadang.",
            "Butun chokdan 1–2 sm oldin boshlab, 1–2 sm keyin tugatib, eski chok ustidan tiking.",
            "Boshida va oxirida 2–3 marta orqaga qaytib mahkamlang.",
        ],
    },
]
