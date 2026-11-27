"""Opportunities found by web research on 2026-11-26.

The platform owner reviewed them and approved publishing on 2026-11-27, so `seed-content` inserts them
as published. Items whose deadline has passed are archived automatically, as for any other opportunity."""
from datetime import date

OWNER_PUBLISHED_ON = "2026-11-27"

DRAFTS = [
    {
        "key": "seed:bayer-women-entrepreneurs-2027",
        "title": "Bayer Foundation Women Entrepreneurs Award 2027",
        "summary": "Xalqaro mukofot: Osiyo, Lotin Amerikasi, Afrika va Yaqin Sharqdagi ayol asoschilar uchun. "
                   "Tekshiring: O'zbekiston ishtirokchilari qabul qilinadimi (shartlarda).",
        "category": "grant", "region": "Xalqaro", "deadline": date(2027, 1, 25),
        "source_name": "Bayer Foundation", "source_url": "https://bayerfoundation-wea.com/",
    },
    {
        "key": "seed:brookings-echidna-2027",
        "title": "Brookings Echidna Global Scholars Fellowship 2027",
        "summary": "Global Janub mutaxassislari uchun 6 oylik to'liq moliyalashtirilgan stipendiya; qizlar va ayollar ta'limi bo'yicha ishlovchilar uchun. "
                   "Manba agregator sayt — rasmiy sahifada tekshiring.",
        "category": "dastur", "region": "Xalqaro", "deadline": date(2026, 12, 1),
        "source_name": "Global South Opportunities", "source_url": "https://www.globalsouthopportunities.com/2026/11/18/global-193/",
    },
    {
        "key": "seed:hamroh-2026-2027",
        "title": "«Hamroh»: xotin-qizlar tadbirkorligi uchun 2 trln so'm (2026–2027)",
        "summary": "6 000 ta ayol loyihasini moliyalashtirish rejalashtirilgan. Kreditlar Xalq banki va Mikrokreditbank orqali, arizalar oilakredit.uz da.",
        "category": "dastur", "region": "Butun O'zbekiston", "deadline": None,
        "source_name": "Gazeta.uz", "source_url": "https://www.gazeta.uz/oz/2025/12/04/women-entrepreneurship/",
    },
    {
        "key": "seed:magistratura-kontrakt",
        "title": "Magistraturadagi xotin-qizlarning kontrakti davlat hisobidan qoplanadi",
        "summary": "Davlat OTM magistraturasidagi xotin-qizlarning bazaviy kontrakti qoplanadi. Ariza har o'quv yili OTM rektoriga beriladi.",
        "category": "yangilik", "region": "Butun O'zbekiston", "deadline": None,
        "source_name": "Spot.uz", "source_url": "https://www.spot.uz/oz/2025/09/10/tuition-fee",
    },
    {
        "key": "seed:grant-kvota-2026",
        "title": "Xotin-qizlar uchun 4 000 ta qo'shimcha davlat granti (2026/2027)",
        "summary": "Bakalavriatning kunduzgi ta'limida xotin-qizlar uchun qo'shimcha grant o'rinlari ajratildi.",
        "category": "yangilik", "region": "Butun O'zbekiston", "deadline": None,
        "source_name": "Infoedu", "source_url": "https://infoedu.uz/xotin-qizlar-uchun-4-000-ta-qoshimcha-davlat-granti-kvotasi-ajratildi",
    },
]
