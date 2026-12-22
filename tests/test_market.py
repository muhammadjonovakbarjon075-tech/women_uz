import html
import io

from PIL import Image
from sqlalchemy import select

from app.extensions import db
from app.models import Product, ProductPhoto, ProductReport

from .conftest import login, make_user


def png(size=(640, 480), color=(200, 120, 220), exif=False):
    img = Image.new("RGB", size, color)
    buf = io.BytesIO()
    if exif:
        ex = Image.Exif()
        ex[0x010F] = "SecretCamera"  # Make
        img.save(buf, "JPEG", exif=ex.tobytes())
    else:
        img.save(buf, "PNG")
    buf.seek(0)
    return buf


def form(**over):
    data = {
        "title": "Sovun lolalardan savat",
        "description": "30 ta sovun lola, lavanda va lenta bilan bezatilgan savat.",
        "category": "sovun_gul",
        "price": "254 000",
        "region": "Farg'ona",
        "district": "",
        "delivery": "kelishiladi",
        "telegram": "@nilufar_gullar",
    }
    data.update(over)
    return data


def post_product(client, photos=1, **over):
    data = form(**over)
    data["photos"] = [(png(), f"p{i}.png") for i in range(photos)]
    return client.post("/bozor/yangi", data=data, content_type="multipart/form-data")


def text(resp):
    return html.unescape(resp.get_data(as_text=True))


def test_new_requires_login(client):
    resp = client.get("/bozor/yangi")
    assert resp.status_code == 302 and "/kirish/" in resp.headers["Location"]


def test_create_product_with_photo_and_telegram(client, user):
    login(client)
    resp = post_product(client)
    assert resp.status_code == 302
    p = db.session.scalars(select(Product)).one()
    assert p.price == 254_000 and p.telegram == "nilufar_gullar" and p.status == "active"
    assert len(p.photos) == 1
    page = text(client.get(f"/bozor/{p.id}"))
    assert "254 000 so'm" in page and "Sovun lolalardan savat" in page
    # own listing: manage buttons, no "write to seller"
    assert "Mahsulotni boshqarish" in page and "Telegram'da yozish" not in page
    client.post("/kirish/chiqish")
    page = text(client.get(f"/bozor/{p.id}"))
    assert "https://t.me/nilufar_gullar" in page
    assert user.phone not in page  # phone hidden without consent


def test_photo_is_reencoded_without_exif(client, user):
    login(client)
    data = form()
    data["photos"] = [(png(size=(2400, 1600), exif=True), "camera.jpg")]
    assert client.post("/bozor/yangi", data=data, content_type="multipart/form-data").status_code == 302
    ph = db.session.scalars(select(ProductPhoto)).one()
    img = Image.open(io.BytesIO(ph.webp))
    assert img.format == "WEBP" and max(img.size) == 1000
    assert b"SecretCamera" not in ph.webp
    resp = client.get(f"/bozor/rasm/{ph.id}.webp")
    assert resp.status_code == 200 and resp.mimetype == "image/webp"


def test_validation_messages(client, user):
    login(client)
    resp = post_product(client, photos=0)
    assert resp.status_code == 400 and "Kamida bitta rasm yuklang" in text(resp)
    resp = post_product(client, telegram="", show_phone="")
    assert "Telegram username yozing yoki telefon" in text(resp)
    resp = post_product(client, telegram="@a b")
    assert "Telegram username 5–32" in text(resp)
    resp = post_product(client, price="500")
    assert "1 000 so'mdan" in text(resp)
    resp = post_product(client, district="Chilonzor tumani")  # not a district of Fergana region
    assert "Tumanni ro'yxatdan tanlang" in text(resp)
    resp = post_product(client, photos=4)
    assert "Ko'pi bilan 3 ta rasm" in text(resp)
    bad = form()
    bad["photos"] = [(io.BytesIO(b"not an image"), "x.png")]
    resp = client.post("/bozor/yangi", data=bad, content_type="multipart/form-data")
    assert "Faqat JPG, PNG yoki WEBP" in text(resp)
    assert db.session.scalar(select(db.func.count(Product.id))) == 0


def test_telegram_link_forms_and_phone_consent(client, user):
    login(client)
    post_product(client, telegram="https://t.me/Nilufar_Gullar", show_phone="1")
    p = db.session.scalars(select(Product)).one()
    assert p.telegram == "Nilufar_Gullar" and p.show_phone
    client.post("/kirish/chiqish")
    assert user.phone in text(client.get(f"/bozor/{p.id}"))


def test_list_filters_sort_and_search(client, user):
    login(client)
    post_product(client, title="Atlas ko'ylak", category="kiyim", price="400000", region="Toshkent shahri")
    post_product(client, title="Bisser bilakuzuk", category="taqinchoq", price="60000")
    post_product(client, title="Sovun gullar", price="150000")
    page = text(client.get("/bozor/?turi=kiyim"))
    assert "Atlas ko'ylak" in page and "Bisser bilakuzuk" not in page
    page = text(client.get("/bozor/?hudud=Toshkent+shahri"))
    assert "Atlas ko'ylak" in page and "Sovun gullar" not in page
    page = text(client.get("/bozor/?q=bisser"))
    assert "Bisser bilakuzuk" in page and "Atlas" not in page
    page = text(client.get("/bozor/?narx_dan=100000&narx_gacha=200000"))
    assert "Sovun gullar" in page and "Atlas" not in page and "Bisser" not in page
    page = text(client.get("/bozor/?tartib=arzon"))
    assert page.index("Bisser bilakuzuk") < page.index("Sovun gullar") < page.index("Atlas ko'ylak")
    assert "Topildi: 3 ta mahsulot" in page


