// AI qatlami: soch segmentatsiyasi + yuz nuqtalari (468) + mimika (blendshapes) + qo'l nuqtalari (21×2).
// Hammasi brauzerda, foydalanuvchi qurilmasida ishlaydi — kamera tasviri serverga ketmaydi.
import { FilesetResolver, ImageSegmenter, FaceLandmarker, HandLandmarker } from '@mediapipe/tasks-vision';

// selfie_multiclass_256x256 kategoriyalari
export const CAT = { BACKGROUND: 0, HAIR: 1, BODY_SKIN: 2, FACE_SKIN: 3, CLOTHES: 4, OTHERS: 5 };

export class Vision {
  segmenter = null;
  face = null;
  hands = null;
  mode = 'VIDEO';

  async init(onProgress = () => {}) {
    onProgress('ai.engine');
    const fileset = await FilesetResolver.forVisionTasks(`${import.meta.env.BASE_URL}wasm`);

    const make = async (delegate) => {
      onProgress('ai.hair');
      this.segmenter = await ImageSegmenter.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: `${import.meta.env.BASE_URL}models/selfie_multiclass_256x256.tflite`, delegate },
        runningMode: 'VIDEO',
        outputCategoryMask: false,
        outputConfidenceMasks: true,
      });
      onProgress('ai.face');
      this.face = await FaceLandmarker.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: `${import.meta.env.BASE_URL}models/face_landmarker.task`, delegate },
        runningMode: 'VIDEO',
        numFaces: 1,
        outputFaceBlendshapes: true,
      });
      onProgress('ai.hand');
      this.hands = await HandLandmarker.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: `${import.meta.env.BASE_URL}models/hand_landmarker.task`, delegate },
        runningMode: 'VIDEO',
        numHands: 2,
        // 0.3: GPU rejimida bukilgan barmoqlar (musht) ham aniqlansin — real suratda tekshirilgan
        minHandDetectionConfidence: 0.3,
      });
    };

    try {
      await make('GPU');
    } catch (e) {
      console.warn('GPU delegate ishlamadi, CPU ga o\'tilmoqda', e);
      await make('CPU');
    }
  }

  async setMode(mode) {
    if (mode === this.mode) return;
    this.mode = mode;
    await this.segmenter.setOptions({ runningMode: mode });
    await this.face.setOptions({ runningMode: mode });
    await this.hands.setOptions({ runningMode: mode });
  }

  /**
   * Bitta kadrni tahlil qiladi.
   * @returns {{ hair: Float32Array, skin: Float32Array, clothes: Float32Array, maskW: number, maskH: number,
   *            landmarks: Array|null, blendshapes: Record<string, number>|null,
   *            hands: Array<{landmarks: Array, handedness: string}> }}
   */
  analyze(source, timestamp, { withHands = false } = {}) {
    const out = { hair: null, skin: null, clothes: null, maskW: 0, maskH: 0, landmarks: null, blendshapes: null, hands: [] };

    const seg = (r) => {
      const masks = r.confidenceMasks;
      if (masks?.length) {
        out.maskW = masks[CAT.HAIR].width;
        out.maskH = masks[CAT.HAIR].height;
        // Nusxa olamiz — close() dan keyin ichki xotira bo'shatiladi
        out.hair = new Float32Array(masks[CAT.HAIR].getAsFloat32Array());
        out.skin = new Float32Array(masks[CAT.FACE_SKIN].getAsFloat32Array());
        out.clothes = new Float32Array(masks[CAT.CLOTHES].getAsFloat32Array());
        masks.forEach((m) => m.close());
      }
    };

    if (this.mode === 'VIDEO') {
      this.segmenter.segmentForVideo(source, timestamp, seg);
      const f = this.face.detectForVideo(source, timestamp);
      this.#readFace(f, out);
      if (withHands) this.#readHands(this.hands.detectForVideo(source, timestamp), out);
    } else {
      this.segmenter.segment(source, seg);
      this.#readFace(this.face.detect(source), out);
      if (withHands) this.#readHands(this.hands.detect(source), out);
    }
    return out;
  }

  #readHands(h, out) {
    out.hands = (h?.landmarks ?? []).map((lm, i) => ({
      landmarks: lm,
      // MediaPipe "Left/Right" — kamera nuqtai nazaridan (oyna effektisiz kadr uchun)
      handedness: h.handedness?.[i]?.[0]?.categoryName ?? 'Right',
    }));
  }

  #readFace(f, out) {
    if (f?.faceLandmarks?.length) out.landmarks = f.faceLandmarks[0];
    if (f?.faceBlendshapes?.length) {
      out.blendshapes = {};
      for (const c of f.faceBlendshapes[0].categories) out.blendshapes[c.categoryName] = c.score;
    }
  }
}
