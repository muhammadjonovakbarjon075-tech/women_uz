"""Database models (SQLAlchemy 2 style)."""
from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal

from flask_login import UserMixin
from sqlalchemy import ForeignKey, LargeBinary, Numeric, String, Text, UniqueConstraint
from sqlalchemy import false as sa_false
from sqlalchemy import true as sa_true
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


ROLES = ("user", "usta", "mfy_admin", "admin")


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    phone: Mapped[str] = mapped_column(String(13), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="user")
    region: Mapped[str | None] = mapped_column(String(40))
    # Masters (usta) may show a Telegram link under their lessons - only if they opt in.
    telegram_url: Mapped[str | None] = mapped_column(String(120))
    show_telegram: Mapped[bool] = mapped_column(default=False, server_default=sa_false())
    # Mahalla: the MFY a resident chose; for role mfy_admin it is the MFY she manages.
    mahalla_id: Mapped[int | None] = mapped_column(ForeignKey("mahallas.id"))
    # Faol (mfy_admin) public contact - shown on the MFY page only with her consent.
    faol_public: Mapped[bool] = mapped_column(default=False, server_default=sa_false())
    is_active_flag: Mapped[bool] = mapped_column(default=True)
    # After an admin reset the user must choose her own password before doing anything else.
    must_change_password: Mapped[bool] = mapped_column(default=False, server_default=sa_false())
    # Bumped on every password change/reset: old "remember me" cookies and sessions stop working.
    session_version: Mapped[int] = mapped_column(default=1, server_default="1")
    orders_seen_at: Mapped[datetime | None]   # last visit of "Sizga mos buyurtmalar" (for the "new" count)
    consent_at: Mapped[datetime] = mapped_column(default=utcnow)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    orders: Mapped[list[Order]] = relationship(back_populates="author", foreign_keys="Order.author_id")
    mahalla: Mapped[Mahalla | None] = relationship(foreign_keys=[mahalla_id])

    def set_password(self, raw: str) -> None:
        self.password_hash = generate_password_hash(raw)

    def check_password(self, raw: str) -> bool:
        return check_password_hash(self.password_hash, raw)

    def get_id(self) -> str:  # flask-login: tie the login to the current password generation
        return f"{self.id}.{self.session_version or 1}"

    @property
    def is_active(self) -> bool:  # flask-login hook
        return self.is_active_flag

    def has_role(self, *roles: str) -> bool:
        return self.role == "admin" or self.role in roles


ORDER_CATEGORIES = ("tikuvchilik", "handmade", "pazandalik", "smm", "boshqa")
# open -> agreed (author chose a performer) -> done; "closed" = cancelled/closed by the author or an admin
ORDER_STATUSES = ("open", "agreed", "done", "closed")
ORDER_EVENTS = ("created", "chosen", "unchosen", "done", "closed")


class Order(db.Model):
    """A simple job posting. No payment escrow - the platform only connects people."""

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(20), index=True)
    region: Mapped[str] = mapped_column(String(40), index=True)
    budget: Mapped[int | None]  # so'm, optional
    deadline: Mapped[date | None]
    status: Mapped[str] = mapped_column(String(10), default="open", index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    chosen_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))   # the performer the author agreed with
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    author: Mapped[User] = relationship(back_populates="orders", foreign_keys=[author_id])
    chosen: Mapped[User | None] = relationship(foreign_keys=[chosen_id])
    applications: Mapped[list[Application]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
    photos: Mapped[list[OrderPhoto]] = relationship(back_populates="order", cascade="all, delete-orphan",
                                                    order_by="OrderPhoto.position")
    events: Mapped[list[OrderEvent]] = relationship(back_populates="order", cascade="all, delete-orphan",
                                                    order_by="OrderEvent.id")


class OrderPhoto(db.Model):
    """Sample photo of what is wanted: re-encoded WebP, EXIF dropped, kept in the database."""

    __tablename__ = "order_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    position: Mapped[int] = mapped_column(default=0)
    webp: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)

    order: Mapped[Order] = relationship(back_populates="photos")


class OrderEvent(db.Model):
    """Simple history the author and the chosen performer see."""

    __tablename__ = "order_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    kind: Mapped[str] = mapped_column(String(12))
    actor_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    order: Mapped[Order] = relationship(back_populates="events")
    actor: Mapped[User | None] = relationship()


