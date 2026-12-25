"""Security headers and role-based access helpers."""
from functools import wraps

from flask import abort
from flask_login import current_user

from .extensions import login_manager

CSP = "; ".join(
    [
        "default-src 'self'",
        "img-src 'self' data: blob: https://i.ytimg.com",  # blob: = local previews of photos chosen in a form
        "style-src 'self'",
        "script-src 'self'",
        "font-src 'self'",
        # YouTube iframes are needed from stage 2 (Akademiya).
        "frame-src https://www.youtube-nocookie.com https://www.youtube.com",
        "connect-src 'self'",
        "media-src 'self' blob:",  # spoken answers (read-aloud audio)
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
)


PRIVATE_PREFIXES = ("/ai", "/admin", "/kirish", "/mahalla/panel", "/mahalla/admin", "/akademiya/usta",
                    "/imkoniyatlar/admin", "/studiya/olchamlar", "/bozor/yangi", "/bozor/mening", "/bozor/shikoyatlar",
                    "/studiya/mening-kiyimlarim", "/studiya/kiyim/", "/studiya/katalog/tekshiruv")


def apply_security_headers(response):
    from flask import request

    # Personal pages must never be stored by the browser or the offline service worker.
    if request.path.startswith(PRIVATE_PREFIXES) or request.path.endswith("/tahrir") or request.method != "GET":
        response.headers["Cache-Control"] = "no-store"
    response.headers.setdefault("Content-Security-Policy", CSP)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Permissions-Policy", "camera=(), geolocation=(), microphone=(self)"
    )
    response.headers.setdefault(
        "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
    )
    return response


def role_required(*roles: str):
    """Allow only logged-in users with one of the given roles (admin always passes)."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()  # redirects to the login page
            if not current_user.has_role(*roles):
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator
