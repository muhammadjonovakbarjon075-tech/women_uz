// VIZUAL EFFEKTLAR: tilla zarralar, 3D parallaks, kursor yorug'ligi, AI skan nuri, uchqun portlashi.
// Hammasi "prefers-reduced-motion" ni hurmat qiladi va sahifa ko'rinmayotganda to'xtaydi (batareyani tejaydi).

const reduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---------------------------------------------------------------- tilla chang (intro fonida)
export function goldDust(host) {
  if (!host || reduce()) return;
  const c = document.createElement('canvas');
  c.className = 'dust';
  c.setAttribute('aria-hidden', 'true');
  host.prepend(c);
  const ctx = c.getContext('2d');
  let W = 0, H = 0, raf = 0;
  const dpr = Math.min(2, devicePixelRatio || 1);
  const N = 46;
  const parts = Array.from({ length: N }, () => ({
    x: Math.random(), y: Math.random(), r: 0.6 + Math.random() * 2.2,
    vx: (Math.random() - 0.5) * 0.00018, vy: -0.00012 - Math.random() * 0.0003,
    tw: Math.random() * Math.PI * 2, gold: Math.random() > 0.35,
  }));
  const size = () => {
    const r = host.getBoundingClientRect();
    W = r.width; H = r.height;
    c.width = W * dpr; c.height = H * dpr;
  };
  new ResizeObserver(size).observe(host);
  size();
  const tick = (now) => {
    raf = requestAnimationFrame(tick);
    if (!host.offsetParent) return; // yashirin — chizmaymiz
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);
    for (const p of parts) {
      p.x += p.vx; p.y += p.vy;
      if (p.y < -0.05) { p.y = 1.05; p.x = Math.random(); }
      if (p.x < -0.05) p.x = 1.05; else if (p.x > 1.05) p.x = -0.05;
      const a = 0.35 + 0.65 * Math.abs(Math.sin(now / 900 + p.tw));
      const x = p.x * W, y = p.y * H;
      const g = ctx.createRadialGradient(x, y, 0, x, y, p.r * 4);
      g.addColorStop(0, p.gold ? `rgba(255, 222, 140, ${a})` : `rgba(255, 170, 205, ${a * 0.8})`);
      g.addColorStop(1, 'rgba(255, 255, 255, 0)');
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(x, y, p.r * 4, 0, Math.PI * 2); ctx.fill();
    }
  };
  raf = requestAnimationFrame(tick);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) cancelAnimationFrame(raf); else raf = requestAnimationFrame(tick);
  });
}

// ---------------------------------------------------------------- 3D parallaks (kollaj kartalari)
export function parallax(scope, items) {
  if (!scope || reduce() || matchMedia('(hover: none)').matches) return;
  let raf = 0;
  scope.addEventListener('pointermove', (e) => {
    const r = scope.getBoundingClientRect();
    const nx = (e.clientX - r.left) / r.width - 0.5, ny = (e.clientY - r.top) / r.height - 0.5;
    cancelAnimationFrame(raf);
    raf = requestAnimationFrame(() => items.forEach((el, i) => {
      const depth = (i + 1) * 7;
      el.style.setProperty('--px', `${-nx * depth}px`);
      el.style.setProperty('--py', `${-ny * depth}px`);
      el.style.setProperty('--rx', `${ny * 6}deg`);
      el.style.setProperty('--ry', `${-nx * 8}deg`);
    }));
  });
  scope.addEventListener('pointerleave', () => items.forEach((el) => ['--px', '--py', '--rx', '--ry'].forEach((v) => el.style.removeProperty(v))));
}

// ---------------------------------------------------------------- kursor ortidan yuruvchi yorug'lik (shisha kartalarda)
export function cursorGlow(selector) {
  if (reduce() || matchMedia('(hover: none)').matches) return;
  document.addEventListener('pointermove', (e) => {
    const el = e.target.closest?.(selector);
    if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty('--gx', `${e.clientX - r.left}px`);
    el.style.setProperty('--gy', `${e.clientY - r.top}px`);
  }, { passive: true });
}

// ---------------------------------------------------------------- AI skan nuri (surat/kamera tahlil qilinayotganda)
export function scanBeam(stage) {
  if (!stage || reduce()) return;
  stage.querySelector('.scan')?.remove();
  const s = document.createElement('div');
  s.className = 'scan';
  s.setAttribute('aria-hidden', 'true');
  stage.append(s);
  s.addEventListener('animationend', () => s.remove(), { once: true });
}

// ---------------------------------------------------------------- uchqun portlashi (muvaffaqiyatli harakatda)
export function sparkle(x, y) {
  if (reduce()) return;
  const host = document.createElement('div');
  host.className = 'sparkle-burst';
  host.style.left = `${x}px`;
  host.style.top = `${y}px`;
  host.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < 14; i++) {
    const s = document.createElement('i');
    const ang = (i / 14) * Math.PI * 2 + Math.random() * 0.4;
    const dist = 40 + Math.random() * 46;
    s.style.setProperty('--dx', `${Math.cos(ang) * dist}px`);
    s.style.setProperty('--dy', `${Math.sin(ang) * dist}px`);
    s.style.setProperty('--d', `${Math.random() * 120}ms`);
    if (i % 3 === 0) s.className = 'rose';
    host.append(s);
  }
  document.body.append(host);
  setTimeout(() => host.remove(), 1100);
}

/** Element markazida uchqun */
export const sparkleAt = (el) => {
  if (!el) return;
  const r = el.getBoundingClientRect();
  sparkle(r.left + r.width / 2, r.top + r.height / 2);
};

// ---------------------------------------------------------------- header soyasi (aylantirilganda)
export function stickyHeader(header) {
  if (!header) return;
  const on = () => header.classList.toggle('scrolled', scrollY > 8);
  addEventListener('scroll', on, { passive: true });
  on();
}
