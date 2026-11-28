// Web Push: ilova yopiq bo'lsa ham usta/mijoz yangi xabar haqida bildirishnoma oladi.
// VAPID kalitlari: VAPID_PUBLIC_KEY + VAPID_PRIVATE_KEY muhit o'zgaruvchilari,
// bo'lmasa birinchi ishga tushishda yaratilib server/vapid.json ga saqlanadi.
import webpush from 'web-push';
import { readFileSync, writeFileSync, existsSync } from 'node:fs';

export function initPush(file, contact = 'mailto:admin@example.com') {
  let keys;
  if (process.env.VAPID_PUBLIC_KEY && process.env.VAPID_PRIVATE_KEY) {
    keys = { publicKey: process.env.VAPID_PUBLIC_KEY, privateKey: process.env.VAPID_PRIVATE_KEY };
  } else if (existsSync(file)) {
    keys = JSON.parse(readFileSync(file, 'utf8'));
  } else {
    keys = webpush.generateVAPIDKeys();
    writeFileSync(file, JSON.stringify(keys), { mode: 0o600 });
  }
  webpush.setVapidDetails(process.env.VAPID_CONTACT || contact, keys.publicKey, keys.privateKey);
  return keys.publicKey;
}

/**
 * @returns {Promise<'ok'|'gone'|'error'>} 'gone' — obuna bekor qilingan, bazadan o'chirish kerak
 */
export async function sendPush(sub, payload) {
  try {
    await webpush.sendNotification(sub, JSON.stringify(payload), { TTL: 60 * 60 * 24, urgency: 'high' });
    return 'ok';
  } catch (e) {
    if (e.statusCode === 404 || e.statusCode === 410) return 'gone';
    console.warn('push xatosi:', e.statusCode ?? e.message);
    return 'error';
  }
}
