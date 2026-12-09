"""Garment registry: formulas, fabric advice and step-by-step sewing guide for each garment."""
from __future__ import annotations

from .formulas import dress, pants, skirt

GARMENTS = {
    "kuylak": {
        "key": "dress", "module": dress, "name": "Oddiy ko'ylak",
        "desc": "Keng, A-siluetli, uzun yoki kalta yengli uy va kundalik ko'ylagi. Boshlovchilar uchun.",
        "fabrics": ["Paxta (chit, poplin, batist)", "Shtapel", "Yengil zig'ir"],
        "avoid": "Trikotaj va juda sirpanchiq matolar (ipak, shifon) boshlovchiga qiyin.",
        "tools": ["Bichish qaychisi", "Santimetr lenta", "Bo'r yoki sovun", "To'g'nag'ichlar", "Ip va mashina ignasi",
                  "Dazmol", "Bo'yin uchun yupqa dublerin (ixtiyoriy)"],
        "steps": [
            ("Matoni tayyorlash", "Matoni yuving, quriting va dazmollang — keyin kirishib qolmaydi."),
            ("Andozani chiqarish", "Andozani A4 varaqlarda chop eting (PDF), 10 sm sinov kvadratini o'lchang, varaqlarni yopishtiring va kesing."),
            ("Bichish", "Matoni joylashtirish rasmidagidek buklang. Buklamali bo'laklarni buklamaga, qolganlarini ip yo'nalishi bo'yicha qo'ying, to'g'nag'ich bilan mahkamlab kesing."),
            ("Belgilar", "Yeng boshi o'rtasi, yon chok va bel chizig'i belgilarini bo'r bilan o'tkazing."),
            ("Yelka choklari", "Old va orqani yuzma-yuz qo'yib yelka choklarini tiking, chetlarini yo'rmang, dazmollang."),
            ("Bo'yin o'mizi", "Bo'yinni ichki tomonga 2 marta bukib (yoki obtachka bilan) tiking."),
            ("Yenglar", "Yeng boshini o'mizga belgilar bo'yicha to'g'nag'ich bilan qadab, avval smetka qiling, kiyib ko'ring, keyin tiking."),
            ("Yon choklar", "Yeng choki va yon chokni bir yo'la, yeng uchidan etakkacha tiking."),
            ("Etak va yeng uchi", "Etakni 1 sm + 2 sm bukib tiking, yeng uchlarini ham shunday qiling."),
            ("Yakuniy dazmol", "Barcha choklarni dazmollang. Tayyor!"),
        ],
        "tools_sleeveless": ["Qo'ltiq o'mizlari uchun qiyiq tasma (beyka) yoki 0,5 m qo'shimcha mato"],
        "steps_sleeveless": [
            ("Matoni tayyorlash", "Matoni yuving, quriting va dazmollang — keyin kirishib qolmaydi."),
            ("Andozani chiqarish", "Andozani A4 varaqlarda chop eting (PDF), 10 sm sinov kvadratini o'lchang, varaqlarni yopishtiring va kesing."),
            ("Bichish", "Matoni joylashtirish rasmidagidek buklang. Buklamali bo'laklarni buklamaga, qolganlarini ip yo'nalishi bo'yicha qo'ying, to'g'nag'ich bilan mahkamlab kesing."),
            ("Belgilar", "Yon chok va bel chizig'i belgilarini bo'r bilan o'tkazing."),
            ("Yelka choklari", "Old va orqani yuzma-yuz qo'yib yelka choklarini tiking, chetlarini yo'rmang, dazmollang."),
            ("Bo'yin o'mizi", "Bo'yinni ichki tomonga 2 marta bukib (yoki obtachka bilan) tiking."),
            ("Qo'ltiq o'mizlari", "Qiyiq kesilgan 3 sm li tasma (beyka) tayyorlang. Tasmani o'mizga yuzma-yuz qo'yib tiking, ichkariga bukib, ustidan bostirib tiking."),
            ("Yon choklar", "Old va orqani yon choklardan qo'ltiqdan etakkacha tiking, yo'rmang va dazmollang."),
            ("Etak", "Etakni 1 sm + 2 sm bukib tiking."),
            ("Yakuniy dazmol", "Barcha choklarni dazmollang. Tayyor!"),
        ],
        "tools_fitted": ["Yashirin zamok (35–40 sm) va yashirin zamok panjasi"],
        "warnings": {
            "neck_small": "Bo'yin o'mizi boshdan o'tish uchun tor bo'lishi mumkin. Orqa o'rtada 10–12 sm kesik ochib, tugma va halqa (petlya) bilan yoping yoki bo'yin o'mizini kengaytiring.",
            "fit_limited": "Ko'krak va bel farqi katta: bu oddiy andozada bel to'liq moslashmaydi. Primerkada yon choklardan qo'shimcha oling yoki relyefli (printsessa) choklari bor andozani usta bilan tayyorlang.",
            "side_zip": "Belga moslangan ko'ylak boshdan o'tishi uchun chap yon chokka 35–40 sm yashirin zamok qo'yiladi. Bel vitochkalari andozada rombsimon chiziq bilan ko'rsatilgan.",
        },
        "academy": "tikuvchilik",
    },
    "yubka": {
        "key": "skirt", "module": skirt, "name": "To'g'ri yubka",
        "desc": "Vitochkali, orqada zamokli, belbog'li klassik yubka.",
        "fabrics": ["Kostyumbop mato", "Qalinroq paxta (gabardin, denim)", "Zig'ir aralash mato"],
        "avoid": "Juda yupqa va cho'ziluvchan matolar: shakl saqlanmaydi.",
        "tools": ["Yashirin yoki oddiy zamok (18–20 sm)", "Belbog' uchun dublerin", "Tugma yoki ilgak", "Zamok panjasi"],
        "steps": [
            ("Matoni tayyorlash", "Matoni yuving yoki bug' bilan dazmollang."),
            ("Andoza va bichish", "Andozani chop eting, old bo'lakni buklamaga, orqa bo'laklarni juft qilib kesing."),
            ("Vitochkalar", "Vitochkalarni belgilang, tiking va o'rtaga qaratib dazmollang."),
            ("Orqa chok va zamok", "Orqa o'rta chokni zamok tugaydigan joydan pastga tiking, zamokni o'rnating."),
            ("Yon choklar", "Old va orqani yon choklardan tiking, yo'rmang, dazmollang. Kiyib ko'ring."),
            ("Belbog'", "Belbog'ga dublerin yopishtiring, yubka beliga tiking, ichkariga buklab bekiting."),
            ("Etak", "Etakni bukib yashirin chok bilan tiking. Uzun yubkada orqada shlitsa (kesik) qoldiring."),
            ("Tugma", "Belbog' uchiga tugma va halqa yoki ilgak qadang."),
        ],
        "warnings": {
            "slit_needed": "Yubka tizzadan uzun: yurish qulay bo'lishi uchun orqa o'rta chokda 15–20 sm shlitsa qoldiring.",
        },
        "academy": "tikuvchilik",
    },
    "shim": {
        "key": "pants", "module": pants, "name": "Klassik shim",
        "desc": "To'g'ri, belbog'li ayollar shimi. Avval sinov nusxa tikish tavsiya etiladi.",
        "fabrics": ["Kostyumbop mato", "Gabardin", "Zig'ir aralash mato"],
        "avoid": "Birinchi shim uchun qimmat mato olmang — avval arzon matodan sinov nusxa tiking.",
        "tools": ["Zamok (18 sm)", "Belbog' uchun dublerin", "Tugma", "Zamok panjasi"],
        "steps": [
            ("Sinov nusxa", "Avval arzon matodan tikib, o'tirish va son qismini tekshiring."),
            ("Bichish", "Old va orqa bo'laklarni juft qilib, dazmol chizig'ini ip yo'nalishiga qo'yib kesing."),
            ("Yon va qadam choklari", "Har bir pochani alohida: yon chok va qadam chokini tiking, yo'rmang."),
            ("O'rta chok", "Bir pochani ikkinchisining ichiga solib, o'rta chokni oldingi zamok joyidan orqa belgacha tiking."),
            ("Zamok", "Oldingi o'rtaga zamokni o'rnating."),
            ("Belbog'", "Belbog'ga dublerin yopishtirib, beliga tiking."),
            ("Pocha", "Kiyib uzunligini aniqlang, pochani bukib tiking."),
            ("Dazmol", "Dazmol chizig'ini nam mato orqali dazmollang."),
        ],
        "warnings": {
            "test_garment": "Shim andozasi juda soddalashtirilgan. Albatta avval arzon matodan sinov nusxa tiking va usta bilan tekshiring.",
        },
        "academy": "tikuvchilik",
    },
}

