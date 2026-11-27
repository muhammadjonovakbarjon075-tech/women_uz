"""Real photos for each craft card.

Every photo is free-licensed (Wikimedia Commons), stored on our own server (fast on slow internet,
nothing loads from third parties) and credited on /rasmlar as its licence requires.
Records with "owner_supplied": True are photos the site owner provided; the owner is responsible
for having the right to use them, and the credits page says so instead of naming a licence.
A craft without an entry here (for example one a master adds later) gets a drawn illustration instead.
"""
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"

# slug -> photo record. Filled by the photo selection; keep author/licence exactly as on the source page.
PHOTOS: dict[str, dict] = {
    "tikuvchilik": {
        "file": "img/crafts/tikuvchilik.webp",
        "w": 720,
        "h": 480,
        "title": "Woman sewing a face mask with a Singer machine 05",
        "author": "Tadeáš Bednarz",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
        "source": "https://commons.wikimedia.org/wiki/File:Woman_sewing_a_face_mask_with_a_Singer_machine_05.jpg",
        "changes": True
    },
    "handmade": {
        "file": "img/crafts/handmade.webp",
        "w": 720,
        "h": 480,
        "title": "Bracelet in progress on a bead weaving loom 25Jan2011 arp",
        "author": "Adrian Pingstone",
        "license": "Public domain",
        "license_url": "",
        "source": "https://commons.wikimedia.org/wiki/File:Bracelet_in_progress_on_a_bead_weaving_loom_25Jan2011_arp.jpg",
        "changes": True
    },
    "pazandalik": {
        "file": "img/crafts/pazandalik.webp",
        "w": 720,
        "h": 480,
        "title": "Torta fatta in casa - Pan di Spagna ripieno di panna e decorato",
        "author": "Anna.Massini",
        "license": "CC BY 4.0",
        "license_url": "https://creativecommons.org/licenses/by/4.0",
        "source": "https://commons.wikimedia.org/wiki/File:Torta_fatta_in_casa_-_Pan_di_Spagna_ripieno_di_panna_e_decorato.jpg",
        "changes": True
    },
    "chocoberry": {
        "file": "img/crafts/chocoberry.webp",
        "w": 720,
        "h": 480,
        "title": "Chocolate covered strawberries (13498474903)",
        "author": "James Petts from London, England",
        "license": "CC BY-SA 2.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/2.0",
        "source": "https://commons.wikimedia.org/wiki/File:Chocolate_covered_strawberries_(13498474903).jpg",
        "changes": True
    },
    "epoksid-smola": {
        "file": "img/crafts/epoksid-smola.webp",
        "w": 720,
        "h": 480,
        "title": "Intricate Wooden Table with Epoxy",
        "author": "masiberd",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
        "source": "https://commons.wikimedia.org/wiki/File:Intricate_Wooden_Table_with_Epoxy.jpg",
        "changes": True
    },
    "gips": {
        "file": "img/crafts/gips.webp",
        "w": 720,
        "h": 480,
        "title": "DSCF1143 A child paints a row of plaster figurines at a seaside craft stall as vendors watch from the railing at dusk",
        "author": "PattayaPatrol",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
        "source": "https://commons.wikimedia.org/wiki/File:DSCF1143_A_child_paints_a_row_of_plaster_figurines_at_a_seaside_craft_stall_as_vendors_watch_from_the_railing_at_dusk.jpg",
        "changes": True
    },
    "toquvchilik": {
        "file": "img/crafts/toquvchilik.webp",
        "w": 720,
        "h": 480,
        "title": "Knitting needles and yarn (Unsplash)",
        "author": "Olliss fomaolea",
        "license": "CC0",
        "license_url": "http://creativecommons.org/publicdomain/zero/1.0/deed.en",
        "source": "https://commons.wikimedia.org/wiki/File:Knitting_needles_and_yarn_(Unsplash).jpg",
        "changes": True
    },
    "gozallik-saloni": {
        "file": "img/crafts/gozallik-saloni.webp",
        "w": 720,
        "h": 480,
        "title": "French Manicure with Glitter nail art on ring finger",
        "author": "Theknowhau",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0",
        "source": "https://commons.wikimedia.org/wiki/File:French_Manicure_with_Glitter_nail_art_on_ring_finger.jpg",
        "changes": True
    },
    "stilist": {
        "file": "img/crafts/stilist.webp",
        "w": 720,
        "h": 480,
        "title": "National satin dress",
        "author": "Bunyod Rustamov",
        "license": "CC0",
        "license_url": "http://creativecommons.org/publicdomain/zero/1.0/deed.en",
        "source": "https://commons.wikimedia.org/wiki/File:National_satin_dress.jpg",
        "changes": True
    }
}


def _uploaded() -> dict:
    """slug -> (version, credit) for crafts with an admin-uploaded photo; cached per request."""
    from flask import g, has_app_context
    from sqlalchemy import select

    if not has_app_context():
        return {}
    if "_craft_uploads" not in g:
        from ..extensions import db
        from ..models import Craft

        rows = db.session.execute(
            select(Craft.slug, Craft.photo_version, Craft.photo_credit).where(Craft.photo_version > 0)).all()
        g._craft_uploads = {slug: (ver, credit) for slug, ver, credit in rows}
    return g._craft_uploads


def craft_photo(slug: str) -> dict | None:
    """Photo record for a craft with a ready-to-use "url": admin upload first, then the built-in photo."""
    from flask import url_for

    up = _uploaded().get(slug)
    if up:
        ver, credit = up
        return {"url": url_for("academy.craft_photo", slug=slug, v=ver), "w": 720, "h": 480,
                "owner_supplied": True, "uploaded": True, "credit": credit, "author": credit or "",
                "license": "", "source": "", "title": slug}
    rec = PHOTOS.get(slug)
    if not rec or not (STATIC / rec["file"]).is_file():
        return None
    return {**rec, "url": url_for("static", filename=rec["file"])}