def test_owner_edits_marks_sold_and_deletes(client, user):
    login(client)
    post_product(client)
    p = db.session.scalars(select(Product)).one()
    old_photo = p.photos[0].id
    data = form(title="Sovun lolalar savati (katta)", price="300000")
    data["photos"] = [(png(), "a.png"), (png(), "b.png")]
    assert client.post(f"/bozor/{p.id}/tahrir", data=data, content_type="multipart/form-data").status_code == 302
    db.session.refresh(p)
    assert p.title.endswith("(katta)") and p.price == 300_000 and len(p.photos) == 2
    assert db.session.get(ProductPhoto, old_photo) is None
    # editing without new photos keeps the current ones
    client.post(f"/bozor/{p.id}/tahrir", data=form(price="310000"), content_type="multipart/form-data")
    db.session.refresh(p)
    assert p.price == 310_000 and len(p.photos) == 2
    client.post(f"/bozor/{p.id}/sotildi", data={"sold": "1"})
    db.session.refresh(p)
    assert p.status == "sold" and "Sovun lolalar" not in text(client.get("/bozor/"))
    assert "Sotilgan" in text(client.get("/bozor/mening"))
    client.post(f"/bozor/{p.id}/ochirish")
    assert db.session.scalar(select(db.func.count(Product.id))) == 0


def test_strangers_cannot_manage(client, user):
    login(client)
    post_product(client)
    p = db.session.scalars(select(Product)).one()
    client.post("/kirish/chiqish")
    make_user(phone="+998935550000", name="Boshqa")
    login(client, phone="935550000")
    assert client.get(f"/bozor/{p.id}/tahrir").status_code == 403
    assert client.post(f"/bozor/{p.id}/sotildi", data={"sold": "1"}).status_code == 403
    assert client.post(f"/bozor/{p.id}/ochirish").status_code == 403
    assert client.post(f"/bozor/{p.id}/yashirish", data={"hidden": "1"}).status_code == 403


def test_reports_hide_after_three_and_admin_review(client, user, admin):
    login(client)
    post_product(client)
    p = db.session.scalars(select(Product)).one()
    photo_id = p.photos[0].id
    assert "O'z e'loningizga" in text(client.post(f"/bozor/{p.id}/shikoyat", data={"reason": "boshqa"}))
    client.post("/kirish/chiqish")
    for i in range(3):
        make_user(phone=f"+99893555000{i}", name=f"Xaridor {i}")
        login(client, phone=f"93555000{i}")
        assert client.post(f"/bozor/{p.id}/shikoyat", data={"reason": "firibgarlik", "note": "pul so'radi"}).status_code == 302
        if i == 0:
            resp = client.post(f"/bozor/{p.id}/shikoyat", data={"reason": "boshqa"})
            assert "allaqachon shikoyat" in text(resp)
        client.post("/kirish/chiqish")
    db.session.refresh(p)
    assert p.status == "hidden"
    assert client.get(f"/bozor/{p.id}").status_code == 404
    assert client.get(f"/bozor/rasm/{photo_id}.webp").status_code == 404
    login(client)  # the seller still sees it, with an explanation
    assert "vaqtincha yashirilgan" in text(client.get(f"/bozor/{p.id}"))
    client.post("/kirish/chiqish")
    login(client, phone="909998877")
    assert "pul so'radi" in text(client.get("/bozor/shikoyatlar"))
    client.post(f"/bozor/{p.id}/yashirish", data={"hidden": "0"})
    db.session.refresh(p)
    assert p.status == "active"
    assert db.session.scalar(select(db.func.count(ProductReport.id))) == 0


def test_reports_page_is_admin_only(client, user):
    login(client)
    assert client.get("/bozor/shikoyatlar").status_code == 403


def test_home_order_and_merged_help_section(client, user):
    page = text(client.get("/"))
    nav = page[page.index('id="site-nav"'):page.index('class="nav-tools"')]
    order = [nav.index(f'href="/{p}') for p in ("akademiya/", "studiya/", "kalkulyator/", "bozor/", "buyurtmalar/", "ai/", "imkoniyatlar/")]
    assert order == sorted(order)
    assert "Kabinetim" not in nav and "/mahalla/" not in nav  # guests: no personal menu, one help entry
    tape = page[page.index('class="tape-track"'):]
    positions = [tape.index(f'href="/{p}') for p in ("akademiya/", "studiya/", "kalkulyator/", "bozor/", "buyurtmalar/", "ai/", "imkoniyatlar/")]
    assert positions == sorted(positions) and 'href="/mahalla/"' not in tape
    assert "Mahalla va imkoniyatlar" in page
    for url in ("/imkoniyatlar/", "/mahalla/", "/mahalla/huquq"):
        p = text(client.get(url))
        assert "Imkoniyatlar" in p and "Yo'riqnomalar" in p and "Mahallam" in p and 'class="chip-row section-tabs"' in p
        assert p.count('aria-current="page"') >= 2  # the menu entry and the active tab
    # signed-in users get a personal menu with settings only
    login(client)
    nav = text(client.get("/"))
    nav = nav[nav.index('id="site-nav"'):nav.index('class="nav-tools"')]
    more = nav[nav.index("Kabinetim"):]
    assert "/bozor/mening" in more and "/kirish/parol" in more and "Chiqish" in more
    assert "/ai/" not in more and "/imkoniyatlar/" not in more


