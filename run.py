"""MIRRA'ni ishga tushirish: python run.py

1) pip install -r requirements.txt   (bir marta)
2) python run.py
3) Brauzer o'zi ochiladi: http://localhost:8787
"""
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
WINDOWS = os.name == "nt"


def fix_console():
    """Windows konsoli UTF-8 bo'lmasa ham o'zbekcha/ruscha matn va belgilar serverni yiqitmasin."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass


def pause_if_double_clicked():
    # Windows'da run.py ikki marta bosilgan bo'lsa, oyna darhol yopilib xato ko'rinmay qolmasin
    if WINDOWS and os.environ.get("MIRRA_NO_PAUSE") != "1":
        try:
            input("\nOynani yopish uchun Enter bosing...")
        except EOFError:
            pass


def fail(msg):
    print("\n" + msg, file=sys.stderr)
    pause_if_double_clicked()
    sys.exit(1)


def port_free(host, port):
    import socket
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        if WINDOWS:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        s.bind((host, port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def load_env(path):
    """.env faylini o'qiydi (bo'lsa). Mavjud muhit o'zgaruvchilari ustun turadi."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


def main():
    fix_console()
    if sys.version_info < (3, 10):
        fail(f"Python 3.10 yoki yangirog'i kerak (sizda {sys.version.split()[0]}).\n"
             "Yangi versiyani o'rnating: https://www.python.org/downloads/")
    missing = []
    for mod, pkg in (("flask", "Flask"), ("simple_websocket", "simple-websocket"), ("requests", "requests"),
                     ("cryptography", "cryptography")):
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)
    if missing:
        fail("Kerakli kutubxonalar o'rnatilmagan: " + ", ".join(missing) + "\n"
             "Shu papkada terminalni ochib, quyidagini yozing:\n"
             f'    "{sys.executable}" -m pip install -r requirements.txt\n'
             "Yoki ishga-tushirish.bat (Windows) / ishga-tushirish.sh (Mac) faylidan foydalaning.")

    load_env(os.path.join(HERE, ".env"))
    sys.path.insert(0, HERE)
    from werkzeug.serving import make_server

    from pyserver.app import create_app

    if not os.path.exists(os.path.join(HERE, "dist", "index.html")) and not os.environ.get("DIST_DIR"):
        print("⚠  dist/ papkasi topilmadi — sayt sahifalari ochilmaydi. Zip'ni to'liq oching (barcha papkalar bilan).")

    want = int(os.environ.get("PORT") or 8787)
    host = os.environ.get("HOST") or "127.0.0.1"
    app = create_app()
    server, port = None, want
    # Port band bo'lsa, keyingisini sinab ko'ramiz (masalan, MIRRA allaqachon ochiq bo'lsa)
    for port in range(want, want + 10):
        if not port_free(host, port):
            continue
        try:
            server = make_server(host, port, app, threaded=True)
            break
        except (OSError, SystemExit):  # werkzeug band portda SystemExit chiqaradi
            continue
    if server is None:
        fail(f"{want}–{want + 9} portlar band. Kompyuterni qayta yoqib, yana urinib ko'ring.")
    if port != want:
        print(f"ℹ  {want}-port band edi, {port}-port ishlatilmoqda.")

    url = f"http://localhost:{port}"
    print(f"MIRRA serveri: {url}", flush=True)
    print("Brauzerda shu manzilni oching. To'xtatish uchun: Ctrl + C", flush=True)
    if os.environ.get("NO_BROWSER") != "1":
        import threading
        import webbrowser
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer to'xtatildi.")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        fail("Kutilmagan xato. Yuqoridagi yozuvni to'liq nusxalab yuboring — tuzatib beramiz.")