class Application(db.Model):
    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("order_id", "user_id", name="uq_application_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    order: Mapped[Order] = relationship(back_populates="applications")
    user: Mapped[User] = relationship()


class CalcResult(db.Model):
    """Saved financial calculator results (only for logged-in users)."""

    __tablename__ = "calc_results"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    label: Mapped[str] = mapped_column(String(80))
    material_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    hours_per_item: Mapped[Decimal] = mapped_column(Numeric(6, 2))
    hourly_rate: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    monthly_overhead: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    items_per_month: Mapped[int]
    margin_percent: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    unit_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    suggested_price: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    monthly_profit: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


# ---------------------------------------------------------------------------
# Academy
# ---------------------------------------------------------------------------

LESSON_STATUSES = ("unchecked", "approved", "rejected")
LESSON_LEVELS = ("boshlangich", "orta", "yuqori")
VIDEO_LANGS = ("uz-latn", "uz-cyrl", "ru", "en")


class Craft(db.Model):
    __tablename__ = "crafts"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(80))
    description: Mapped[str] = mapped_column(Text, default="")
    position: Mapped[int] = mapped_column(default=0)
    # Legacy single supply link (kept for old databases; data moved to supply_links by migration).
    supplies_url: Mapped[str | None] = mapped_column(String(300))
    supplies_label: Mapped[str | None] = mapped_column(String(80))
    # Cover photo uploaded by an admin (re-encoded 720x480 WebP, ~60 KB). Kept in the database because
    # Render's disk is wiped on every deploy. photo_version > 0 means "use this instead of the built-in photo".
    photo_webp: Mapped[bytes | None] = mapped_column(LargeBinary, deferred=True)
    photo_credit: Mapped[str | None] = mapped_column(String(200))
    photo_version: Mapped[int] = mapped_column(default=0, server_default="0")

    lessons: Mapped[list[Lesson]] = relationship(back_populates="craft", order_by="Lesson.position")


class Lesson(db.Model):
    __tablename__ = "lessons"

    id: Mapped[int] = mapped_column(primary_key=True)
    craft_id: Mapped[int] = mapped_column(ForeignKey("crafts.id"), index=True)
    position: Mapped[int] = mapped_column(default=0)
    level: Mapped[str] = mapped_column(String(20), default="boshlangich")
    title: Mapped[str] = mapped_column(String(140))
    theory: Mapped[str] = mapped_column(Text)
    task: Mapped[str] = mapped_column(Text)

    youtube_id: Mapped[str | None] = mapped_column(String(11))
    video_title: Mapped[str | None] = mapped_column(String(200))
    video_channel: Mapped[str | None] = mapped_column(String(120))
    video_lang: Mapped[str | None] = mapped_column(String(10))
    video_minutes: Mapped[int | None]
    why_chosen: Mapped[str | None] = mapped_column(String(200))

    status: Mapped[str] = mapped_column(String(12), default="unchecked", index=True)
    review_note: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime | None]
    author_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))  # None = platform lesson
    # "Videoni o'qing": step-by-step text of the video for viewers who cannot hear it.
    # none -> ai (draft written by AI, shown with a note) -> approved (checked by an admin); failed = try again
    video_text: Mapped[str | None] = mapped_column(Text)
    video_text_status: Mapped[str] = mapped_column(String(10), default="none", server_default="none")
    video_text_video: Mapped[str | None] = mapped_column(String(11))   # the youtube_id the text was made for
    video_text_reports: Mapped[int] = mapped_column(default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)

    craft: Mapped[Craft] = relationship(back_populates="lessons")
    author: Mapped[User | None] = relationship()
    questions: Mapped[list[QuizQuestion]] = relationship(
        back_populates="lesson", cascade="all, delete-orphan", order_by="QuizQuestion.position"
    )


class QuizQuestion(db.Model):
    __tablename__ = "quiz_questions"

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id"), index=True)
    position: Mapped[int] = mapped_column(default=0)
    text: Mapped[str] = mapped_column(String(300))
    options: Mapped[list] = mapped_column(db.JSON)  # list[str], 2-4 items
    correct: Mapped[int]

    lesson: Mapped[Lesson] = relationship(back_populates="questions")


class LessonProgress(db.Model):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_progress_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id"), index=True)
    score: Mapped[int] = mapped_column(default=0)
    total: Mapped[int] = mapped_column(default=0)
    completed_at: Mapped[datetime] = mapped_column(default=utcnow)


class Certificate(db.Model):
    __tablename__ = "certificates"
    __table_args__ = (UniqueConstraint("user_id", "craft_id", name="uq_certificate_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    craft_id: Mapped[int] = mapped_column(ForeignKey("crafts.id"))
    lessons_count: Mapped[int]
    issued_at: Mapped[datetime] = mapped_column(default=utcnow)

    user: Mapped[User] = relationship()
    craft: Mapped[Craft] = relationship()


# ---------------------------------------------------------------------------
# AI advisor
# ---------------------------------------------------------------------------


class Conversation(db.Model):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(80), default="Yangi suhbat")
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    messages: Mapped[list[ChatMessage]] = relationship(
        back_populates="conversation", cascade="all, delete-orphan", order_by="ChatMessage.id"
    )


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(10))  # "user" | "assistant"
    content: Mapped[str] = mapped_column(Text)
    provider: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(default=utcnow, index=True)

    conversation: Mapped[Conversation] = relationship(back_populates="messages")


