// WebGL render: kadr + niqoblar -> real vaqtda soch rangi, lab bo'yog'i, qosh.
// Asosiy tamoyil: rangni "ustiga surtmaymiz" — piksel yorug'ligi (tola, soya, porlash)
// saqlanib, faqat ton va to'yinganlik almashadi. Shuning uchun natija "parik" bo'lib ko'rinmaydi.

const VERT = `
attribute vec2 aPos;
varying vec2 vUv;
void main() {
  vUv = vec2(aPos.x * 0.5 + 0.5, 0.5 - aPos.y * 0.5); // y yuqoridan pastga
  gl_Position = vec4(aPos, 0.0, 1.0);
}`;

const FRAG = `
precision highp float;
varying vec2 vUv;
uniform sampler2D uFrame;
uniform sampler2D uHair;
uniform sampler2D uFeat;
uniform sampler2D uNails;
uniform vec2  uRes;
uniform float uMirror;
uniform float uSplit;       // <0 o'chiq, 0..1 — oldin/keyin chegarasi

uniform int   uHairMode;    // 0 yo'q, 1 to'liq, 2 ombre, 3 balayage
uniform vec3  uHairA;
uniform vec3  uHairB;
uniform float uHairAmt;
uniform float uHairMeanL;
uniform vec2  uHairBox;     // sochning yuqori/pastki chegarasi (0..1)

uniform vec3  uLip;
uniform float uLipAmt;
uniform int   uLipFinish;   // 0 mat, 1 satin, 2 glyanets
uniform float uLipMeanL;

uniform vec3  uBrow;
uniform float uBrowAmt;
uniform float uBrowStrokes; // 1 = mikroblading chiziqlari

uniform vec3  uHenna;
uniform float uHennaAmt;
uniform float uHennaWhite;  // 1 = oq xina (bo'yoq ustidan), 0 = an'anaviy (teriga singadi)
uniform float uNailsOn;

vec3 rgb2hsl(vec3 c) {
  float mx = max(max(c.r, c.g), c.b), mn = min(min(c.r, c.g), c.b);
  float l = (mx + mn) * 0.5, h = 0.0, s = 0.0;
  if (mx != mn) {
    float d = mx - mn;
    s = l > 0.5 ? d / (2.0 - mx - mn) : d / (mx + mn);
    if (mx == c.r) h = (c.g - c.b) / d + (c.g < c.b ? 6.0 : 0.0);
    else if (mx == c.g) h = (c.b - c.r) / d + 2.0;
    else h = (c.r - c.g) / d + 4.0;
    h /= 6.0;
  }
  return vec3(h, s, l);
}
float hue2rgb(float p, float q, float t) {
  if (t < 0.0) t += 1.0;
  if (t > 1.0) t -= 1.0;
  if (t < 1.0/6.0) return p + (q - p) * 6.0 * t;
  if (t < 0.5) return q;
  if (t < 2.0/3.0) return p + (q - p) * (2.0/3.0 - t) * 6.0;
  return p;
}
vec3 hsl2rgb(vec3 c) {
  if (c.y == 0.0) return vec3(c.z);
  float q = c.z < 0.5 ? c.z * (1.0 + c.y) : c.z + c.y - c.z * c.y;
  float p = 2.0 * c.z - q;
  return vec3(hue2rgb(p, q, c.x + 1.0/3.0), hue2rgb(p, q, c.x), hue2rgb(p, q, c.x - 1.0/3.0));
}
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}

// Yorug'likni saqlagan holda rang almashtirish
vec3 recolor(vec3 src, vec3 target, float meanL, float satBoost) {
  vec3 s = rgb2hsl(src);
  vec3 t = rgb2hsl(target);
  float dl = t.z - meanL;
  // Ochartirishda — qo'shib siljitamiz, to'qlashtirishda — nisbat bilan (soyalar yo'qolmasin)
  float l = dl > 0.0 ? s.z + dl * 0.92 : s.z * (t.z / max(meanL, 0.02));
  l = clamp(l, 0.0, 1.0);
  float sat = clamp(t.y * satBoost * mix(0.75, 1.0, smoothstep(0.05, 0.35, l)), 0.0, 1.0);
  return hsl2rgb(vec3(t.x, sat, l));
}

void main() {
  vec2 uv = vec2(uMirror > 0.5 ? 1.0 - vUv.x : vUv.x, vUv.y);
  vec3 src = texture2D(uFrame, uv).rgb;
  vec3 col = src;

  // ---------- SOCH ----------
  if (uHairMode > 0) {
    float m = texture2D(uHair, uv).r;
    m = smoothstep(0.30, 0.85, m);
    if (m > 0.001) {
      vec3 target = uHairA;
      float t = clamp((uv.y - uHairBox.x) / max(uHairBox.y - uHairBox.x, 0.05), 0.0, 1.0);
      if (uHairMode == 2) {
        target = mix(uHairA, uHairB, smoothstep(0.35, 0.95, t));
      } else if (uHairMode == 3) {
        float n = noise(vec2(uv.x * 22.0 + noise(uv * 6.0) * 2.0, uv.y * 1.6));
        float streak = smoothstep(0.52, 0.72, n) * smoothstep(0.08, 0.55, t);
        target = mix(uHairA, uHairB, streak);
      }
      vec3 dyed = recolor(src, target, uHairMeanL, 1.0);
      // tabiiy porlash (specular) ni qaytaramiz
      float spec = max(0.0, dot(src, vec3(0.333)) - uHairMeanL - 0.12);
      dyed += spec * 0.35;
      col = mix(col, dyed, m * uHairAmt);
    }
  }

  vec4 feat = texture2D(uFeat, uv);

  // ---------- QOSH ----------
  if (uBrowAmt > 0.0 && feat.g > 0.002) {
    vec3 s = rgb2hsl(col);
    vec3 b = rgb2hsl(uBrow);
    float l = min(s.z, b.z + s.z * 0.22);
    vec3 tinted = hsl2rgb(vec3(b.x, b.y * 0.85, l));
    float a = feat.g * uBrowAmt;
    if (uBrowStrokes > 0.5) {
      // Mikroblading: qiya tukchalar
      vec2 p = uv * uRes;
      float stroke = 0.5 + 0.5 * sin((p.x * 0.6 + p.y * 1.0) * 0.9 + noise(p * 0.05) * 6.0);
      a *= mix(0.45, 1.0, smoothstep(0.35, 0.8, stroke));
    }
    col = mix(col, tinted, a);
  }

  // ---------- LAB ----------
  if (uLipAmt > 0.0 && feat.r > 0.002) {
    vec3 lip = recolor(col, uLip, uLipMeanL, 1.05);
    float lsrc = rgb2hsl(col).z;
    if (uLipFinish == 0) {           // mat: blikni yumshatamiz
      lip = mix(lip, hsl2rgb(vec3(rgb2hsl(uLip).xy, rgb2hsl(lip).z * 0.9 + rgb2hsl(uLip).z * 0.1)), 0.5);
    } else if (uLipFinish == 2) {    // glyanets: nam porlash
      lip += smoothstep(0.50, 0.85, lsrc) * 0.38;
    } else {                         // satin
      lip += smoothstep(0.60, 0.92, lsrc) * 0.14;
    }
    col = mix(col, lip, feat.r * uLipAmt);
  }

  // ---------- XINA ----------
  if (uHennaAmt > 0.0 && feat.b > 0.002) {
    float a = feat.b * uHennaAmt;
    vec3 stained = col * clamp(uHenna * 1.9, 0.0, 1.0);   // multiply — teri teksturasi saqlanadi
    vec3 painted = mix(col, vec3(0.97, 0.95, 0.93), 0.9);
    col = mix(col, uHennaWhite > 0.5 ? painted : stained, a);
  }

  // ---------- TIRNOQLAR (shellac) ----------
  if (uNailsOn > 0.5) {
    vec4 n = texture2D(uNails, uv);
    col = mix(col, n.rgb, n.a);
  }

  // ---------- OLDIN / KEYIN ----------
  if (uSplit >= 0.0) {
    if (vUv.x < uSplit) col = src;
    float line = 1.0 - smoothstep(0.0, 1.5, abs(vUv.x - uSplit) * uRes.x);
    col = mix(col, vec3(1.0), line * 0.9);
  }

  gl_FragColor = vec4(col, 1.0);
}`;

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    const gl = canvas.getContext('webgl', { preserveDrawingBuffer: true, premultipliedAlpha: false, antialias: false });
    if (!gl) throw new Error('WebGL qo\'llab-quvvatlanmaydi');
    this.gl = gl;
    this.prog = this.#program(VERT, FRAG);
    gl.useProgram(this.prog);

    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(this.prog, 'aPos');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);

    this.tex = { frame: this.#texture(0), hair: this.#texture(1), feat: this.#texture(2), nails: this.#texture(3) };
    gl.uniform1i(this.#u('uFrame'), 0);
    gl.uniform1i(this.#u('uHair'), 1);
    gl.uniform1i(this.#u('uFeat'), 2);
    gl.uniform1i(this.#u('uNails'), 3);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);

    // bo'sh niqob — model hali javob bermagan paytda
    this.uploadHair(new Uint8Array([0]), 1, 1);
  }

  #u(name) {
    this._u ??= {};
    return (this._u[name] ??= this.gl.getUniformLocation(this.prog, name));
  }

  #program(vs, fs) {
    const gl = this.gl;
    const sh = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      return s;
    };
    const p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }

  #texture(unit) {
    const gl = this.gl;
    const t = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }

  resize(w, h) {
    if (this.canvas.width !== w || this.canvas.height !== h) {
      this.canvas.width = w;
      this.canvas.height = h;
    }
  }

  uploadFrame(source) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, this.tex.frame);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, source);
  }

  uploadHair(u8, w, h) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, this.tex.hair);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, w, h, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, u8);
  }

  uploadFeatures(canvas) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE2);
    gl.bindTexture(gl.TEXTURE_2D, this.tex.feat);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
  }

  uploadNails(canvas) {
    const gl = this.gl;
    gl.activeTexture(gl.TEXTURE3);
    gl.bindTexture(gl.TEXTURE_2D, this.tex.nails);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
  }

  draw(s) {
    const gl = this.gl;
    const u = (n) => this.#u(n);
    gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    gl.uniform2f(u('uRes'), this.canvas.width, this.canvas.height);
    gl.uniform1f(u('uMirror'), s.mirror ? 1 : 0);
    gl.uniform1f(u('uSplit'), s.split);

    gl.uniform1i(u('uHairMode'), s.hair.mode);
    gl.uniform3fv(u('uHairA'), s.hair.a);
    gl.uniform3fv(u('uHairB'), s.hair.b);
    gl.uniform1f(u('uHairAmt'), s.hair.amount);
    gl.uniform1f(u('uHairMeanL'), s.stats.hairMeanL);
    gl.uniform2f(u('uHairBox'), s.stats.hairTop, s.stats.hairBottom);

    gl.uniform3fv(u('uLip'), s.lip.color);
    gl.uniform1f(u('uLipAmt'), s.lip.on ? s.lip.amount : 0);
    gl.uniform1i(u('uLipFinish'), s.lip.finish);
    gl.uniform1f(u('uLipMeanL'), s.stats.lipMeanL);

    gl.uniform3fv(u('uBrow'), s.brow.color);
    gl.uniform1f(u('uBrowAmt'), s.brow.on ? s.brow.amount : 0);
    gl.uniform1f(u('uBrowStrokes'), s.brow.strokes ? 1 : 0);

    gl.uniform3fv(u('uHenna'), s.henna.color);
    gl.uniform1f(u('uHennaAmt'), s.henna.on ? s.henna.amount : 0);
    gl.uniform1f(u('uHennaWhite'), s.henna.white ? 1 : 0);
    gl.uniform1f(u('uNailsOn'), s.nails.on ? 1 : 0);

    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
}
