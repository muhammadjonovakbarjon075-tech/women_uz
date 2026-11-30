// Ikki tilli interfeys: o'zbek (uz) va rus (ru).
// Har bir kalit: [o'zbekcha, ruscha]. Ikkala til yonma-yon — tarjima tushib qolmaydi (testda tekshiriladi).
//
// HTML'da:  data-i18n="kalit"        -> textContent
//           data-i18n-html="kalit"   -> innerHTML (faqat shu lug'atdagi ishonchli matn)
//           data-i18n-ph / -title / -aria / -alt -> placeholder / title / aria-label / alt

export const LANGS = ['uz', 'ru'];
const KEY = 'mirra.lang';

export const DICT = {
  // ---------------------------------------------------------------- umumiy
  'meta.title': ["MIRRA — AI go'zallik ko'zgusi", 'MIRRA — AI-зеркало красоты'],
  'meta.desc': ["Salonga borishdan oldin yangi qiyofangizni kamerada jonli ko'ring va ustangiz bilan shu yerda kelishib oling.", 'Примерьте новый образ на камере до визита в салон и договоритесь с мастером прямо здесь.'],
  tagline: ["AI go'zallik ko'zgusi", 'AI-зеркало красоты'],
  'nav.aria': ["Bo'limlar", 'Разделы'],
  'nav.mirror': ["Ko'zgu", 'Зеркало'],
  'nav.care': ['Parvarish', 'Уход'],
  'nav.chat': ['Chat', 'Чат'],
  'lang.switch': ['Tilni tanlash', 'Выбор языка'],
  'fps.title': ['Kadr/soniya', 'Кадров/сек'],
  close: ['Yopish', 'Закрыть'],
  'privacy.title': ['Maxfiylik siyosati — MIRRA', 'Политика конфиденциальности — MIRRA'],
  'privacy.back': ["← MIRRA'ga qaytish", '← Вернуться в MIRRA'],
  loading: ['Yuklanmoqda…', 'Загрузка…'],

  // ---------------------------------------------------------------- kirish ekrani
  'intro.eyebrow': ['Salonga borishdan oldin', 'До визита в салон'],
  'intro.title': ["Yangi qiyofangizni <em>hoziroq</em> ko'ring", 'Увидьте новый образ <em>прямо сейчас</em>'],
  'intro.lead': ['Soch rangi, qosh, lab, shellac va xina — kamerada, real vaqtda. Yoqqanini bir bosishda ustangizga yuboring.', 'Цвет волос, брови, губы, шеллак и хна — на камере, в реальном времени. Понравилось — отправьте мастеру в один клик.'],
  'intro.camera': ['Kamerani yoqish', 'Включить камеру'],
  'intro.upload': ['Surat yuklash', 'Загрузить фото'],
  'intro.privacy': ['🔒 Tasvir qurilmangizda qayta ishlanadi va serverga yuborilmaydi.', '🔒 Изображение обрабатывается на вашем устройстве и не отправляется на сервер.'],
  'hero.balayage': ['Balayage', 'Балаяж'],
  'hero.shellac': ['Shellac', 'Шеллак'],
  'hero.makeup': ['Make-up', 'Макияж'],
  'stage.aria': ["Jonli ko'rinish", 'Живой просмотр'],
  'hand.tip': ["✋ Qo'lingizni kaftning orqa tomoni bilan kameraga ko'rsating", '✋ Покажите камере тыльную сторону ладони'],

  // ---------------------------------------------------------------- asboblar paneli
  'hand.spread': ["✋ Barmoqlaringizni yoyib, kaftning orqa tomonini kameraga ko'rsating", '✋ Разведите пальцы и покажите камере тыльную сторону ладони'],
  'toolbar.aria': ['Sahna boshqaruvi', 'Управление сценой'],
  'tool.camera': ['📷 Kamera', '📷 Камера'],
  'tool.cameraOff': ["⏸ Kamerani o'chirish", '⏸ Выключить камеру'],
  'tool.photo': ['🖼 Surat', '🖼 Фото'],
  'tool.compare': ['◐ Oldin / keyin', '◐ До / после'],
  'tool.hands': ["🙌 Qo'lsiz", '🙌 Без рук'],
  'tool.hands.title': ["Qoshni ko'taring — keyingi rang. Og'iz ochiq — oldin/keyin. Jilmaying — surat.", 'Поднимите брови — следующий цвет. Откройте рот — до/после. Улыбнитесь — фото.'],
  'tool.save': ['⤓ Saqlash', '⤓ Сохранить'],
  'tool.share': ['✉ Ustaga yuborish', '✉ Отправить мастеру'],
  'hands.hint': ["<b>Qo'lsiz rejim:</b> qoshni ko'taring → keyingi rang · og'izni oching → oldin/keyin · 1 soniya jilmaying → surat", '<b>Режим «без рук»:</b> поднимите брови → следующий цвет · откройте рот → до/после · улыбнитесь на 1 секунду → фото'],

  // ---------------------------------------------------------------- panel tablari
  'panel.aria': ['Sozlamalar', 'Настройки'],
  'tab.hair': ['Soch', 'Волосы'],
  'tab.brow': ['Qosh', 'Брови'],
  'tab.lip': ['Lab', 'Губы'],
  'tab.nails': ['Tirnoq', 'Ногти'],
  'tab.muse': ['Ilhom', 'Идеи'],
  'label.shape': ['Shakl', 'Форма'],
  'label.technique': ['Texnika', 'Техника'],
  'label.color': ['Rang', 'Цвет'],
  'label.texture': ['Tekstura', 'Текстура'],
  'label.design': ['Dizayn', 'Дизайн'],
  'label.finish': ['Qoplama', 'Покрытие'],

  'hair.title': ['Soch rangi', 'Цвет волос'],
  'hair.on': ['Soch rangini yoqish', 'Включить окрашивание'],
  'hair.mode': ["Bo'yash texnikasi", 'Техника окрашивания'],
  'hair.full': ["To'liq", 'Полное'],
  'hair.ombre': ['Ombre', 'Омбре'],
  'hair.balayage': ['Balayage', 'Балаяж'],
  'hair.base': ['Asosiy rang', 'Основной цвет'],
  'hair.root': ['Ildiz rangi', 'Цвет у корней'],
  'hair.ends': ['Uchlar / tolalar rangi', 'Цвет кончиков / прядей'],
  'hair.intensity': ['Intensivlik', 'Интенсивность'],
  'hair.custom': ["O'z rangingiz", 'Свой цвет'],
  'master.card': ['Usta uchun karta', 'Карта для мастера'],
  'tech.full': ["To'liq bo'yash", 'Полное окрашивание'],
  'master.blond': ["Och tonlar uchun avval blondlash kerak bo'lishi mumkin.", 'Для светлых оттенков может понадобиться предварительное осветление.'],

  'brow.title': ['Qosh', 'Брови'],
  'brow.on': ['Qoshni yoqish', 'Включить брови'],
  'brow.shape': ['Qosh shakli', 'Форма бровей'],
  'brow.natural': ['Tabiiy', 'Естественные'],
  'brow.arch': ['Arka', 'Дугой'],
  'brow.bold': ['Qalin', 'Широкие'],
  'brow.soft': ['Yumshoq', 'Мягкие'],
  'brow.powder': ['Pudra', 'Пудровые'],
  'brow.micro': ['Mikroblading', 'Микроблейдинг'],
  'brow.saturation': ["To'yinganlik", 'Насыщенность'],

  'lip.title': ["Lab bo'yog'i", 'Помада'],
  'lip.on': ["Lab bo'yog'ini yoqish", 'Включить помаду'],
  'lip.matte': ['Mat', 'Матовая'],
  'lip.satin': ['Satin', 'Сатиновая'],
  'lip.gloss': ['Glyanets', 'Глянцевая'],
  'lip.coverage': ['Qoplama', 'Плотность'],
  'lip.looks': ['Tayyor obrazlar', 'Готовые образы'],
  'look.daily': ['Kundalik', 'На каждый день'],
  'look.bride': ['Kelin', 'Невеста'],
  'look.evening': ['Kechki', 'Вечерний'],
  'look.applied': ['«{name}» obrazi qo\'llandi', 'Образ «{name}» применён'],

  'nails.title': ['Shellac', 'Шеллак'],
  'nails.on': ['Tirnoqlarni yoqish', 'Включить ногти'],
  'nails.hint': ["Qo'lingizni kaftning orqa tomoni bilan kameraga ko'rsating — AI har bir tirnoqni topib, lakni \"suradi\".", 'Покажите камере тыльную сторону ладони — AI найдёт каждый ноготь и «нанесёт» покрытие.'],
  'nails.design': ['Tirnoq dizayni', 'Дизайн ногтей'],
  'nails.shape': ['Tirnoq shakli', 'Форма ногтей'],
  'nails.gloss': ['Glyanets', 'Глянец'],
  'nails.matte': ['Mat top', 'Матовый топ'],
  'nails.always': ["Kaft tomonida ham ko'rsatish", 'Показывать и со стороны ладони'],
  'henna.title': ['Xina', 'Хна'],
  'henna.on': ['Xinani yoqish', 'Включить хну'],
  'henna.pattern': ['Naqsh', 'Узор'],
  'henna.depth': ["To'qlik", 'Насыщенность'],

  'muse.title': ['Ilhom pipetkasi', 'Пипетка вдохновения'],
  'muse.hint': ["Istalgan rasmni yuklang: quyosh botishi, anor, sevimli ko'ylagingiz yoki Pinterest'dagi obraz. AI undan ranglarni ajratadi, siz esa ularni sochingiz, labingiz yoki tirnog'ingizda sinab ko'rasiz.", 'Загрузите любое фото: закат, гранат, любимое платье или образ из Pinterest. AI выделит из него цвета, а вы примерите их на волосах, губах или ногтях.'],
  'muse.pick': ['Rasm tanlash', 'Выбрать фото'],
  'muse.alt': ['Ilhom rasmi', 'Фото для вдохновения'],
  'muse.toHair': ['Sochga', 'Волосы'],
  'muse.toLip': ['Labga', 'Губы'],
  'muse.toNail': ['Tirnoqqa', 'Ногти'],
  'applied.hair': ["Rang sochga qo'llandi", 'Цвет применён к волосам'],
  'applied.lip': ["Rang labga qo'llandi", 'Цвет применён к губам'],
  'applied.nail': ["Rang tirnoqqa qo'llandi", 'Цвет применён к ногтям'],
  'outfit.title': ['Libosimga moslash', 'Подобрать к одежде'],
  'outfit.hint': ['AI kadrdagi kiyimingiz rangini aniqlaydi va unga mos lab rangi hamda soch tonini tavsiya qiladi.', 'AI определит цвет вашей одежды в кадре и подберёт к нему помаду и оттенок волос.'],
  'outfit.btn': ['Kiyimimni tahlil qilish', 'Проанализировать одежду'],
  'outfit.needSource': ['Avval kamerani yoqing yoki surat yuklang', 'Сначала включите камеру или загрузите фото'],
  'outfit.notVisible': ["Kiyim kadrda yetarlicha ko'rinmadi. Kameradan biroz uzoqlashing — yelka va ko'krak ko'rinsin.", 'Одежду плохо видно в кадре. Отойдите чуть дальше, чтобы были видны плечи и грудь.'],
  'outfit.neutral': ['Kiyimingiz neytral tonda — yorqin lab aksenti chiroyli turadi', 'Одежда нейтрального тона — яркий акцент на губах будет смотреться красиво'],
  'outfit.main': ['Kiyimingizning asosiy rangi', 'Основной цвет одежды'],
  'outfit.lip': ['Tavsiya etilgan lab rangi (analog garmoniya)', 'Рекомендуемый цвет губ (аналоговая гармония)'],
  'outfit.hair': ['Mos soch toni', 'Подходящий оттенок волос'],
  'outfit.accent': ['Ombre uchlari uchun dadil aksent (komplementar)', 'Смелый акцент для кончиков омбре (комплементарный)'],
  'outfit.apply': ["Obrazni qo'llash", 'Применить образ'],
  'outfit.applied': ["Libosingizga mos obraz qo'llandi", 'Применён образ под вашу одежду'],
  'foot.mirror': ["Natija — vizual taxmin. Yakuniy rang sochingizning hozirgi holatiga bog'liq, ustangiz bilan maslahatlashing.", 'Результат — визуальная оценка. Итоговый цвет зависит от состояния ваших волос, посоветуйтесь с мастером.'],

  // ---------------------------------------------------------------- ko'zgu xabarlari
  'tone.warm': ['Iliq teri ohangi', 'Тёплый подтон кожи'],
  'tone.cool': ['Sovuq teri ohangi', 'Холодный подтон кожи'],
  'tone.neutral': ['Neytral teri ohangi', 'Нейтральный подтон кожи'],
  'tone.title': ["Oltin nuqta bilan belgilangan ranglar sizga ko'proq mos keladi", 'Цвета с золотой точкой подходят вам больше всего'],
  'tone.rec': ['Sizga mos', 'Вам подходит'],
  'webgl.err': ["Brauzeringiz WebGL'ni qo'llab-quvvatlamaydi. Chrome yoki Safari'ning yangi versiyasidan foydalaning.", 'Ваш браузер не поддерживает WebGL. Используйте свежую версию Chrome или Safari.'],
  'ai.engine': ['AI dvigatel yuklanmoqda…', 'Загрузка AI-движка…'],
  'ai.hair': ['Soch modeli tayyorlanmoqda…', 'Подготовка модели волос…'],
  'ai.face': ['Yuz modeli tayyorlanmoqda…', 'Подготовка модели лица…'],
  'ai.hand': ["Qo'l modeli tayyorlanmoqda…", 'Подготовка модели рук…'],
  'ai.fail': ["AI modelni yuklab bo'lmadi. Sahifani yangilab ko'ring.", 'Не удалось загрузить AI-модель. Обновите страницу.'],
  'cam.asking': ["Kameraga ruxsat so'ralmoqda…", 'Запрашиваем доступ к камере…'],
  'cam.denied': ['Kameraga ruxsat berilmadi. Brauzer sozlamalaridan ruxsat bering yoki surat yuklang.', 'Доступ к камере запрещён. Разрешите его в настройках браузера или загрузите фото.'],
  'cam.fail': ["Kamerani ochib bo'lmadi. Surat yuklab ko'ring.", 'Не удалось открыть камеру. Попробуйте загрузить фото.'],
  'photo.fail': ["Suratni ochib bo'lmadi", 'Не удалось открыть фото'],
  'shot.saved': ['Surat saqlandi', 'Фото сохранено'],
  'split.before': ['Oldin', 'До'],
  'split.after': ['Keyin', 'После'],
  'compare.new': ['Yangi qiyofa', 'Новый образ'],
  'compare.ba': ['Oldin / keyin', 'До / после'],
  'hands.cameraOnly': ["Qo'lsiz rejim kamera bilan ishlaydi", 'Режим «без рук» работает с камерой'],
  'share.needLook': ['Avval biror rang yoki dizaynni yoqing', 'Сначала включите хотя бы один цвет или дизайн'],

  // ---------------------------------------------------------------- parvarish
  'care.eyebrow': ['Kundalik parvarish', 'Ежедневный уход'],
  'care.title': ['Qalin soch, uzun kiprik —<br /><em>har kungi kichik odatlardan</em>', 'Густые волосы, длинные ресницы —<br /><em>из маленьких ежедневных привычек</em>'],
  'care.lead': ["Ilmiy asosi ko'rsatilgan rejalar, uy maskalari va YouTube'dagi eng foydali deb topilgan videolar bir joyda.", 'Планы ухода с указанием научной базы, домашние маски и самые полезные видео с YouTube — в одном месте.'],
  'care.streak': ['kun ketma-ket', 'дней подряд'],
  'care.today': ['bugungi reja', 'план на сегодня'],
  'care.tabs': ['Parvarish mavzulari', 'Темы ухода'],
  'care.disclaimer': ["Bu ma'lumotlar tibbiy maslahat o'rnini bosmaydi. Kuchli yoki to'satdan boshlangan soch to'kilishida dermatolog yoki trixologga murojaat qiling.", 'Эта информация не заменяет консультацию врача. При сильном или внезапном выпадении волос обратитесь к дерматологу или трихологу.'],
  'care.routine': ['Kundalik reja', 'Ежедневный план'],
  'care.recipes': ['Retseptlar', 'Рецепты'],
  'care.done': ['Bajarildi: {title}', 'Выполнено: {title}'],
  'care.inPlan': ['★ Rejamda', '★ В плане'],
  'care.addPlan': ["☆ Rejaga qo'shish", '☆ Добавить в план'],
  'care.for': ['Kimga', 'Кому'],
  'care.time': ['Vaqt', 'Время'],
  'care.freq': ['Qanchalik tez-tez', 'Как часто'],
  'care.ingredients': ['Tarkibi', 'Состав'],
  'care.steps': ['Tayyorlash', 'Приготовление'],
  'care.videos': ["YouTube'dagi eng foydali videolar", 'Самые полезные видео на YouTube'],
  'care.ytSearch': ["YouTube'da eng ko'p ko'rilganlar ↗", 'Самые просматриваемые на YouTube ↗'],
  'care.ytNote': ['Saralash: tomoshabinlar bergan layklarning ko\'rishlarga nisbati × ommaboplik. Shunchaki mashhur emas, haqiqatan "foydali" deb baholangan videolar yuqorida. Raqamlar YouTube\'dan olinadi.', 'Сортировка: доля лайков от просмотров × популярность. Вверху — не просто популярные, а действительно оценённые зрителями как полезные видео. Цифры берутся из YouTube.'],
  'care.noVideos': ["Videolar hali qo'shilmagan. Administrator ularni admin paneldan YouTube bilan sinxronlaydi yoki qo'lda qo'shadi.", 'Видео пока не добавлены. Администратор синхронизирует их с YouTube или добавит вручную в админ-панели.'],
  'care.pinned': ['Tavsiya', 'Рекомендуем'],
  'care.likes': ['layk', 'лайков'],

  // ---------------------------------------------------------------- admin panel
  'adm.title': ['MIRRA Admin', 'MIRRA Админ'],
  'adm.panel': ['Boshqaruv paneli', 'Панель управления'],
  'adm.code': ['Administrator kodi', 'Код администратора'],
  'adm.login': ['Kirish', 'Войти'],
  'adm.dash': ["◈ Umumiy ko'rinish", '◈ Обзор'],
  'adm.masters': ['✂ Ustalar', '✂ Мастера'],
  'adm.clients': ['♡ Mijozlar', '♡ Клиенты'],
  'adm.bookings': ['📅 Band qilishlar', '📅 Записи'],
  'adm.care': ['▶ Parvarish videolari', '▶ Видео по уходу'],
  'adm.back': ['← Ilovaga qaytish', '← Вернуться в приложение'],
  'adm.dashTitle': ["Umumiy ko'rinish", 'Обзор'],
  'adm.refresh': ['↻ Yangilash', '↻ Обновить'],
  'adm.chart': ["So'nggi 14 kun — xabarlar", 'Последние 14 дней — сообщения'],
  'adm.chartAria': ['Kunlik xabarlar grafigi', 'График сообщений по дням'],
  'adm.bkStatus': ['Band qilishlar holati', 'Статус записей'],
  'adm.mastersTitle': ['Ustalar', 'Мастера'],
  'adm.addMaster': ["+ Usta qo'shish", '+ Добавить мастера'],
  'adm.clientsTitle': ['Mijozlar', 'Клиенты'],
  'adm.bookingsTitle': ['Band qilishlar', 'Записи'],
  'adm.all': ['Hammasi', 'Все'],
  'adm.st.pending': ['Kutilmoqda', 'Ожидает'],
  'adm.st.accepted': ['Tasdiqlangan', 'Подтверждена'],
  'adm.st.declined': ['Rad etilgan', 'Отклонена'],
  'adm.careTitle': ['Parvarish videolari', 'Видео по уходу'],
  'adm.sync': ['⟳ YouTube bilan sinxronlash', '⟳ Синхронизировать с YouTube'],
  'adm.syncing': ['⟳ Sinxronlanmoqda…', '⟳ Синхронизация…'],
  'adm.addVideo': ["Videoni qo'lda qo'shish", 'Добавить видео вручную'],
  'adm.videoUrl': ['YouTube havolasi', 'Ссылка на YouTube'],
  'adm.topic': ['Mavzu', 'Тема'],
  'adm.videoTitle': ["Sarlavha (API kaliti bo'lmasa)", 'Название (если нет API-ключа)'],
  'adm.add': ["Qo'shish", 'Добавить'],
  'adm.masterAdd': ["Usta qo'shish", 'Добавить мастера'],
  'adm.masterEdit': ['Ustani tahrirlash', 'Редактировать мастера'],
  'adm.fullName': ['Ism familiya', 'Имя и фамилия'],
  'adm.phoneHint': ['Telefon (usta shu raqam bilan kiradi)', 'Телефон (мастер входит по этому номеру)'],
  'adm.spec': ['Mutaxassislik', 'Специализация'],
  'adm.specPh': ['Kolorist · balayage', 'Колорист · балаяж'],
  'adm.bio': ['Qisqacha', 'Кратко о себе'],
  'adm.rating': ['Reyting (0–5)', 'Рейтинг (0–5)'],
  'adm.save': ['Saqlash', 'Сохранить'],
  'adm.saved': ['Saqlandi', 'Сохранено'],
  'adm.sure': ['Ishonchingiz komilmi?', 'Вы уверены?'],
  'adm.cancel': ['Bekor qilish', 'Отмена'],
  'adm.delete': ["O'chirish", 'Удалить'],
  'adm.deleted': ["O'chirildi", 'Удалено'],
  'adm.edit': ['Tahrirlash', 'Редактировать'],
  'adm.deleteUser': ["{name} va uning barcha suhbatlari butunlay o'chiriladi.", '{name} и все его/её чаты будут удалены безвозвратно.'],
  'adm.noAccess': ["Ruxsat yo'q", 'Нет доступа'],
  'adm.kpi.clients': ['Mijozlar', 'Клиенты'],
  'adm.kpi.online': ['{n} kishi hozir onlayn', 'Сейчас онлайн: {n}'],
  'adm.kpi.masters': ['Ustalar', 'Мастера'],
  'adm.kpi.convs': ['Suhbatlar', 'Чаты'],
  'adm.kpi.msgs': ['Xabarlar (24 soat)', 'Сообщения (24 ч)'],
  'adm.kpi.total': ['jami {n}', 'всего {n}'],
  'adm.kpi.looks': ['Yuborilgan obrazlar', 'Отправлено образов'],
  'adm.kpi.looksSub': ["ko'zgudan chatga", 'из зеркала в чат'],
  'adm.kpi.bookings': ['Tasdiqlangan band qilishlar', 'Подтверждённые записи'],
  'adm.noMessages': ["Hali xabarlar yo'q", 'Сообщений пока нет'],
  'adm.msgsDay': ['{d}: {n} ta xabar', '{d}: сообщений — {n}'],
  'adm.revenue': ['Tasdiqlangan tushum', 'Подтверждённая выручка'],
  'adm.col.master': ['Usta', 'Мастер'],
  'adm.col.spec': ['Mutaxassislik', 'Специализация'],
  'adm.col.phone': ['Telefon', 'Телефон'],
  'adm.col.rating': ['Reyting', 'Рейтинг'],
  'adm.col.convs': ['Suhbatlar', 'Чаты'],
  'adm.col.added': ["Qo'shilgan", 'Добавлен'],
  'adm.col.client': ['Mijoz', 'Клиент'],
  'adm.col.registered': ["Ro'yxatdan o'tgan", 'Регистрация'],
  'adm.col.when': ['Sana va vaqt', 'Дата и время'],
  'adm.col.service': ['Xizmat', 'Услуга'],
  'adm.col.price': ['Narx', 'Цена'],
  'adm.col.deposit': ["Oldindan to'lov", 'Предоплата'],
  'adm.col.status': ['Holat', 'Статус'],
  'adm.noMasters': ["Ustalar yo'q", 'Мастеров нет'],
  'adm.noClients': ["Hali mijozlar yo'q", 'Клиентов пока нет'],
  'adm.noBookings': ["Band qilishlar yo'q", 'Записей нет'],
  'adm.ytOn': ["✓ YouTube API ulangan. Sinxronlash har bir mavzu bo'yicha eng ko'p ko'rilgan videolarni olib, ularni \"foydalilik\" (layk/ko'rish nisbati) bo'yicha saralaydi.", '✓ YouTube API подключён. Синхронизация берёт самые просматриваемые видео по каждой теме и сортирует их по «полезности» (доля лайков от просмотров).'],
  'adm.ytOff': ["YouTube API kaliti o'rnatilmagan (YOUTUBE_API_KEY). Videolarni hozircha qo'lda qo'shishingiz mumkin. Kalitni qanday olish README faylida yozilgan.", 'Ключ YouTube API не задан (YOUTUBE_API_KEY). Пока видео можно добавлять вручную. Как получить ключ — в файле README.'],
  'adm.noVideos': ["Videolar yo'q", 'Видео нет'],
  'adm.unpin': ['Tavsiyadan olish', 'Убрать из рекомендаций'],
  'adm.pin': ['Tavsiya qilish (yuqoriga)', 'Рекомендовать (наверх)'],
  'adm.src.api': ['API', 'API'],
  'adm.src.manual': ["QO'LDA", 'ВРУЧНУЮ'],
  'adm.addedStats': ["Qo'shildi (statistika YouTube'dan olindi)", 'Добавлено (статистика получена из YouTube)'],
  'adm.added': ["Qo'shildi", 'Добавлено'],
  'topic.thick': ['Soch qalinlashtirish', 'Густота волос'],
  'topic.growth': ["Soch o'sishi", 'Рост волос'],
  'topic.lashes': ['Kiprik va qosh', 'Ресницы и брови'],
  'topic.masks': ['Uy maskalari', 'Домашние маски'],

  // ---------------------------------------------------------------- chat: kirish
  'login.eyebrow': ['Usta va mijoz uchun', 'Для мастера и клиента'],
  'login.title': ["Ustangiz bilan<br /><em>to'g'ridan-to'g'ri</em>", 'С вашим мастером<br /><em>напрямую</em>'],
  'login.lead': ['Obrazingizni yuboring, savol bering, vaqt va narxni shu yerda kelishib oling.', 'Отправьте образ, задайте вопрос, договоритесь о времени и цене прямо здесь.'],
  'role.aria': ['Rol', 'Роль'],
  'role.client': ['Men mijozman', 'Я клиент'],
  'role.master': ['Men ustaman', 'Я мастер'],
  'field.name': ['Ismingiz', 'Ваше имя'],
  'field.name.ph': ['Masalan, Aziza', 'Например, Азиза'],
  'field.phone': ['Telefon', 'Телефон'],
  'field.spec': ['Mutaxassislik', 'Специализация'],
  'field.spec.ph': ['Kolorist, brow-master, nail-art…', 'Колорист, бровист, нейл-арт…'],
  consent: ["Telefon raqamim va yozishmalarim xizmat ko'rsatish uchun saqlanishiga roziman. <a href=\"/privacy.html\" target=\"_blank\" rel=\"noopener\">Maxfiylik siyosati</a>", 'Я согласен(на) на хранение моего номера и переписки для оказания услуги. <a href="/privacy.html" target="_blank" rel="noopener">Политика конфиденциальности</a>'],
  'login.tg': ['Telegram orqali kirish', 'Войти через Telegram'],
  'login.tg.small': ['bepul · tez', 'бесплатно · быстро'],
  'login.sms': ['SMS kod olish', 'Получить SMS-код'],
  'demo.hint': ["Ustalar salon administratori qo'shgan raqam bilan kiradi. Demo uchun: <b>+998900000001</b> (Dilnoza Karimova).", 'Мастера входят по номеру, добавленному администратором салона. Для демо: <b>+998900000001</b> (Дилноза Каримова).'],
  'code.sent': ['6 xonali kod yuborildi:', 'Код из 6 цифр отправлен на номер:'],
  'code.label': ['Tasdiqlash kodi', 'Код подтверждения'],
  'code.confirm': ['Tasdiqlash', 'Подтвердить'],
  'code.back': ["← Raqamni o'zgartirish", '← Изменить номер'],
  'code.resend': ['Qayta yuborish', 'Отправить снова'],
  'code.resendIn': ['Qayta yuborish ({n})', 'Отправить снова ({n})'],
  'code.dev': ['Demo rejim (SMS ulanmagan): kodingiz {code}', 'Демо-режим (SMS не подключены): ваш код {code}'],
  'tg.wait': ["<b>Telegram'da botni oching</b> va «📱 Raqamni ulashish» tugmasini bosing. Tasdiqlangach, shu yerda avtomatik kirasiz.", '<b>Откройте бота в Telegram</b> и нажмите «📱 Поделиться номером». После подтверждения вы войдёте здесь автоматически.'],
  'tg.open': ['Botni ochish', 'Открыть бота'],
  'tg.cancel': ['Bekor qilish', 'Отмена'],
  'err.name': ['Ismingizni kiriting', 'Введите ваше имя'],
  'err.phone': ["Telefon raqamini to'liq kiriting", 'Введите номер телефона полностью'],
  'err.consent': ['Davom etish uchun maxfiylik siyosatiga rozilik bering', 'Чтобы продолжить, дайте согласие с политикой конфиденциальности'],
  'err.login': ["Kirib bo'lmadi", 'Не удалось войти'],
  'err.session': ['Sessiya tugadi, qayta kiring', 'Сессия истекла, войдите снова'],
  'err.offline': ["Aloqa yo'q. Internetni tekshiring.", 'Нет соединения. Проверьте интернет.'],

  // ---------------------------------------------------------------- chat: ilova
  logout: ['Chiqish', 'Выйти'],
  'chat.newMaster': ['+ Usta tanlash', '+ Выбрать мастера'],
  'chat.notify': ['🔔 Yangi xabarlar haqida bildirishnoma olish', '🔔 Получать уведомления о новых сообщениях'],
  'chat.notifyOn': ['🔔 Bildirishnomalar yoqildi', '🔔 Уведомления включены'],
  'chat.notifyFail': ["Bildirishnomani yoqib bo'lmadi", 'Не удалось включить уведомления'],
  'chat.upcoming': ['📅 Yaqin yozilishlar', '📅 Ближайшие записи'],
  'chat.convsAria': ['Suhbatlar', 'Чаты'],
  'chat.search': ['Qidirish…', 'Поиск…'],
  'chat.searchAria': ['Suhbatlarni qidirish', 'Поиск по чатам'],
  'chat.deleteAccount': ["Hisobni o'chirish", 'Удалить аккаунт'],
  'chat.deleteConfirm': ["Hisobingiz, barcha suhbatlaringiz va yuborgan rasmlaringiz butunlay o'chiriladi. Davom etasizmi?", 'Ваш аккаунт, все переписки и отправленные фото будут удалены безвозвратно. Продолжить?'],
  'chat.deleted': ["Hisobingiz o'chirildi", 'Ваш аккаунт удалён'],
  'chat.emptyTitle': ['Suhbatni tanlang', 'Выберите чат'],
  'chat.emptyMaster': ["Mijozlar sizga yozganda suhbatlar shu yerda paydo bo'ladi.", 'Когда клиенты напишут вам, чаты появятся здесь.'],
  'chat.emptyClient': ['Chap tomondan suhbatni tanlang yoki "Usta tanlash" tugmasini bosing.', 'Выберите чат слева или нажмите «Выбрать мастера».'],
  'chat.noConvClient': ["Hali suhbat yo'q. Ustani tanlang va obrazingizni yuboring.", 'Чатов пока нет. Выберите мастера и отправьте свой образ.'],
  'chat.noConvMaster': ["Hali xabarlar yo'q.", 'Сообщений пока нет.'],
  'chat.back': ['Orqaga', 'Назад'],
  'chat.bookingBtn': ['📅 Band qilish taklifi', '📅 Предложить запись'],
  'chat.typing': ['yozmoqda', 'печатает'],
  'chat.attach': ['Rasm biriktirish', 'Прикрепить фото'],
  'chat.sendLook': ["Ko'zgudagi obrazni yuborish", 'Отправить образ из зеркала'],
  'chat.msgPh': ['Xabar yozing…', 'Напишите сообщение…'],
  'chat.msgAria': ['Xabar', 'Сообщение'],
  'chat.send': ['Yuborish', 'Отправить'],
  'chat.roleMaster': ['Usta · {spec}', 'Мастер · {spec}'],
  'chat.specDefault': ["go'zallik mutaxassisi", 'бьюти-специалист'],
  'chat.roleClient': ['Mijoz', 'Клиент'],
  'chat.masterDefault': ['Usta', 'Мастер'],
  'chat.online': ['onlayn', 'в сети'],
  'chat.connecting': ['Ulanmoqda…', 'Подключение…'],
  'chat.reconnecting': ['Aloqa uzildi. Qayta ulanmoqda…', 'Связь прервалась. Переподключение…'],
  'chat.started': ['Suhbat boshlandi', 'Чат начат'],
  'chat.newMessage': ['Yangi xabar', 'Новое сообщение'],
  'chat.prevImage': ['📷 Rasm', '📷 Фото'],
  'chat.prevLook': ['✦ Obraz kartasi', '✦ Карточка образа'],
  'chat.prevBooking': ['📅 Band qilish taklifi', '📅 Предложение записи'],
  'chat.firstClient': ['Ustaga obrazingizni yuboring — ✦ tugmasi', 'Отправьте мастеру свой образ — кнопка ✦'],
  'chat.firstMaster': ["Mijozga birinchi bo'lib yozing", 'Напишите клиенту первым'],
  'chat.older': ['↑ Eski xabarlar uchun yuqoriga aylantiring', '↑ Прокрутите вверх для старых сообщений'],
  'chat.sending': ['yuborilmoqda…', 'отправка…'],
  'chat.image': ['Rasm', 'Фото'],
  'chat.today': ['Bugun', 'Сегодня'],
  'chat.yesterday': ['Kecha', 'Вчера'],
  'chat.mastersTitle': ['Ustalar', 'Мастера'],
  'chat.mastersWho': ['Kim bilan suhbatlashmoqchisiz?', 'С кем хотите пообщаться?'],
  'chat.mastersLook': ['Obrazingizni qaysi ustaga yuboramiz?', 'Какому мастеру отправить образ?'],
  'chat.write': ['Yozish', 'Написать'],
  'chat.masterSpecDefault': ["Go'zallik ustasi", 'Бьюти-мастер'],
  'chat.needLogin': ['Avval chatga kiring', 'Сначала войдите в чат'],
  'chat.clientsOnly': ['Bu funksiya mijozlar uchun', 'Эта функция для клиентов'],
  'chat.needLook': ['Avval "Ko\'zgu" bo\'limida obraz yarating', 'Сначала создайте образ в разделе «Зеркало»'],
  'chat.bookingConfirmed': ['✓ Band qilish tasdiqlandi', '✓ Запись подтверждена'],

  // obraz va band qilish kartalari
  'look.card': ['Obraz kartasi', 'Карточка образа'],
  'look.myNew': ['Mening yangi obrazim', 'Мой новый образ'],
  'look.photo': ['Obraz surati', 'Фото образа'],
  'bk.card': ['Band qilish taklifi', 'Предложение записи'],
  'bk.service': ['Xizmat', 'Услуга'],
  'bk.date': ['Sana', 'Дата'],
  'bk.time': ['Vaqt', 'Время'],
  'bk.duration': ['Davomiylik', 'Длительность'],
  'bk.durationMin': ['{n} daqiqa', '{n} мин'],
  'bk.price': ['Narx', 'Цена'],
  'bk.negotiable': ['Kelishiladi', 'Договорная'],
  'bk.pending': ['Javob kutilmoqda', 'Ожидает ответа'],
  'bk.accepted': ['✓ Tasdiqlandi', '✓ Подтверждено'],
  'bk.declined': ['Rad etildi', 'Отклонено'],
  'bk.paid': ["✓ Oldindan to'langan: {sum} ({provider})", '✓ Предоплата внесена: {sum} ({provider})'],
  'bk.payPrompt': ['Vaqtni band qilish uchun oldindan {pct}%: {sum}', 'Предоплата {pct}% для брони времени: {sum}'],
  'bk.payWait': ["Mijoz oldindan {sum} to'lashi kutilmoqda", 'Ожидается предоплата клиента: {sum}'],
  'bk.accept': ['Tasdiqlash', 'Подтвердить'],
  'bk.other': ['Boshqa vaqt', 'Другое время'],
  'bk.otherMsg': ['Boshqa vaqt mumkinmi? ', 'Можно другое время? '],
  'bk.dialogTitle': ['Band qilish taklifi', 'Предложение записи'],
  'bk.servicePh': ['Balayage + soch turmagi', 'Балаяж + укладка'],
  'bk.durationField': ['Davomiyligi (daq.)', 'Длительность (мин)'],
  'bk.priceField': ["Narx (so'm)", 'Цена (сум)'],
  'bk.send': ['Taklif yuborish', 'Отправить предложение'],
  'bk.required': ['Xizmat, sana va vaqtni kiriting', 'Укажите услугу, дату и время'],
  'bk.pendingShort': ['Javob kutilmoqda', 'Ждёт ответа'],
  'bk.paidShort': ["✓ Oldindan to'langan", '✓ Предоплачено'],

  // tezkor javoblar
  'quick.c1': ['Salom! Shu obraz menga mos keladimi?', 'Здравствуйте! Мне подойдёт этот образ?'],
  'quick.c2': ["Narxi qancha bo'ladi?", 'Сколько это будет стоить?'],
  'quick.c3': ["Qachon bo'shsiz?", 'Когда вы свободны?'],
  'quick.c4': ['Rahmat! 🌸', 'Спасибо! 🌸'],
  'quick.m1': ['Assalomu alaykum! Albatta yordam beraman', 'Здравствуйте! Конечно, помогу'],
  'quick.m2': ["Hozirgi sochingizni kunduzgi yorug'likda suratga oling", 'Сфотографируйте ваши волосы при дневном свете'],
  'quick.m3': ['Bu rang uchun avval blondlash kerak', 'Для этого цвета сначала нужно осветление'],
  'quick.m4': ['Sizni kutaman! 🌸', 'Жду вас! 🌸'],

  // look kartasi qatorlari
  'item.hair': ['Soch', 'Волосы'],
  'item.brow': ['Qosh', 'Брови'],
  'item.lip': ['Lab', 'Губы'],
  'item.nails': ['Tirnoq', 'Ногти'],
  'item.henna': ['Xina', 'Хна'],
};

