# MIRRA: terminalda ishga tushirish (qadamma-qadam)

## Windows

### 1-qadam. Python o'rnating (faqat bir marta)

1. https://www.python.org/downloads/ saytiga kiring va sariq **Download Python** tugmasini bosing.
2. Yuklangan faylni oching.
3. O'rnatish oynasining pastidagi **"Add python.exe to PATH"** belgisini albatta qo'ying.
4. **Install Now** tugmasini bosing.
5. O'rnatish tugagach, kompyuterni qayta yoqing.

### 2-qadam. Zip'ni oching

1. `mirra-python.zip` ustida o'ng tugmani bosing.
2. **Извлечь все** yoki **Extract All** ni tanlang, keyin **Извлечь** yoki **Extract** ni bosing.

### 3-qadam. Terminalni ochish

1. Ochilgan papka ichidagi `mirra` papkasiga kiring. Unda `run.py` fayli ko'rinib turishi kerak.
2. Oynaning yuqorisidagi manzil qatoriga bosing.
3. `cmd` deb yozing va **Enter** bosing. Qora oyna ochiladi, u shu papkada bo'ladi.

### 4-qadam. Buyruqlarni ketma-ket yozing

Har bir qatordan keyin **Enter** bosing va u tugashini kuting.

```
python --version
```
Javob `Python 3.10` yoki undan katta bo'lishi kerak. Agar `'python' is not recognized` chiqsa, 1-qadamga qayting.

```
python -m venv .venv
```
Bu buyruq hech narsa yozmaydi, bu normal holat.

```
.venv\Scripts\python -m pip install -r requirements.txt
```
1–2 daqiqa davom etadi. Oxirida `Successfully installed ...` chiqadi.

```
.venv\Scripts\python run.py
```

Shunday yozuv chiqadi:
```
MIRRA serveri: http://localhost:8787
Brauzerda shu manzilni oching. To'xtatish uchun: Ctrl + C
```
Brauzer o'zi ochiladi. Ochilmasa, brauzerga **http://localhost:8787** deb yozing.

Qora oynani yopmang: u yopilsa, sayt ham ishlamay qoladi.

### To'xtatish va keyingi safar

- To'xtatish: qora oynada **Ctrl + C** bosing.
- Keyingi safar 3-qadamdagidek terminalni `mirra` papkasida oching va faqat shuni yozing:
  ```
  .venv\Scripts\python run.py
  ```

---

## Mac

1. Python o'rnating: https://www.python.org/downloads/ → **Download Python** → faylni ochib o'rnating.
2. `mirra-python.zip` ni ikki marta bosing.
3. **Terminal** dasturini oching (Launchpad → "Terminal").
4. `cd ` deb yozing (oxirida bitta bo'sh joy bilan). Keyin `mirra` papkasini Finder'dan Terminal oynasiga sudrab tashlang va **Enter** bosing.
5. Buyruqlarni ketma-ket yozing:

```
python3 --version
```
```
python3 -m venv .venv
```
```
.venv/bin/python -m pip install -r requirements.txt
```
```
.venv/bin/python run.py
```

Brauzerda **http://localhost:8787** ochiladi. To'xtatish uchun **Ctrl + C** bosing.

Keyingi safar 4-qadamdagidek papkaga kiring va faqat `.venv/bin/python run.py` ni yozing.

---

## Saytda nimani sinash mumkin

| Nima | Qanday |
|---|---|
| Ko'zgu | **Kamerani yoqish** yoki **Surat yuklash** → soch, qosh, lab, tirnoq, xina |
| Mijoz bo'lib kirish | **Chat** → **Men mijozman** → raqam, masalan `90 123 45 67` → rozilik belgisi → kod ekranda chiqadi → kodni kiriting |
| Usta bo'lib kirish | Boshqa brauzer yoki inkognito oynada: **Chat** → **Men ustaman** → `90 000 00 01` |
| Admin panel | http://localhost:8787/admin, kod: `mirra-admin` |
| Rus tili | Yuqoridagi **RU** tugmasi |

## Bu yozuvlar normal, e'tibor bermang

- `[notice] A new release of pip is available`: pip'ning yangi versiyasi chiqqani haqida eslatma.
- `⚠ ADMIN_CODE o'rnatilmagan`: admin kodi standart `mirra-admin`. Faqat o'zingiz sinab ko'rayotganingizda bu muammo emas.
- `ℹ 8787-port band edi, 8788-port ishlatilmoqda`: shu yozuvdagi yangi manzilni oching.

## Xato chiqsa

| Xato | Yechim |
|---|---|
| `'python' is not recognized` / `Python was not found` | Python'ni qayta o'rnating va **"Add python.exe to PATH"** belgisini qo'ying. Keyin kompyuterni qayta yoqing. Yoki `python` o'rniga `py` deb yozing. |
| `can't open file ... run.py` | Terminal noto'g'ri papkada ochilgan. `dir` (Mac'da `ls`) deb yozing: ro'yxatda `run.py` ko'rinishi kerak. Ko'rinmasa, `mirra` papkasiga kiring. |
| `The system cannot find the path specified` (`.venv\Scripts\python`) | `python -m venv .venv` buyrug'i bajarilmagan yoki boshqa papkada bajarilgan. 4-qadamni shu papkada boshidan bajaring. |
| `No module named flask` | `.venv\Scripts\python -m pip install -r requirements.txt` ni qayta yozing. Internet ulanganini tekshiring. |
| Kamera yoqilmayapti | Manzil aynan `http://localhost:8787` bo'lsin. Brauzer so'raganda kameraga ruxsat bering. |

Boshqa xato chiqsa, qora oynadagi yozuvni **to'liq** rasmga oling va yuboring.
