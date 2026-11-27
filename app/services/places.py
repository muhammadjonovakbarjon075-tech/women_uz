"""Built-in list of districts (tuman) and cities (shahar) for each region.

Keys must match REGIONS in services/auth.py exactly. Names are Uzbek Latin with a plain apostrophe (').
Administrative borders change from time to time: if a district is missing or renamed, edit this list
(and add a test if the change is tricky).
"""
from __future__ import annotations

import re


def _t(*names: str) -> tuple[str, ...]:
    return tuple(f"{n} tumani" for n in names)


def _s(*names: str) -> tuple[str, ...]:
    return tuple(f"{n} shahri" for n in names)


DISTRICTS: dict[str, tuple[str, ...]] = {
    "Toshkent shahri": _t(
        "Bektemir", "Chilonzor", "Mirobod", "Mirzo Ulug'bek", "Olmazor", "Sergeli", "Shayxontohur",
        "Uchtepa", "Yakkasaroy", "Yangihayot", "Yashnobod", "Yunusobod",
    ),
    "Toshkent viloyati": _s("Nurafshon", "Olmaliq", "Angren", "Bekobod", "Chirchiq", "Ohangaron", "Yangiyo'l") + _t(
        "Bekobod", "Bo'ka", "Bo'stonliq", "Chinoz", "Ohangaron", "Oqqo'rg'on", "O'rta Chirchiq", "Parkent",
        "Piskent", "Qibray", "Quyi Chirchiq", "Toshkent", "Yangiyo'l", "Yuqori Chirchiq", "Zangiota",
    ),
    "Andijon": _s("Andijon", "Xonobod") + _t(
        "Andijon", "Asaka", "Baliqchi", "Bo'ston", "Buloqboshi", "Izboskan", "Jalaquduq", "Marhamat",
        "Oltinko'l", "Paxtaobod", "Qo'rg'ontepa", "Shahrixon", "Ulug'nor", "Xo'jaobod",
    ),
    "Buxoro": _s("Buxoro", "Kogon") + _t(
        "Buxoro", "G'ijduvon", "Jondor", "Kogon", "Olot", "Peshku", "Qorako'l", "Qorovulbozor", "Romitan",
        "Shofirkon", "Vobkent",
    ),
    "Farg'ona": _s("Farg'ona", "Marg'ilon", "Qo'qon", "Quvasoy") + _t(
        "Beshariq", "Bog'dod", "Buvayda", "Dang'ara", "Farg'ona", "Furqat", "Oltiariq", "O'zbekiston",
        "Qo'shtepa", "Quva", "Rishton", "So'x", "Toshloq", "Uchko'prik", "Yozyovon",
    ),
    "Jizzax": _s("Jizzax") + _t(
        "Arnasoy", "Baxmal", "Do'stlik", "Forish", "G'allaorol", "Mirzacho'l", "Paxtakor", "Sharof Rashidov",
        "Yangiobod", "Zafarobod", "Zarbdor", "Zomin",
    ),
    "Xorazm": _s("Urganch", "Xiva") + _t(
        "Bog'ot", "Gurlan", "Hazorasp", "Qo'shko'pir", "Shovot", "Tuproqqal'a", "Urganch", "Xiva", "Xonqa",
        "Yangiariq", "Yangibozor",
    ),
    "Namangan": _s("Namangan") + _t(
        "Chortoq", "Chust", "Davlatobod", "Kosonsoy", "Mingbuloq", "Namangan", "Norin", "Pop", "To'raqo'rg'on",
        "Uchqo'rg'on", "Uychi", "Yangi Namangan", "Yangiqo'rg'on",
    ),
    "Navoiy": _s("Navoiy", "Zarafshon", "G'ozg'on") + _t(
        "Karmana", "Konimex", "Navbahor", "Nurota", "Qiziltepa", "Tomdi", "Uchquduq", "Xatirchi",
    ),
    "Qashqadaryo": _s("Qarshi", "Shahrisabz") + _t(
        "Chiroqchi", "Dehqonobod", "G'uzor", "Kasbi", "Kitob", "Koson", "Ko'kdala", "Mirishkor", "Muborak",
        "Nishon", "Qamashi", "Qarshi", "Shahrisabz", "Yakkabog'",
    ),
    "Qoraqalpog'iston": _s("Nukus") + _t(
        "Amudaryo", "Beruniy", "Bo'zatov", "Chimboy", "Ellikqal'a", "Kegeyli", "Mo'ynoq", "Nukus", "Qanliko'l",
        "Qo'ng'irot", "Qorao'zak", "Shumanay", "Taxiatosh", "Taxtako'pir", "To'rtko'l", "Xo'jayli",
    ),
    "Samarqand": _s("Samarqand", "Kattaqo'rg'on") + _t(
        "Bulung'ur", "Ishtixon", "Jomboy", "Kattaqo'rg'on", "Narpay", "Nurobod", "Oqdaryo", "Pastdarg'om",
        "Paxtachi", "Payariq", "Qo'shrabot", "Samarqand", "Toyloq", "Urgut",
    ),
    "Sirdaryo": _s("Guliston", "Shirin", "Yangiyer") + _t(
        "Boyovut", "Guliston", "Mirzaobod", "Oqoltin", "Sardoba", "Sayxunobod", "Sirdaryo", "Xovos",
    ),
    "Surxondaryo": _s("Termiz") + _t(
        "Angor", "Bandixon", "Boysun", "Denov", "Jarqo'rg'on", "Muzrabot", "Oltinsoy", "Qiziriq", "Qumqo'rg'on",
        "Sariosiyo", "Sherobod", "Sho'rchi", "Termiz", "Uzun",
    ),
}

_APOSTROPHES = re.compile(r"[‘’ʻʼ`´]")
_SUFFIX = re.compile(r"\s+(tumani|tuman|t\.|shahri|shahar|sh\.)$")


def _key(text: str) -> str:
    text = _APOSTROPHES.sub("'", text or "")
    return " ".join(text.lower().split())


def districts_of(region: str | None) -> tuple[str, ...]:
    return DISTRICTS.get(region or "", ())


def canonical_district(region: str | None, raw: str | None) -> str | None:
    """Map what a person typed ("Urgut", "urgut t.", "Samarqand shahri") to the list entry, or None.

    A bare name that is both a city and a district ("Samarqand") is ambiguous and returns None.
    """
    options = districts_of(region)
    key = _key(raw or "")
    if not options or not key:
        return None
    for name in options:
        if _key(name) == key:
            return name
    m = _SUFFIX.search(key)
    kind = None if not m else ("shahri" if m.group(1).startswith("sh") else "tumani")
    base = _SUFFIX.sub("", key)
    matches = [name for name in options if _SUFFIX.sub("", _key(name)) == base
               and (kind is None or name.endswith(kind))]
    return matches[0] if len(matches) == 1 else None
