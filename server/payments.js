// Oldindan to'lov (zaklad): Payme Merchant API va Click SHOP API.
// Mijoz band qilishni tasdiqlagach, xizmat narxining DEPOSIT_PERCENT foizini (standart 30%) oldindan to'laydi.
//
// Payme: PAYME_MERCHANT_ID, PAYME_KEY (kabinetdagi kalit), PAYME_TEST=1 — test muhit.
//   Kabinetda "endpoint URL": https://SIZNING-DOMEN/api/payments/payme
// Click: CLICK_SERVICE_ID, CLICK_MERCHANT_ID, CLICK_SECRET_KEY.
//   Kabinetda Prepare URL: https://SIZNING-DOMEN/api/payments/click/prepare
//            Complete URL: https://SIZNING-DOMEN/api/payments/click/complete
import { createHash, timingSafeEqual } from 'node:crypto';

const PAYME_TIMEOUT = 12 * 60 * 60 * 1000; // Payme talabi: 12 soatda bajarilmagan tranzaksiya bekor qilinadi

export const paymentConfig = () => ({
  payme: Boolean(process.env.PAYME_MERCHANT_ID && process.env.PAYME_KEY),
  click: Boolean(process.env.CLICK_SERVICE_ID && process.env.CLICK_MERCHANT_ID && process.env.CLICK_SECRET_KEY),
  depositPercent: Math.max(1, Math.min(100, Number(process.env.DEPOSIT_PERCENT) || 30)),
});

export const depositAmount = (price) => Math.round((price * paymentConfig().depositPercent) / 100 / 100) * 100; // 100 so'mgacha yaxlitlash

export function paymentUrl(provider, order, returnUrl) {
  if (provider === 'payme') {
    const host = process.env.PAYME_TEST === '1' ? 'https://test.paycom.uz' : 'https://checkout.paycom.uz';
    const params = `m=${process.env.PAYME_MERCHANT_ID};ac.order_id=${order.id};a=${order.amount * 100};c=${returnUrl}`;
    return `${host}/${Buffer.from(params).toString('base64')}`;
  }
  const u = new URL('https://my.click.uz/services/pay');
  u.searchParams.set('service_id', process.env.CLICK_SERVICE_ID);
  u.searchParams.set('merchant_id', process.env.CLICK_MERCHANT_ID);
  u.searchParams.set('amount', String(order.amount));
  u.searchParams.set('transaction_param', order.id);
  u.searchParams.set('return_url', returnUrl);
  return u.toString();
}

const msg = (uz, ru = uz, en = uz) => ({ uz, ru, en });
const safeEq = (a, b) => {
  const h = (x) => createHash('sha256').update(String(x)).digest();
  return timingSafeEqual(h(a), h(b));
};

