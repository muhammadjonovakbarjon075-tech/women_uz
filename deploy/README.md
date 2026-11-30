# MIRRA'ni O'zbekistondagi serverga joylash

O'zbekistonning «Shaxsga doir ma'lumotlar to'g'risida»gi qonuniga ko'ra, fuqarolarning shaxsiy ma'lumotlari (telefon raqami, yozishmalar) O'zbekiston hududidagi serverda saqlanishi kerak. Bu to'plam MIRRA'ni istalgan Linux serverda (VPS) bitta buyruq bilan ishga tushiradi.

## Kerakli narsalar

- **O'zbekistondagi VPS.** 1 vCPU, 1–2 GB RAM, 20 GB disk yetarli. Tizim: Ubuntu 22.04 yoki 24.04.
- **Domen**, masalan `mirra.uz`. Uning **A yozuvi** server IP manziliga yo'naltirilgan bo'lishi kerak.
- **80 va 443 portlar ochiq** bo'lishi kerak: HTTPS sertifikati shu portlar orqali avtomatik olinadi.

## O'rnatish (Ubuntu)

1. Docker'ni o'rnating:

```bash
curl -fsSL https://get.docker.com | sh
```

2. Loyihani yuklab oling:

```bash
git clone -b mirra https://github.com/muhammadjonovakbarjon075-tech/women_uz.git mirra && cd mirra/deploy
```

3. Sozlamalar faylini yarating va to'ldiring:

```bash
cp ../.env.example .env && nano .env
```

Albatta to'ldiriladiganlar:
- `ADMIN_CODE` — kuchli maxfiy kod.
- `PUBLIC_URL=https://mirra.uz`
- `SEED_DEMO=0`
- `TELEGRAM_BOT_TOKEN` va `TELEGRAM_BOT_USERNAME`

`DEMO_MODE` bo'sh qolishi kerak.

4. Ishga tushiring:

```bash
DOMAIN=mirra.uz docker compose up -d --build
```

Bir necha daqiqadan keyin `https://mirra.uz` ochiladi. Sertifikatni Caddy avtomatik oladi va o'zi yangilab turadi.

## Har kungi ishlar

| Vazifa | Buyruq |
|---|---|
| Holatni ko'rish | `docker compose ps` |
| Loglar | `docker compose logs -f app` |
| Yangilash | `git pull && DOMAIN=mirra.uz docker compose up -d --build` |
| Qo'lda zaxira | `docker compose exec backup node scripts/backup.mjs` |

## Zaxira nusxalar

`backup` xizmati har 24 soatda bazaning izchil nusxasini `deploy/backups/` papkasiga saqlaydi. Oxirgi 14 kunlik nusxa turadi. Nusxa server ishlab turgan paytda ham xavfsiz olinadi (`VACUUM INTO`).

Bu papkani vaqti-vaqti bilan **boshqa joyga** ham ko'chirib turing: server diski buzilsa, nusxalar ham yo'qolmasin.

### Nusxadan tiklash

```bash
docker compose stop app
```

```bash
docker run --rm -v deploy_mirra-data:/data -v "$PWD/backups":/b alpine cp /b/mirra-YYYY-MM-DD-HH-MM-SS.db /data/mirra.db
```

```bash
docker compose start app
```

> Hajm (volume) nomi papka nomiga bog'liq. Aniq nomini `docker volume ls` buyrug'i bilan tekshiring.

Yuklangan rasmlar `mirra-data` hajmidagi `uploads/` papkasida saqlanadi. Ularni ham zaxiralash kerak bo'lsa, shu hajmning nusxasini oling.
