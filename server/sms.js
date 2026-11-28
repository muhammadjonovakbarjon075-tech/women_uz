// SMS yuborish — Eskiz.uz (O'zbekistondagi eng ommabop SMS-shlyuz).
// Sozlash: ESKIZ_EMAIL, ESKIZ_PASSWORD, ESKIZ_FROM (standart "4546").
// Eslatma: Eskiz SMS matnini oldindan moderatsiyadan o'tkazadi — kabinetda
// "MIRRA: tasdiqlash kodingiz {code}" shablonini tasdiqlating.
//
// Kalitlar bo'lmasa (dev rejimi) kod server konsoliga chiqariladi.

const API = 'https://notify.eskiz.uz/api';
let token = null;

export const smsConfigured = () => Boolean(process.env.ESKIZ_EMAIL && process.env.ESKIZ_PASSWORD);

async function login() {
  const form = new FormData();
  form.set('email', process.env.ESKIZ_EMAIL);
  form.set('password', process.env.ESKIZ_PASSWORD);
  const res = await fetch(`${API}/auth/login`, { method: 'POST', body: form });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data?.data?.token) throw new Error(`Eskiz login: ${res.status}`);
  token = data.data.token;
}

/** @param {string} phone "+998901234567" */
export async function sendSms(phone, text) {
  if (!smsConfigured()) {
    console.log(`📱 [DEV SMS] ${phone}: ${text}`);
    return { dev: true };
  }
  if (!token) await login();
  const send = async () => {
    const form = new FormData();
    form.set('mobile_phone', phone.replace(/\D/g, ''));
    form.set('message', text);
    form.set('from', process.env.ESKIZ_FROM || '4546');
    return fetch(`${API}/message/sms/send`, { method: 'POST', body: form, headers: { authorization: `Bearer ${token}` } });
  };
  let res = await send();
  if (res.status === 401) { await login(); res = await send(); } // token muddati tugagan
  if (!res.ok) throw new Error(`Eskiz send: ${res.status} ${await res.text().catch(() => '')}`);
  return { dev: false };
}
