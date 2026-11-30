// Telegram bot — BEPUL: raqamni tasdiqlash (SMS o'rniga) va bildirishnomalar.
// Sozlash: @BotFather da bot yarating -> TELEGRAM_BOT_TOKEN va TELEGRAM_BOT_USERNAME.
// Webhook shart emas: long polling ishlatiladi (oddiy VPS yoki bepul hostingda ham ishlaydi).
//
// Kirish oqimi:
//  1) Sayt /api/auth/telegram/start -> bir martalik "nonce" va t.me/<bot>?start=<nonce> havolasi
//  2) Foydalanuvchi botda /start bosadi -> bot "📱 Raqamni ulashish" tugmasini ko'rsatadi
//  3) Telegram kontaktni yuboradi. contact.user_id === from.id bo'lsa, raqam haqiqatan shu odamniki
//  4) Sayt /api/auth/telegram/poll orqali tasdiqlanganini ko'radi va sessiya ochadi

// TELEGRAM_API_BASE — faqat testlar uchun (soxta Telegram serveri). Productionda o'rnatilmaydi.
const API = (m) => `${process.env.TELEGRAM_API_BASE || 'https://api.telegram.org'}/bot${process.env.TELEGRAM_BOT_TOKEN}/${m}`;

export const telegramConfigured = () => Boolean(process.env.TELEGRAM_BOT_TOKEN && process.env.TELEGRAM_BOT_USERNAME);
export const botUsername = () => process.env.TELEGRAM_BOT_USERNAME?.replace(/^@/, '');

async function call(method, body) {
  const res = await fetch(API(method), {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(method === 'getUpdates' ? 40_000 : 10_000),
  });
  const data = await res.json().catch(() => ({}));
  if (!data.ok) throw new Error(`telegram ${method}: ${data.description ?? res.status}`);
  return data.result;
}

export const tgSend = (chatId, text, extra = {}) =>
  call('sendMessage', { chat_id: chatId, text, parse_mode: 'HTML', ...extra }).catch((e) => console.warn(e.message));

const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
export { esc as tgEscape };

// Bot matnlari: foydalanuvchining Telegram tiliga qarab (language_code)
const TXT = {
  uz: {
    welcome: '🌸 <b>MIRRA</b>ga xush kelibsiz!\n\nKirishni tasdiqlash uchun pastdagi tugma orqali telefon raqamingizni ulashing.',
    share: '📱 Raqamni ulashish',
    info: (url) => `🌸 Bu <b>MIRRA</b> boti. Kirish uchun saytdagi «Telegram orqali kirish» tugmasini bosing:\n${url}/#chat`,
    own: '⚠️ Iltimos, tugma orqali <b>o\'z</b> raqamingizni ulashing.',
    expired: 'Kirish havolasi eskirgan. Saytda «Telegram orqali kirish» tugmasini qayta bosing.',
    ok: '✅ Raqam tasdiqlandi! Saytga qayting — siz avtomatik kirasiz.\n\nYangi xabarlar haqida shu yerda xabar beraman.',
    notMaster: "⚠️ Bu raqam ustalar ro'yxatida yo'q. Salon administratoriga murojaat qiling yoki saytda «Men mijozman»ni tanlang.",
  },
  ru: {
    welcome: '🌸 Добро пожаловать в <b>MIRRA</b>!\n\nЧтобы подтвердить вход, поделитесь номером телефона кнопкой ниже.',
    share: '📱 Поделиться номером',
    info: (url) => `🌸 Это бот <b>MIRRA</b>. Чтобы войти, нажмите «Войти через Telegram» на сайте:\n${url}/#chat`,
    own: '⚠️ Пожалуйста, поделитесь <b>своим</b> номером через кнопку.',
    expired: 'Ссылка для входа устарела. Нажмите «Войти через Telegram» на сайте ещё раз.',
    ok: '✅ Номер подтверждён! Вернитесь на сайт — вход выполнится автоматически.\n\nЗдесь я буду сообщать о новых сообщениях.',
    notMaster: '⚠️ Этого номера нет в списке мастеров. Обратитесь к администратору салона или выберите на сайте «Я клиент».',
  },
};

/** @param {{ db: any, normPhone: (s:string)=>string, publicUrl: string }} deps */
export function startBot({ db, normPhone, publicUrl }) {
  if (!telegramConfigured()) return;
  let offset = 0;
  let stopped = false;

  async function handle(u) {
    const m = u.message;
    if (!m?.chat) return;
    const chatId = m.chat.id;
    const T = String(m.from?.language_code ?? '').startsWith('ru') ? TXT.ru : TXT.uz;

    if (typeof m.text === 'string' && m.text.startsWith('/start')) {
      const nonce = m.text.split(' ')[1]?.trim();
      if (nonce && db.nonceGet(nonce)) {
        db.nonceBindChat(nonce, chatId);
        await tgSend(chatId, T.welcome, {
          reply_markup: { keyboard: [[{ text: T.share, request_contact: true }]], resize_keyboard: true, one_time_keyboard: true },
        });
      } else {
        await tgSend(chatId, T.info(publicUrl));
      }
      return;
    }

    if (m.contact) {
      // Faqat o'z raqamini ulashganini qabul qilamiz (boshqa odamning kontaktini emas)
      if (m.contact.user_id !== m.from?.id) {
        await tgSend(chatId, T.own);
        return;
      }
      const pending = db.nonceByChat(chatId);
      if (!pending) {
        await tgSend(chatId, T.expired, { reply_markup: { remove_keyboard: true } });
        return;
      }
      const phone = normPhone(m.contact.phone_number);
      db.nonceVerify(pending.nonce, phone);
      // Usta sifatida kirmoqchi, lekin raqam ro'yxatda yo'q — darhol aniq sababini aytamiz
      if (pending.role === 'master' && !db.masterExists(phone)) {
        await tgSend(chatId, T.notMaster, { reply_markup: { remove_keyboard: true } });
        return;
      }
      await tgSend(chatId, T.ok, {
        reply_markup: { remove_keyboard: true },
      });
    }
  }

  (async function loop() {
    while (!stopped) {
      try {
        const updates = await call('getUpdates', { offset, timeout: 30, allowed_updates: ['message'] });
        for (const u of updates) {
          offset = u.update_id + 1;
          await handle(u).catch((e) => console.warn('bot:', e.message));
        }
      } catch (e) {
        console.warn('Telegram polling:', e.message);
        await new Promise((r) => setTimeout(r, 5000));
      }
    }
  })();
  console.log(`🤖 Telegram bot ishga tushdi: @${botUsername()}`);
  return () => { stopped = true; };
}