# ---------------------------------------------------------------------------
# Imkoniyatlar (opportunities & news)
# ---------------------------------------------------------------------------

OPPORTUNITY_CATEGORIES = ("grant", "kurs", "dastur", "tanlov", "ish", "yangilik")
OPPORTUNITY_STATUSES = ("draft", "active", "archived")
SCOPE_REGIONS = ("Butun O'zbekiston", "Xalqaro")  # in addition to the 14 regions


class Opportunity(db.Model):
    __tablename__ = "opportunities"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(20), index=True)
    region: Mapped[str] = mapped_column(String(40), index=True)
    source_name: Mapped[str] = mapped_column(String(120))
    source_url: Mapped[str] = mapped_column(String(500))
    published_on: Mapped[date | None]
    deadline: Mapped[date | None] = mapped_column(index=True)
    status: Mapped[str] = mapped_column(String(10), default="draft", index=True)
    origin: Mapped[str] = mapped_column(String(10), default="manual")  # manual | rss
    external_id: Mapped[str | None] = mapped_column(String(500), unique=True)  # RSS guid/link
    feed_id: Mapped[int | None] = mapped_column(ForeignKey("rss_feeds.id"))
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)


class RssFeed(db.Model):
    __tablename__ = "rss_feeds"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    url: Mapped[str] = mapped_column(String(500), unique=True)
    default_category: Mapped[str] = mapped_column(String(20), default="yangilik")
    default_region: Mapped[str] = mapped_column(String(40), default="Butun O'zbekiston")
    active: Mapped[bool] = mapped_column(default=True, server_default=sa_true())
    last_fetched_at: Mapped[datetime | None]
    last_error: Mapped[str | None] = mapped_column(String(300))


# ---------------------------------------------------------------------------
# Mahalla
# ---------------------------------------------------------------------------


class Mahalla(db.Model):
    __tablename__ = "mahallas"
    __table_args__ = (UniqueConstraint("region", "district", "name", name="uq_mahalla_place"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    region: Mapped[str] = mapped_column(String(40), index=True)
    district: Mapped[str] = mapped_column(String(80), index=True)
    # Office contacts entered by the admin (public institutional data, not the activist's private phone).
    phone: Mapped[str | None] = mapped_column(String(20))
    address: Mapped[str | None] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    posts: Mapped[list[MahallaPost]] = relationship(
        back_populates="mahalla", cascade="all, delete-orphan", order_by="MahallaPost.created_at.desc()"
    )


class MahallaPost(db.Model):
    """Announcement by the mahalla's women's activist (faol)."""

    __tablename__ = "mahalla_posts"

    id: Mapped[int] = mapped_column(primary_key=True)
    mahalla_id: Mapped[int] = mapped_column(ForeignKey("mahallas.id"), index=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(160))
    body: Mapped[str] = mapped_column(Text)
    deadline: Mapped[date | None]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    mahalla: Mapped[Mahalla] = relationship(back_populates="posts")
    author: Mapped[User] = relationship()


class MahallaMessage(db.Model):
    """A resident's message to her mahalla's faol. Phone is attached only if the sender ticks consent."""

    __tablename__ = "mahalla_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    mahalla_id: Mapped[int] = mapped_column(ForeignKey("mahallas.id"), index=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    topic: Mapped[str] = mapped_column(String(30))
    text: Mapped[str] = mapped_column(Text)
    share_phone: Mapped[bool] = mapped_column(default=False)
    is_read: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(default=utcnow, index=True)

    sender: Mapped[User] = relationship()


# ---------------------------------------------------------------------------
# Tikuv studiyasi
# ---------------------------------------------------------------------------


class MeasurementProfile(db.Model):
    """Body measurements a user chose to save (personal data: saved only on explicit request, deletable)."""

    __tablename__ = "measurement_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    label: Mapped[str] = mapped_column(String(60))
    data: Mapped[dict] = mapped_column(db.JSON)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


GARMENT_STATUSES = ("private", "pending", "public", "rejected")


class SavedGarment(db.Model):
    """A garment the user calculated in the studio and chose to keep ("Mening kiyimlarim").
    The form (measurements) is personal and is shown only to the owner. A garment can be offered to the
    public catalog with a photo of the finished piece; the catalog never shows measurements."""

    __tablename__ = "saved_garments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    slug: Mapped[str] = mapped_column(String(20))
    title: Mapped[str] = mapped_column(String(60))
    form: Mapped[dict] = mapped_column(db.JSON)
    fabric_width: Mapped[int] = mapped_column(default=150)
    fabric_cm: Mapped[int | None]
    status: Mapped[str] = mapped_column(String(10), default="private", server_default="private", index=True)
    note: Mapped[str] = mapped_column(String(200), default="", server_default="")
    photo_webp: Mapped[bytes | None] = mapped_column(LargeBinary, deferred=True)
    published_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)

    user: Mapped[User] = relationship()


# ---------------------------------------------------------------------------
# Huquq va yordam (rights & support guide) + supply links
# ---------------------------------------------------------------------------

# older categories (himoya, mehnat, oila, ijtimoiy, murojaat) were retired on 2026-12-22; their texts stay in translations
GUIDE_CATEGORIES = ("tadbirkorlik", "talim")


class GuideArticle(db.Model):
    __tablename__ = "guide_articles"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    category: Mapped[str] = mapped_column(String(20), index=True)
    title: Mapped[str] = mapped_column(String(160))
    summary: Mapped[str] = mapped_column(String(400))
    body: Mapped[str] = mapped_column(Text)              # plain text; "• " lines become a list
    source_name: Mapped[str] = mapped_column(String(160))
    source_url: Mapped[str] = mapped_column(String(500))
    extra_sources: Mapped[list] = mapped_column(db.JSON, default=list)   # [[name, url], ...]
    checked_on: Mapped[date]
    position: Mapped[int] = mapped_column(default=0)
    published: Mapped[bool] = mapped_column(default=True, server_default=sa_true())
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)


