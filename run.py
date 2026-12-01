"""MIRRA'ni ishga tushirish: python run.py

1) pip install -r requirements.txt   (bir marta)
2) python run.py
3) Brauzerda: http://localhost:8787
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_env(path):
    """.env faylini o'qiydi (bo'lsa). Mavjud muhit o'zgaruvchilari ustun turadi."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


def main():
    if sys.version_info < (3, 10):
        sys.exit(f"Python 3.10 yoki yangiroq kerak (sizda {sys.version.split()[0]}). https://www.python.org/downloads/")
    try:
        import flask  # noqa: F401
        import flask_sock  # noqa: F401
        import requests  # noqa: F401
    except ImportError as e:
        sys.exit(f"Kutubxona topilmadi: {e.name}\nAvval shu buyruqni bajaring:\n    pip install -r requirements.txt")

    load_env(os.path.join(HERE, ".env"))
    sys.path.insert(0, HERE)
    from pyserver.app import create_app
    from werkzeug.serving import make_server

    app = create_app()
    port = app.config["MIRRA_PORT"]
    host = os.environ.get("HOST") or "127.0.0.1"
    if not os.path.exists(os.path.join(app.config["MIRRA_DIST"], "index.html")):
        print("⚠  dist/ papkasi topilmadi — sayt sahifalari ochilmaydi (faqat API ishlaydi).")
    try:
        server = make_server(host, port, app, threaded=True)
    except OSError:
        sys.exit(f"{port}-port band. Boshqa dastur ishlayapti yoki MIRRA allaqachon ochiq.\n"
                 f"Boshqa port bilan: PORT=8788 python run.py  (Windows: set PORT=8788 && python run.py)")
    url = f"http://localhost:{port}"
    print(f"MIRRA serveri: {url}", flush=True)
    print("To'xtatish uchun: Ctrl + C", flush=True)
    if os.environ.get("NO_BROWSER") != "1":
        import threading
        import webbrowser
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer to'xtatildi.")


if __name__ == "__main__":
    main()
