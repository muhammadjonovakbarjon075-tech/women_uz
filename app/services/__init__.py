"""Service layer: business logic shared by the web app and the Telegram bot.

Services never touch `request`; they take plain values and raise ValidationError
with translation keys, so both the website and the bot can show friendly messages.
"""


class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]):
        super().__init__("validation failed")
        self.errors = errors  # field -> translation key


def clean_text(value, *, max_len: int) -> str:
    """Single-line field: trim and collapse whitespace. Length is checked by the caller;
    we cut at max_len + 1 so oversized input still fails validation instead of being silently cut."""
    return " ".join(str(value or "").split())[: max_len + 1]
