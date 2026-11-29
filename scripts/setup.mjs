// MediaPipe WASM fayllarini va AI modellarni loyihaga ko'chiradi (o'z serverimizda saqlaymiz:
// tezroq, oflayn ishlaydi va uchinchi tomon CDN'ga bog'liq emas).
import './check-node.mjs';
import { cp, mkdir, stat, writeFile } from 'node:fs/promises';

const MODELS = {
  'selfie_multiclass_256x256.tflite':
    'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite',
  'face_landmarker.task':
    'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task',
  'hand_landmarker.task':
    'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task',
};

await mkdir('public/wasm', { recursive: true });
await cp('node_modules/@mediapipe/tasks-vision/wasm', 'public/wasm', { recursive: true });
console.log('✓ WASM -> public/wasm');

await mkdir('public/models', { recursive: true });
for (const [name, url] of Object.entries(MODELS)) {
  const dest = `public/models/${name}`;
  try { await stat(dest); console.log(`✓ ${name} (bor)`); continue; } catch {}
  let res;
  try { res = await fetch(url); } catch (e) {
    console.error(`❌ ${name} ni yuklab bo'lmadi (internet aloqasini tekshiring): ${e.message}`);
    process.exit(1);
  }
  if (!res.ok) throw new Error(`${name}: HTTP ${res.status}`);
  await writeFile(dest, Buffer.from(await res.arrayBuffer()));
  console.log(`✓ ${name} yuklandi`);
}
