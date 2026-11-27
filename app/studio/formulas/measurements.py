"""O'lchamlar: nomi, qayerdan o'lchanadi, ruxsat etilgan oraliq va namunaviy qiymat (sm).

Namunaviy qiymatlar taxminan 44–46 o'lchamga to'g'ri keladi va faqat forma bo'sh qolmasligi uchun.
"""
from __future__ import annotations

from dataclasses import dataclass

# key: (o'zbekcha nomi, qanday o'lchanadi, min, max, namuna)
FIELDS = {
    "bust": ("Ko'krak aylanasi", "Ko'krakning eng bo'rtiq joyidan, lentani tortmasdan", 60, 160, 92),
    "waist": ("Bel aylanasi", "Belning eng ingichka joyidan", 45, 150, 74),
    "hip": ("Son (bo'ksa) aylanasi", "Sonning eng keng joyidan", 65, 170, 100),
    "back_length": ("Orqa uzunligi belgacha", "Bo'yin ortidagi bo'rtiq suyakdan belgacha", 30, 55, 39),
    "shoulder": ("Yelka kengligi", "Bir yelka uchidan ikkinchisigacha, orqa tomondan", 30, 55, 38),
    "neck": ("Bo'yin aylanasi", "Bo'yin asosidan", 28, 50, 36),
    "bicep": ("Bilak (yelka) aylanasi", "Qo'lning yuqori, eng keng qismidan", 18, 50, 28),
    "dress_length": ("Ko'ylak uzunligi", "Bo'yin ortidagi suyakdan istalgan etakkacha", 70, 150, 100),
    "sleeve_length": ("Yeng uzunligi", "Yelka uchidan istalgan yeng uchigacha", 10, 70, 58),
    "skirt_length": ("Yubka uzunligi", "Beldan istalgan etakkacha", 30, 120, 60),
    "hip_depth": ("Son chizig'i chuqurligi", "Beldan sonning eng keng joyigacha (odatda 18–22)", 15, 25, 20),
    "rise": ("O'tirish balandligi", "Stulda tik o'tirib, beldan o'rindiqqacha yon tomondan", 20, 40, 26),
    "pants_length": ("Shim uzunligi", "Beldan to'piqqacha yon tomondan", 60, 125, 100),
    "bottom": ("Shim pochasi kengligi", "Pochaning to'liq aylanasi", 30, 70, 40),
    "height": ("Bo'y", "Faqat 3D maneken uchun", 130, 200, 164),
}

GARMENT_FIELDS = {
    "dress": ["bust", "waist", "hip", "back_length", "shoulder", "neck", "bicep", "dress_length", "sleeve_length", "height"],
    "skirt": ["waist", "hip", "hip_depth", "skirt_length", "height"],
    "pants": ["waist", "hip", "rise", "pants_length", "bottom", "height"],
}

FABRIC_WIDTHS = (90, 110, 140, 150, 160)


class MeasurementError(ValueError):
    def __init__(self, errors: dict[str, str]):
        super().__init__("invalid measurements")
        self.errors = errors


@dataclass(frozen=True)
class Measurements:
    values: dict[str, float]

    def __getattr__(self, item):
        try:
            return self.values[item]
        except KeyError:
            raise AttributeError(item) from None


def parse(garment: str, form) -> Measurements:
    """Formadagi qiymatlarni tekshiradi. Vergul ham nuqta ham qabul qilinadi."""
    errors: dict[str, str] = {}
    values: dict[str, float] = {}
    for key in GARMENT_FIELDS[garment]:
        _, _, lo, hi, _ = FIELDS[key]
        raw = str(form.get(key, "")).strip().replace(",", ".")
        try:
            v = float(raw)
            if not (lo <= v <= hi) or v != v:
                raise ValueError
            values[key] = round(v, 1)
        except ValueError:
            errors[key] = f"{lo}–{hi}"
    # Mantiqiy tekshiruvlar (aniq xato bo'lganda)
    if not errors:
        if "hip" in values and "waist" in values and values["hip"] < values["waist"] - 10:
            errors["hip"] = "hip_lt_waist"
        if garment == "pants" and values["pants_length"] <= values["rise"] + 20:
            errors["pants_length"] = "too_short"
        if garment == "dress" and values["dress_length"] <= values["back_length"] + 10:
            errors["dress_length"] = "too_short"
    if errors:
        raise MeasurementError(errors)
    return Measurements(values)


def example(garment: str) -> dict[str, float]:
    return {k: FIELDS[k][4] for k in GARMENT_FIELDS[garment]}
