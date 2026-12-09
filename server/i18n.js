// Server xabarlarining ruscha tarjimasi. Kalit — aniq o'zbekcha matn (kod ichida o'zbekcha qoladi),
// mijoz "x-lang: ru" sarlavhasini yuborsa, javobdagi xato matni tarjima qilinadi.
const RU = {
  'Davom etish uchun maxfiylik siyosatiga rozilik bering.': 'Чтобы продолжить, дайте согласие с политикой конфиденциальности.',
  "Bu raqam ustalar ro'yxatida yo'q. Salon administratoriga murojaat qiling.": 'Этого номера нет в списке мастеров. Обратитесь к администратору салона.',
  "Telefon raqamini +998 XX XXX XX XX ko'rinishida kiriting": 'Введите номер в формате +998 XX XXX XX XX',
  'SMS xizmati sozlanmagan. Telegram orqali kiring.': 'SMS-сервис не подключён. Войдите через Telegram.',
  "Juda ko'p so'rov. Birozdan keyin urinib ko'ring.": 'Слишком много запросов. Попробуйте чуть позже.',
  "Kodni qayta so'rash uchun 1 daqiqa kuting": 'Подождите 1 минуту, чтобы запросить код снова',
  "SMS yuborib bo'lmadi. Telegram orqali kirib ko'ring.": 'Не удалось отправить SMS. Попробуйте войти через Telegram.',
  "Kod eskirgan. Yangi kod so'rang.": 'Код устарел. Запросите новый.',
  "Urinishlar tugadi. Yangi kod so'rang.": 'Попытки закончились. Запросите новый код.',
  'Telegram bot sozlanmagan': 'Telegram-бот не настроен',
  "Juda ko'p so'rov": 'Слишком много запросов',
  "Havola eskirgan. Qaytadan urinib ko'ring.": 'Ссылка устарела. Попробуйте ещё раз.',
  "Juda ko'p urinish. 15 daqiqadan keyin qayta urinib ko'ring.": 'Слишком много попыток. Попробуйте через 15 минут.',
  "Kod noto'g'ri": 'Неверный код',
  "Admin hisobini o'chirib bo'lmaydi": 'Аккаунт администратора удалить нельзя',
  "Bu to'lov tizimi hali ulanmagan": 'Эта платёжная система ещё не подключена',
  'Band qilish topilmadi': 'Запись не найдена',
  'Avval band qilishni tasdiqlang': 'Сначала подтвердите запись',
  "Narx ko'rsatilmagan": 'Цена не указана',
  "Allaqachon to'langan": 'Уже оплачено',
  'Faqat mijoz yangi suhbat ochadi': 'Новый чат может начать только клиент',
  'Usta topilmadi': 'Мастер не найден',
  "Oldindan to'langan yozilishni salon administratori orqali bekor qiling.": 'Оплаченную запись отменяйте через администратора салона.',
  "Juda ko'p rasm yuklandi. Birozdan keyin urinib ko'ring.": 'Загружено слишком много фото. Попробуйте чуть позже.',
  'Faqat PNG, JPEG yoki WEBP rasm': 'Только изображения PNG, JPEG или WEBP',
  'Fayl juda katta (6 MB gacha)': 'Файл слишком большой (до 6 МБ)',
  'Ism va telefon kerak': 'Нужны имя и телефон',
  "YouTube havolasi noto'g'ri": 'Неверная ссылка на YouTube',
  'Mavzuni tanlang': 'Выберите тему',
  "YOUTUBE_API_KEY o'rnatilmagan. README dagi yo'riqnomaga qarang.": 'YOUTUBE_API_KEY не задан. См. инструкцию в README.',
  'Juda tez yozyapsiz, biroz kuting': 'Вы пишете слишком быстро, подождите немного',
  'Bu raqamli usta allaqachon bor': 'Мастер с таким номером уже есть',
  "Xatolik yuz berdi. Qayta urinib ko'ring.": 'Произошла ошибка. Попробуйте ещё раз.',
  "O'tib ketgan sanaga yozib bo'lmaydi.": 'Нельзя записать на прошедшую дату.',
  'Bu vaqtda sizda boshqa tasdiqlangan yozilish bor.': 'На это время у вас уже есть подтверждённая запись.',
  "Afsuski, bu vaqt band bo'lib qoldi. Ustadan boshqa vaqt so'rang.": 'К сожалению, это время уже занято. Попросите мастера предложить другое.',
  'Faqat mijoz navbatga yoziladi': 'Записаться может только клиент',
  "Sana yoki vaqt noto'g'ri": 'Неверная дата или время',
  'Xizmatni tanlang': 'Выберите услугу',
  "Bu vaqt allaqachon o'tib ketgan": 'Это время уже прошло',
  'Juda uzoq sana (60 kungacha)': 'Слишком далёкая дата (до 60 дней)',
  "Bu vaqt ish vaqtiga to'g'ri kelmaydi": 'Это время вне рабочих часов',
  'Bu vaqt band': 'Это время занято',
  "Faqat usta ish qo'sha oladi": 'Добавлять работы может только мастер',
  "Bo'lim yoki fason noto'g'ri": 'Неверный раздел или стиль',
  'Rasm topilmadi': 'Фото не найдено',
  "Portfolio to'ldi (60 ta ishgacha)": 'Портфолио заполнено (до 60 работ)',
  "Ruxsat yo'q": 'Нет доступа',
};
const PATTERNS = [
  [/^Kod noto'g'ri\. Yana (\d+) ta urinish qoldi\.$/, (m) => `Неверный код. Осталось попыток: ${m[1]}.`],
];

export function tr(msg, lang) {
  if (lang !== 'ru' || typeof msg !== 'string') return msg;
  if (RU[msg]) return RU[msg];
  for (const [re, fn] of PATTERNS) { const m = msg.match(re); if (m) return fn(m); }
  return msg;
}
export const RU_KEYS = Object.keys(RU);
export const langOf = (req) => (String(req.headers['x-lang'] ?? '').toLowerCase().startsWith('ru') ? 'ru' : 'uz');

// Bildirishnoma va Telegram matnlari
export const NOTE = {
  uz: { image: '📷 Rasm', look: '✦ Obraz kartasi', booking: '📅 Band qilish taklifi', paid: (sum) => `✅ Oldindan to'lov qabul qilindi: ${sum} so'm`, client: 'Mijoz',
    appointment: (d, t, s) => `📅 Yangi navbat: ${d}, soat ${t} — ${s}`, cancelled: (d, t) => `❌ Navbat bekor qilindi: ${d}, soat ${t}` },
  ru: { image: '📷 Фото', look: '✦ Карточка образа', booking: '📅 Предложение записи', paid: (sum) => `✅ Предоплата получена: ${sum} сум`, client: 'Клиент',
    appointment: (d, t, s) => `📅 Новая запись: ${d}, в ${t} — ${s}`, cancelled: (d, t) => `❌ Запись отменена: ${d}, в ${t}` },
};