FITTED_STEPS = {
    "dart": ("Bel vitochkalari", "Andozadagi rombsimon vitochkalarni bo'r bilan matoga o'tkazing. Vitochkani o'rtasidan buklab, uchidan belgacha va beldan pastki uchigacha tiking; uchlarida ipni tugun qiling. O'rtaga qaratib dazmollang."),
    "fitting": ("Kiyib ko'rish (primerka)", "Yon choklarni yirik chok bilan smetka qiling va kiyib ko'ring. Bel va ko'krak tanaga yopishib qolmasin, lekin bo'sh ham turmasin; kerak bo'lsa yon chokdan 0,5–1 sm toraytiring yoki bo'shating. Belgilarni bo'r bilan tuzating."),
    "side": ("Yon choklar va zamok", "O'ng yon chokni to'liq tiking. Chap yon chokda qo'ltiqdan 4 sm pastdan boshlab 35–40 sm joy qoldiring va unga yashirin zamok o'rnating, qolganini tiking. Choklarni yo'rmang va dazmollang."),
    "side_sleeve": ("Yon choklar va zamok", "O'ng tomonda yeng chokini va yon chokni bir yo'la tiking. Chap tomonda yeng choki va yon chokni qo'ltiqdan 4 sm pastgacha tiking, so'ng 35–40 sm zamok joyini qoldirib etakkacha davom eting. Yashirin zamokni o'rnating, choklarni yo'rmang va dazmollang."),
}


