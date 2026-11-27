// Tikuv studiyasi: simple 3D mannequin sized from the measurements, with a rough garment shape.
// This is NOT a cloth simulation - the page says so. Loaded only when the user taps "3D ko'rinish".
import * as THREE from "/static/vendor/three/three.module.min.js";

// Ellipse circumference (Ramanujan); depth = k * width. Returns half-width a for a given circumference.
function halfWidthFor(circ, k) {
  let lo = 1, hi = 100;
  for (let i = 0; i < 40; i++) {
    const a = (lo + hi) / 2, b = a * k;
    const h = ((a - b) / (a + b)) ** 2;
    const c = Math.PI * (a + b) * (1 + (3 * h) / (10 + Math.sqrt(4 - 3 * h)));
    if (c < circ) lo = a; else hi = a;
  }
  return (lo + hi) / 2;
}

// rings: [{y, circ, k}] from top to bottom -> closed surface
function ringSurface(rings, segments, material) {
  const pos = [], idx = [];
  rings.forEach((r) => {
    const a = halfWidthFor(r.circ, r.k), b = a * r.k;
    for (let s = 0; s <= segments; s++) {
      const t = (s / segments) * Math.PI * 2;
      pos.push(Math.cos(t) * a, r.y, Math.sin(t) * b);
    }
  });
  const row = segments + 1;
  for (let i = 0; i < rings.length - 1; i++) {
    for (let s = 0; s < segments; s++) {
      const p = i * row + s, q = p + row;
      idx.push(p, q, p + 1, p + 1, q, q + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return new THREE.Mesh(g, material);
}

function build(container) {
  const d = container.dataset;
  const num = (k, def) => { const v = parseFloat(d[k]); return Number.isFinite(v) ? v : def; };
  const height = num("height", 164), bust = num("bust", 92), waist = num("waist", 74), hip = num("hip", 100);
  const garment = d.garment;
  const scale = height / 164;
  // Torso landmarks (cm from the floor), proportional to height
  const yNeck = 140 * scale, yShoulder = 135 * scale, yBust = 120 * scale, yWaist = 103 * scale, yHip = 85 * scale;
  const yThigh = 72 * scale, yKnee = 45 * scale, yFloor = 0;

  const skin = new THREE.MeshStandardMaterial({ color: 0xe9dccb, roughness: 0.9 });
  const cloth = new THREE.MeshStandardMaterial({ color: 0xb3262e, roughness: 0.7, side: THREE.DoubleSide });
  const group = new THREE.Group();

  const torso = ringSurface([
    { y: yNeck, circ: 34 * scale, k: 0.85 },
    { y: yShoulder, circ: bust * 0.98, k: 0.55 },
    { y: yBust, circ: bust, k: 0.72 },
    { y: yWaist, circ: waist, k: 0.75 },
    { y: yHip, circ: hip, k: 0.72 },
    { y: yThigh, circ: hip * 0.95, k: 0.7 },
  ], 40, skin);
  group.add(torso);
  // legs
  const legR = hip / (2 * Math.PI) * 0.36;
  [-1, 1].forEach((side) => {
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(legR, legR * 0.55, yThigh - yFloor, 20), skin);
    leg.position.set(side * legR * 1.15, (yThigh + yFloor) / 2, 0);
    group.add(leg);
  });
  // neck stand
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(5 * scale, 5.5 * scale, 10 * scale, 16), skin);
  neck.position.set(0, yNeck + 5 * scale, 0);
  group.add(neck);

  // garment (rough shape + ease); lengths come from the form
  const ease = 1.06;
  if (garment === "dress") {
    const len = num("dressLength", 100) * scale;
    const yHem = yNeck - len;
    const rings = [
      { y: yShoulder, circ: bust * 1.0, k: 0.56 },
      { y: yBust, circ: bust * ease, k: 0.72 },
      { y: yWaist, circ: Math.max(waist * 1.1, bust * 0.98), k: 0.74 },
      { y: yHip, circ: Math.max(hip * 1.04, bust), k: 0.72 },
      { y: yHem, circ: Math.max(hip * 1.04, bust) + 16, k: 0.72 },
    ].filter((r, i, arr) => i === 0 || r.y > yHem - 0.01 || i === arr.length - 1);
    group.add(ringSurface(rings, 48, cloth));
  } else if (garment === "skirt") {
    const len = num("skirtLength", 60) * scale;
    group.add(ringSurface([
      { y: yWaist, circ: waist + 2, k: 0.76 },
      { y: yHip, circ: hip + 4, k: 0.73 },
      { y: yWaist - len, circ: hip + 4, k: 0.73 },
    ], 48, cloth));
  } else if (garment === "pants") {
    const len = num("pantsLength", 100) * scale;
    const bottom = num("bottom", 40);
    group.add(ringSurface([
      { y: yWaist, circ: waist + 2, k: 0.76 },
      { y: yHip, circ: hip + 4, k: 0.73 },
      { y: yThigh, circ: hip + 4, k: 0.7 },
    ], 48, cloth));
    [-1, 1].forEach((side) => {
      const legTop = (hip + 4) / (2 * Math.PI) * 0.5, legBottom = bottom / (2 * Math.PI);
      const h = yThigh - (yWaist - len);
      const leg = new THREE.Mesh(new THREE.CylinderGeometry(legTop, legBottom, h, 24, 1, true), cloth);
      leg.position.set(side * legR * 1.15, yThigh - h / 2, 0);
      group.add(leg);
    });
  }

  group.position.y = -height / 2;
  return group;
}

function start(container) {
  if (!window.WebGLRenderingContext) throw new Error("no webgl");
  const canvas = document.createElement("canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  const w = container.clientWidth, h = Math.round(Math.min(520, w * 1.25));
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(w, h);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, w / h, 1, 2000);
  camera.position.set(0, 10, 330);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a7a6a, 1.6));
  const dir = new THREE.DirectionalLight(0xffffff, 1.4);
  dir.position.set(120, 200, 200);
  scene.add(dir);
  const model = build(container);
  scene.add(model);
  container.replaceChildren(canvas);

  let dragging = false, lastX = 0, rot = 0.4;
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  canvas.addEventListener("pointerdown", (e) => { dragging = true; lastX = e.clientX; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener("pointermove", (e) => { if (dragging) { rot += (e.clientX - lastX) * 0.01; lastX = e.clientX; } });
  canvas.addEventListener("pointerup", () => { dragging = false; });
  canvas.style.touchAction = "pan-y";
  function frame() {
    if (!dragging && !reduce) rot += 0.004;
    model.rotation.y = rot;
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
  frame();
}

const box = document.querySelector("[data-studio3d]");
if (box) {
  try { start(box); } catch (e) {
    box.textContent = box.dataset.fallback || "3D ko'rinishni ochib bo'lmadi.";
  }
}