// ===================================================================== PAYME
export function handlePayme({ db, onPaid }) {
  return (authHeader, body) => {
    const id = body?.id ?? null;
    const err = (code, message, data) => ({ error: { code, message, data }, id });
    const ok = (result) => ({ result, id });

    // Avtorizatsiya: "Basic base64(Paycom:KEY)"
    const expected = 'Basic ' + Buffer.from(`Paycom:${process.env.PAYME_KEY}`).toString('base64');
    if (!process.env.PAYME_KEY || !authHeader || !safeEq(authHeader, expected)) {
      return err(-32504, msg('Ruxsat yo\'q', 'Недостаточно привилегий', 'Insufficient privileges'));
    }
    const p = body?.params ?? {};

    const checkOrder = (account, amount) => {
      const order = db.order(String(account?.order_id ?? ''));
      if (!order) return { e: err(-31050, msg('Buyurtma topilmadi', 'Заказ не найден', 'Order not found'), 'order_id') };
      if (order.status !== 'created') return { e: err(-31051, msg('Buyurtma to\'lab bo\'lingan yoki bekor qilingan', 'Заказ уже оплачен или отменён', 'Order is not payable'), 'order_id') };
      if (Number(amount) !== order.amount * 100) return { e: err(-31001, msg('Noto\'g\'ri summa', 'Неверная сумма', 'Incorrect amount')) };
      return { order };
    };
    const view = (t) => ({
      create_time: t.create_time, perform_time: t.perform_time ?? 0, cancel_time: t.cancel_time ?? 0,
      transaction: t.order_id + ':' + t.id.slice(-6), state: t.state, reason: t.reason ?? null,
    });

    switch (body?.method) {
      case 'CheckPerformTransaction': {
        const { e } = checkOrder(p.account, p.amount);
        return e ?? ok({ allow: true });
      }
      case 'CreateTransaction': {
        const existing = db.paymeTxn(String(p.id));
        if (existing) {
          if (existing.state !== 1) return err(-31008, msg('Amalni bajarib bo\'lmaydi', 'Невозможно выполнить операцию', 'Cannot perform'));
          if (Date.now() - existing.create_time > PAYME_TIMEOUT) {
            db.paymeUpdate(existing.id, { state: -1, cancel_time: Date.now(), reason: 4 });
            return err(-31008, msg('Tranzaksiya muddati o\'tgan', 'Истекло время транзакции', 'Transaction timed out'));
          }
          return ok({ create_time: existing.create_time, transaction: view(existing).transaction, state: existing.state });
        }
        const { e, order } = checkOrder(p.account, p.amount);
        if (e) return e;
        if (db.paymeActiveForOrder(order.id)) return err(-31050, msg('Buyurtma uchun boshqa to\'lov jarayonda', 'Заказ ожидает другой оплаты', 'Order is busy'), 'order_id');
        const t = db.paymeCreate({ id: String(p.id), order_id: order.id, amount: Number(p.amount), payme_time: Number(p.time) || Date.now() });
        return ok({ create_time: t.create_time, transaction: view(t).transaction, state: t.state });
      }
      case 'PerformTransaction': {
        const t = db.paymeTxn(String(p.id));
        if (!t) return err(-31003, msg('Tranzaksiya topilmadi', 'Транзакция не найдена', 'Transaction not found'));
        if (t.state === 2) return ok({ transaction: view(t).transaction, perform_time: t.perform_time, state: 2 });
        if (t.state !== 1) return err(-31008, msg('Amalni bajarib bo\'lmaydi', 'Невозможно выполнить операцию', 'Cannot perform'));
        if (Date.now() - t.create_time > PAYME_TIMEOUT) {
          db.paymeUpdate(t.id, { state: -1, cancel_time: Date.now(), reason: 4 });
          return err(-31008, msg('Tranzaksiya muddati o\'tgan', 'Истекло время транзакции', 'Transaction timed out'));
        }
        const now = Date.now();
        const u = db.paymeUpdate(t.id, { state: 2, perform_time: now });
        const order = db.markOrderPaid(t.order_id, 'payme');
        if (order) onPaid(order);
        return ok({ transaction: view(u).transaction, perform_time: now, state: 2 });
      }
      case 'CancelTransaction': {
        const t = db.paymeTxn(String(p.id));
        if (!t) return err(-31003, msg('Tranzaksiya topilmadi', 'Транзакция не найдена', 'Transaction not found'));
        if (t.state === 1 || t.state === 2) {
          const state = t.state === 1 ? -1 : -2;
          const u = db.paymeUpdate(t.id, { state, cancel_time: Date.now(), reason: Number(p.reason) || null });
          db.cancelOrder(t.order_id, state === -2);
          return ok({ transaction: view(u).transaction, cancel_time: u.cancel_time, state });
        }
        return ok({ transaction: view(t).transaction, cancel_time: t.cancel_time, state: t.state });
      }
      case 'CheckTransaction': {
        const t = db.paymeTxn(String(p.id));
        if (!t) return err(-31003, msg('Tranzaksiya topilmadi', 'Транзакция не найдена', 'Transaction not found'));
        return ok(view(t));
      }
      case 'GetStatement': {
        const list = db.paymeStatement(Number(p.from) || 0, Number(p.to) || Date.now());
        return ok({
          transactions: list.map((t) => ({
            id: t.id, time: t.payme_time, amount: t.amount, account: { order_id: t.order_id }, ...view(t),
          })),
        });
      }
      default:
        return err(-32601, msg('Metod topilmadi', 'Метод не найден', 'Method not found'));
    }
  };
}

// ===================================================================== CLICK
const md5 = (s) => createHash('md5').update(s).digest('hex');

export function handleClick({ db, onPaid }) {
  return (stage, f) => {
    const base = { click_trans_id: f.click_trans_id, merchant_trans_id: f.merchant_trans_id };
    const fail = (error, error_note) => ({ ...base, error, error_note });
    const action = Number(f.action);
    const signSrc = stage === 'prepare'
      ? `${f.click_trans_id}${f.service_id}${process.env.CLICK_SECRET_KEY}${f.merchant_trans_id}${f.amount}${f.action}${f.sign_time}`
      : `${f.click_trans_id}${f.service_id}${process.env.CLICK_SECRET_KEY}${f.merchant_trans_id}${f.merchant_prepare_id}${f.amount}${f.action}${f.sign_time}`;
    if (!process.env.CLICK_SECRET_KEY || !f.sign_string || !safeEq(md5(signSrc), String(f.sign_string))) return fail(-1, 'SIGN CHECK FAILED!');
    if (String(f.service_id) !== String(process.env.CLICK_SERVICE_ID)) return fail(-8, 'Error in request from click');
    if ((stage === 'prepare' && action !== 0) || (stage === 'complete' && action !== 1)) return fail(-3, 'Action not found');

    const order = db.order(String(f.merchant_trans_id ?? ''));
    if (!order) return fail(-5, 'Order does not exist');
    if (order.status === 'paid') return fail(-4, 'Already paid');
    if (order.status === 'cancelled') return fail(-9, 'Transaction cancelled');
    if (Math.abs(parseFloat(f.amount) - order.amount) > 0.01) return fail(-2, 'Incorrect parameter amount');

    if (stage === 'prepare') {
      const t = db.clickPrepare({ click_trans_id: String(f.click_trans_id), order_id: order.id, amount: order.amount });
      return { ...base, merchant_prepare_id: t.prepare_id, error: 0, error_note: 'Success' };
    }
    const t = db.clickTxn(String(f.click_trans_id));
    if (!t || String(t.prepare_id) !== String(f.merchant_prepare_id)) return fail(-6, 'Transaction does not exist');
    if (Number(f.error) < 0) {
      db.clickUpdate(t.click_trans_id, 'cancelled');
      return fail(-9, 'Transaction cancelled');
    }
    db.clickUpdate(t.click_trans_id, 'paid');
    const paid = db.markOrderPaid(order.id, 'click');
    if (paid) onPaid(paid);
    return { ...base, merchant_confirm_id: t.prepare_id, error: 0, error_note: 'Success' };
  };
}
