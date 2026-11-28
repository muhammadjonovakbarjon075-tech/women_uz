// QO'LSIZ BOSHQARUV — salon uchun: mijoz yoki usta qo'li band (bo'yoq, fen, nam soch)
// bo'lganda ham ekranga tegmasdan boshqarish. Yuz mimikasi (blendshapes) orqali:
//   • qoshni ko'tarish     → keyingi rang
//   • og'izni ochib turish → oldin / keyin rejimi
//   • 1 soniya jilmayish    → surat (3-2-1 bilan)

export class HandsFree {
  enabled = false;
  #state = { browUp: false, jaw: 0, smile: 0, cooldown: 0 };

  constructor({ onNext, onToggleCompare, onSmileProgress, onSmile }) {
    Object.assign(this, { onNext, onToggleCompare, onSmileProgress, onSmile });
  }

  update(bs, now) {
    if (!this.enabled || !bs) { this.onSmileProgress?.(0); return; }
    const st = this.#state;
    if (now < st.cooldown) return;

    // Qosh ko'tarish — "rising edge" (har ko'tarishda bir marta)
    const brow = Math.max(bs.browInnerUp ?? 0, ((bs.browOuterUpLeft ?? 0) + (bs.browOuterUpRight ?? 0)) / 2);
    if (!st.browUp && brow > 0.55) {
      st.browUp = true;
      this.onNext?.();
      st.cooldown = now + 700;
    } else if (st.browUp && brow < 0.3) {
      st.browUp = false;
    }

    // Og'iz ochish — 0.5 s ushlab turish
    const jaw = bs.jawOpen ?? 0;
    st.jaw = jaw > 0.45 ? (st.jaw || now) : 0;
    if (st.jaw && now - st.jaw > 500) {
      st.jaw = 0;
      this.onToggleCompare?.();
      st.cooldown = now + 1000;
    }

    // Jilmayish — 1 s ushlab turish
    const smile = ((bs.mouthSmileLeft ?? 0) + (bs.mouthSmileRight ?? 0)) / 2;
    st.smile = smile > 0.6 ? (st.smile || now) : 0;
    const p = st.smile ? Math.min(1, (now - st.smile) / 1000) : 0;
    this.onSmileProgress?.(p);
    if (p >= 1) {
      st.smile = 0;
      this.onSmile?.();
      st.cooldown = now + 2500;
    }
  }
}