def dress_steps(g: dict, *, sleeveless: bool, fitted: bool) -> list[tuple[str, str]]:
    """Ko'ylakning tikish tartibi: yengli/yengsiz va erkin/belga moslangan variantlar uchun."""
    steps = list(g["steps_sleeveless"] if sleeveless else g["steps"])
    if not fitted:
        return steps
    out = []
    for title, text in steps:
        if title == "Yon choklar":
            out.append(FITTED_STEPS["fitting"])
            out.append(FITTED_STEPS["side" if sleeveless else "side_sleeve"])
            continue
        out.append((title, text))
        if title == "Belgilar":
            out.append(FITTED_STEPS["dart"])
    return out


CHECK_LABELS = {
    "waist_side": "Beldan yon chokda olinadi (har chorakda)",
    "waist_dart": "Bel vitochkasi kengligi (old va orqa)",
    "armhole_len": "Yeng o'mizi uzunligi (old + orqa)",
    "sleeve_cap_len": "Yeng boshi uzunligi",
    "sleeve_cap_height": "Yeng boshi balandligi",
    "neck_opening": "Bo'yin o'mizi aylanasi",
    "dart_front": "Old vitochka kengligi",
    "dart_back": "Orqa vitochka kengligi",
    "waistband_len": "Belbog' uzunligi",
    "hem_circ": "Etak aylanasi",
    "crotch_ext_front": "Old qadam choki chiqishi",
    "crotch_ext_back": "Orqa qadam choki chiqishi",
}