class Hotline(db.Model):
    __tablename__ = "hotlines"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(String(20))
    label: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(String(300), default="")
    position: Mapped[int] = mapped_column(default=0)
    active: Mapped[bool] = mapped_column(default=True, server_default=sa_true())


SUPPLY_PLATFORMS = ("telegram", "instagram", "website")


class SupplyLink(db.Model):
    """Where to buy materials for a craft: Telegram/Instagram channel or shop site (admin-managed)."""

    __tablename__ = "supply_links"

    id: Mapped[int] = mapped_column(primary_key=True)
    craft_id: Mapped[int] = mapped_column(ForeignKey("crafts.id"), index=True)
    title: Mapped[str] = mapped_column(String(120))
    url: Mapped[str] = mapped_column(String(300))
    platform: Mapped[str] = mapped_column(String(12))
    region: Mapped[str | None] = mapped_column(String(40))
    district: Mapped[str | None] = mapped_column(String(80))
    note: Mapped[str | None] = mapped_column(String(200))
    position: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


# ---------------------------------------------------------------- Hunarmand bozori (handmade marketplace)

PRODUCT_CATEGORIES = ("kiyim", "taqinchoq", "shirinlik", "sovun_gul", "toquv", "uy_bezak", "boshqa")
DELIVERY_OPTIONS = ("olib_ketish", "pochta", "kelishiladi")
PRODUCT_STATUSES = ("active", "sold", "hidden")
REPORT_REASONS = ("firibgarlik", "taqiqlangan", "notogri", "boshqa")


class Product(db.Model):
    """A handmade item a woman offers for sale. The platform only connects seller and buyer:
    no online payment, contact goes straight to the seller (Telegram, or phone if she agrees)."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    seller_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(20), index=True)
    price: Mapped[int]  # so'm
    region: Mapped[str] = mapped_column(String(40), index=True)
    district: Mapped[str | None] = mapped_column(String(80))
    delivery: Mapped[str] = mapped_column(String(20), default="kelishiladi")
    telegram: Mapped[str | None] = mapped_column(String(40))  # username without @
    show_phone: Mapped[bool] = mapped_column(default=False, server_default=sa_false())
    status: Mapped[str] = mapped_column(String(10), default="active", index=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)

    seller: Mapped[User] = relationship()
    photos: Mapped[list[ProductPhoto]] = relationship(
        back_populates="product", cascade="all, delete-orphan", order_by="ProductPhoto.position")
    reports: Mapped[list[ProductReport]] = relationship(back_populates="product", cascade="all, delete-orphan")


class ProductPhoto(db.Model):
    """Re-encoded WebP (longest side 1000 px, EXIF/GPS dropped). Kept in the database because the
    free web service has no persistent disk."""

    __tablename__ = "product_photos"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    position: Mapped[int] = mapped_column(default=0)
    webp: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    product: Mapped[Product] = relationship(back_populates="photos")


class ProductReport(db.Model):
    __tablename__ = "product_reports"
    __table_args__ = (UniqueConstraint("product_id", "user_id", name="uq_product_report_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    reason: Mapped[str] = mapped_column(String(20))
    note: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(default=utcnow)

    product: Mapped[Product] = relationship(back_populates="reports")
    user: Mapped[User] = relationship()