// Rang va dizayn nomlari: o'zbekcha nom -> ruscha (ma'lumot fayllarini o'zgartirmasdan)
export const NAMES_RU = {
  "Ko'mir qora": 'Угольно-чёрный', 'Achchiq shokolad': 'Горький шоколад', Kashtan: 'Каштан', Mis: 'Медный',
  'Asal blond': 'Медовый блонд', Shampan: 'Шампань', Platina: 'Платина', 'Kul blond': 'Пепельный блонд',
  Anor: 'Гранат', 'Atirgul oltin': 'Розовое золото', Lavanda: 'Лаванда', 'Tungi moviy': 'Полночный синий',
  Nude: 'Нюд', 'Choy atirgul': 'Чайная роза', 'Klassik qizil': 'Классический красный', Marjon: 'Коралл',
  Gilos: 'Вишня', "O'rik": 'Абрикос', "Olxo'ri": 'Слива', Terrakota: 'Терракота',
  Grafit: 'Графит', 'Qora qahva': 'Чёрный кофе', Taupe: 'Тауп', 'Kul jigarrang': 'Пепельно-коричневый', Asal: 'Медовый',
  'Sut-pushti': 'Молочно-розовый', 'Baleriná': 'Балерина', 'Changli atirgul': 'Пыльная роза', Bordo: 'Бордо',
  Lilak: 'Сиреневый', Shalfey: 'Шалфей', 'Moviy tun': 'Ночной синий', 'Qora lak': 'Чёрный лак', 'Sut oq': 'Молочно-белый', Tilla: 'Золото',
  'Yangi xina': 'Свежая хна', 'Yetilgan xina': 'Зрелая хна', 'Qora xina': 'Чёрная хна', 'Oq xina': 'Белая хна',
  Mono: 'Моно', Fransuzcha: 'Френч', Ombre: 'Омбре', Xrom: 'Хром', "Mushuk ko'zi": 'Кошачий глаз', Uchqun: 'Блёстки',
  Marmar: 'Мрамор', 'Oy-lunula': 'Лунный', 'Tilla varaq': 'Золотая фольга',
  Badam: 'Миндаль', Oval: 'Овал', Kvadrat: 'Квадрат', Ballerina: 'Балерина', Stiletto: 'Стилет',
  Klassik: 'Классика', Minimal: 'Минимал', Gulpech: 'Цветочная лоза',
  'Maxsus rang': 'Свой цвет', 'Ilhom rangi': 'Цвет вдохновения', 'Libosga mos ton': 'Оттенок под одежду', Aksent: 'Акцент',
  Pastel: 'Пастель', Fashion: 'Фэшн',
};