def test_market_in_russian(client, user):
    client.post("/til/ru")
    page = text(client.get("/bozor/"))
    assert "Ярмарка мастериц" in page and "Мыло и цветы" in page


def test_blocked_seller_listings_disappear(client, user, admin):
    login(client)
    post_product(client)
    p = db.session.scalars(select(Product)).one()
    user.is_active_flag = False
    db.session.commit()
    client.post("/kirish/chiqish")
    assert "Sovun lolalardan savat" not in text(client.get("/bozor/"))
    assert client.get(f"/bozor/{p.id}").status_code == 404
    assert "Birinchi bo'lib soting" in text(client.get("/"))


def test_calculator_and_craft_lead_to_market(client, user):
    from app.models import Craft
    page = text(client.post("/kalkulyator/", data={
        "material_cost": "120000", "hours_per_item": "3", "hourly_rate": "20000",
        "monthly_overhead": "200000", "items_per_month": "25", "margin_percent": "35"}))
    assert "/bozor/yangi?narx=254000" in page and "Shu narxda Hunarmand bozoriga qo'yish" in page
    login(client)
    form_page = text(client.get("/bozor/yangi?narx=254000&turi=sovun_gul"))
    assert 'value="254000"' in form_page and '<option value="sovun_gul" selected' in form_page
    assert 'value="5"' not in text(client.get("/bozor/yangi?narx=5"))
    db.session.add(Craft(slug="tikuvchilik", name="Tikuvchilik", description="Kurs", position=1))
    db.session.commit()
    craft = text(client.get("/akademiya/tikuvchilik"))
    assert "/bozor/yangi?turi=kiyim" in craft and "Tayyorlaganingizni soting" in craft


def test_upload_limit_allows_three_phone_photos(app):
    assert app.config["MAX_CONTENT_LENGTH"] >= 3 * 8 * 1024 * 1024


def test_detail_has_share_preview_and_related(client, user):
    login(client)
    post_product(client, title="Sovun lolalar savati")
    post_product(client, title="Sovun atirgullar", price="120000")
    post_product(client, title="Atlas ko'ylak", category="kiyim", price="400000")
    client.post("/kirish/chiqish")
    make_user(phone="+998935550009", name="Boshqa usta")
    login(client, phone="935550009")
    post_product(client, title="Sovun pionlar", price="90000", telegram="@boshqa_usta")
    client.post("/kirish/chiqish")
    first = db.session.scalars(select(Product).where(Product.title == "Sovun lolalar savati")).one()
    page = text(client.get(f"/bozor/{first.id}"))
    assert 'property="og:image"' in page and "Sovun lolalar savati — 254 000 so'm" in page
    assert "https://t.me/share/url?url=" in page
    seller_part = page[page.index("Sotuvchining boshqa mahsulotlari"):]
    assert "Sovun atirgullar" in seller_part and "Atlas ko'ylak" in seller_part
    similar_part = page[page.index("O'xshash mahsulotlar"):]
    assert "Sovun pionlar" in similar_part and "Atlas ko'ylak" not in similar_part


def test_empty_filter_offers_reset(client):
    page = text(client.get("/bozor/?q=yoq-narsa"))
    assert "Bu filtr bo'yicha mahsulot topilmadi" in page and "Filtrlarni tozalash" in page


def test_personal_market_pages_are_not_cached(client, user):
    login(client)
    for url in ("/bozor/yangi", "/bozor/mening"):
        assert client.get(url).headers.get("Cache-Control") == "no-store", url
    post_product(client)
    p = db.session.scalars(select(Product)).one()
    assert client.get(f"/bozor/{p.id}/tahrir").headers.get("Cache-Control") == "no-store"
    assert client.get("/bozor/").headers.get("Cache-Control") != "no-store"


def test_robots_sitemap_and_versioned_static(client):
    robots = client.get("/robots.txt")
    assert robots.status_code == 200 and "Disallow: /admin" in robots.get_data(as_text=True)
    assert "Sitemap: " in robots.get_data(as_text=True)
    sm = client.get("/sitemap.xml").get_data(as_text=True)
    assert sm.startswith("<?xml") and "/mahalla/huquq" in sm and "/bozor/" in sm and "/admin" not in sm
    page = client.get("/").get_data(as_text=True)
    assert "/static/css/app.css?v=" in page and "/static/js/app.js?v=" in page