let current = detect();
const listeners = new Set();

function detect() {
  try {
    const saved = localStorage.getItem(KEY);
    if (LANGS.includes(saved)) return saved;
  } catch {}
  const nav = (navigator.languages?.[0] || navigator.language || 'uz').toLowerCase();
  return nav.startsWith('ru') ? 'ru' : 'uz';
}

export const getLang = () => current;

/** Tarjima: t('kalit', { name: 'Aziza' }) */
export function t(key, vars) {
  const pair = DICT[key];
  let s = pair ? pair[current === 'ru' ? 1 : 0] : key;
  if (!pair) console.warn('i18n: kalit yo\'q —', key);
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, String(v));
  return s;
}

/** Rang/dizayn nomi tarjimasi (o'zbekcha nom kalit sifatida) */
export const tn = (name) => (current === 'ru' ? NAMES_RU[name] ?? name : name);

/** Sahifadagi barcha data-i18n* atributlarini qo'llash */
export function applyI18n(root = globalThis.document) {
  if (!root) return; // brauzerdan tashqarida (testlar) — DOM yo'q
  root.querySelectorAll('[data-i18n]').forEach((el) => { el.textContent = t(el.dataset.i18n); });
  root.querySelectorAll('[data-i18n-html]').forEach((el) => { el.innerHTML = t(el.dataset.i18nHtml); });
  root.querySelectorAll('[data-i18n-ph]').forEach((el) => { el.placeholder = t(el.dataset.i18nPh); });
  root.querySelectorAll('[data-i18n-title]').forEach((el) => { el.title = t(el.dataset.i18nTitle); });
  root.querySelectorAll('[data-i18n-aria]').forEach((el) => { el.setAttribute('aria-label', t(el.dataset.i18nAria)); });
  root.querySelectorAll('[data-i18n-alt]').forEach((el) => { el.alt = t(el.dataset.i18nAlt); });
  document.documentElement.lang = current;
  const titleKey = document.documentElement.dataset.titleKey;
  if (titleKey) document.title = t(titleKey);
  const desc = document.querySelector('meta[name="description"]');
  if (desc && DICT['meta.desc'] && titleKey === 'meta.title') desc.content = t('meta.desc');
  document.querySelectorAll('.lang-switch button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.lang === current)));
}

export function setLang(lang) {
  if (!LANGS.includes(lang) || lang === current) return;
  current = lang;
  try { localStorage.setItem(KEY, lang); } catch {}
  applyI18n();
  listeners.forEach((fn) => { try { fn(lang); } catch (e) { console.error(e); } });
}

/** Til almashganda dinamik qismlarni qayta chizish uchun */
export const onLangChange = (fn) => listeners.add(fn);

/** UZ | RU tugmalarini ulash */
export function mountLangSwitch(el) {
  if (!el) return;
  el.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-lang]');
    if (b) setLang(b.dataset.lang);
  });
}
