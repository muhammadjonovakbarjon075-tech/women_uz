// WebGL render: kadr + niqoblar -> real vaqtda soch rangi, lab bo'yog'i, lab hajmi, qosh, xina.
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

uniform int   uHairMode;    // 0 yo'q, 1 to'liq, 2 ombre, 3 balayage, 4 babylights, 5 kontur (money piece)
uniform vec3  uHairA;
uniform vec3  uHairB;
uniform float uHairAmt;
uniform float uHairMeanL;
uniform vec3  uHairMeanC;   // sochning o'rtacha rangi (sRGB) — qirradagi fonni ajratish uchun
uniform vec2  uHairBox;     // sochning yuqori/pastki chegarasi (0..1)
uniform vec2  uHairTexel;   // soch niqobining bitta piksel o'lchami (uv)
uniform vec4  uFace;        // yuz: markaz x, markaz y, yarim kenglik, peshona y (uv)

uniform vec3  uLip;
uniform float uLipAmt;
uniform int   uLipFinish;   // 0 mat, 1 satin, 2 glyanets
uniform float uLipMeanL;
uniform float uPlump;       // lab hajmi (filler/"botoks" simulyatsiyasi): 0..0.2
uniform vec2  uLipC;        // lab markazi (uv)
uniform vec2  uLipR;        // lab yarim o'lchami (uv)

uniform vec3  uSkin;        // teri o'rtacha rangi (sRGB)
uniform vec3  uBrow;
uniform float uBrowAmt;

uniform vec3  uHenna;
uniform float uHennaAmt;
uniform float uHennaWhite;  // 1 = oq xina (bo'yoq ustidan), 0 = an'anaviy (teriga singadi)
uniform float uNailsOn;

// ---- rang fazosi: hisob-kitob chiziqli (linear) fazoda — yorug'lik fizikasiga yaqin
vec3 toLin(vec3 c) { return pow(max(c, 0.0), vec3(2.2)); }
vec3 toSrgb(vec3 c) { return pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)); }
float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.03 + 17.0; a *= 0.5; }
  return v;
}

// Yumshoq kesish: 1 dan oshgan kanallar "kuyib" ketmasin, oqqa silliq o'tsin
vec3 softClip(vec3 c) {
  float m = max(max(c.r, c.g), c.b);
  if (m <= 0.8) return c;
  float k = 0.8 + 0.2 * (1.0 - exp(-(m - 0.8) / 0.2));
  vec3 o = c * (k / m);
  return mix(o, vec3(k), clamp((m - 1.0) * 0.5, 0.0, 0.6));
}

// Bo'yoq: har bir tolaning nisbiy yorug'ligi (r) saqlanadi, ton va o'rtacha yorug'lik — maqsad rangdan.
// Ochartirishda kontrast biroz pasayadi (haqiqiy blondda ham shunday), qoraytirishda soyalar chuqurlashadi.
vec3 dye(vec3 srcLin, vec3 target, float meanY, float lightK, float darkK) {
  vec3 t = toLin(target);
  float yt = max(luma(t), 1e-4);
  float r = luma(srcLin) / max(meanY, 1e-3);
  // kuchli ochartirishda (qoradan platinaga) tolalar kontrasti ko'proq tekislanadi — haqiqiy blondga o'xshab
  float k = yt > meanY ? mix(lightK, 0.34, smoothstep(2.0, 20.0, yt / max(meanY, 1e-3))) : darkK;
  float y = yt * pow(max(r, 0.0), k);
  vec3 c = (t / yt) * y;
  // chuqur soyada to'yinganlik biroz kamayadi, yorqin blikda esa oqaradi
  float sat = mix(0.55, 1.0, smoothstep(0.0, 0.3 * yt + 0.004, y)) * (1.0 - 0.5 * smoothstep(yt * 1.8, yt * 4.0 + 0.2, y));
  c = mix(vec3(y), c, sat);
  return softClip(c);
}

// Lab hajmi: lab atrofidagi tasvirni silliq kattalashtiramiz (asosan vertikal — filler shunday ishlaydi)
vec2 plumpWarp(vec2 uv) {
  if (uPlump <= 0.0) return uv;
  vec2 d = (uv - uLipC) / max(uLipR, vec2(1e-4));
  float w = exp(-dot(d, d) * 0.55);
  vec2 k = vec2(0.5, 1.0) * uPlump * w;
  return uLipC + (uv - uLipC) * (1.0 - k);
}

void main() {
  vec2 uv0 = vec2(uMirror > 0.5 ? 1.0 - vUv.x : vUv.x, vUv.y);
  vec2 uv = plumpWarp(uv0);
  vec3 src = texture2D(uFrame, uv0).rgb;   // "oldin" ko'rinishi — o'zgartirilmagan
  vec3 col = texture2D(uFrame, uv).rgb;
  vec2 px = uv * uRes;

  // ---------- SOCH ----------
  if (uHairMode > 0) {
    // 5 nuqtali silliqlash: past o'lchamli niqob zinapoyasiz, yumshoq qirrali bo'ladi
    vec2 o = uHairTexel * 0.9;
    float m = texture2D(uHair, uv).r * 0.4
      + (texture2D(uHair, uv + vec2(o.x, 0.0)).r + texture2D(uHair, uv - vec2(o.x, 0.0)).r
      +  texture2D(uHair, uv + vec2(0.0, o.y)).r + texture2D(uHair, uv - vec2(0.0, o.y)).r) * 0.15;
    float core = smoothstep(0.55, 0.92, m);
    m = smoothstep(0.14, 0.66, m);
    if (m > 0.001) {
      // Qirrada sochga o'xshamagan (fon) piksellarni bo'yamaymiz — "parik" haloni yo'qotadi
      float dist = length(col - uHairMeanC);
      m *= mix(1.0 - smoothstep(0.16, 0.42, dist), 1.0, core);

      vec3 s = toLin(col);
      float meanY = pow(max(uHairMeanL, 0.02), 2.2);
      float t = clamp((uv.y - uHairBox.x) / max(uHairBox.y - uHairBox.x, 0.05), 0.0, 1.0);
      float rel = luma(s) / max(meanY, 1e-3);
      vec3 dyedA = dye(s, uHairA, meanY, 0.62, 0.92);
      vec3 dyed = dyedA;
      if (uHairMode >= 2) {
        float w = 0.0;
        if (uHairMode == 2) {          // ombre: ildiz to'q, uchlar och, chegara to'lqinsimon
          float edge = t + (fbm(vec2(uv.x * 5.0, t * 2.5)) - 0.5) * 0.28;
          w = smoothstep(0.32, 0.88, edge);
        } else if (uHairMode == 3) {   // balayage: qo'lda surtilgan keng, yumshoq tolalar
          float warp = fbm(vec2(uv.x * 3.0, t * 1.5)) * 1.6;
          float n = fbm(vec2(uv.x * 11.0 + warp, t * 0.9));
          float ramp = smoothstep(0.08, 0.7, t);
          w = ramp * (smoothstep(0.40, 0.66, n) * 0.85 + 0.2);
          w *= mix(0.75, 1.0, smoothstep(0.6, 1.6, rel));      // quyosh tushgan joylar ko'proq ochadi
        } else if (uHairMode == 4) {   // babylights: ildizdan boshlanadigan juda ingichka tolalar
          float n = fbm(vec2(uv.x * 46.0 + fbm(vec2(uv.x * 4.0, t * 2.0)) * 3.0, t * 1.2));
          w = smoothstep(0.52, 0.72, n) * smoothstep(0.0, 0.22, t) * 0.75 + smoothstep(0.4, 1.0, t) * 0.2;
        } else {                       // kontur (money piece): yuzni o'rab turgan oldingi tolalar
          float side = abs(uv.x - uFace.x) - uFace.z * 0.95;
          float band = exp(-pow(side / max(uFace.z * 0.32, 1e-3), 2.0)) * smoothstep(uFace.w - uFace.z * 0.9, uFace.w + uFace.z * 0.2, uv.y);
          float n = fbm(vec2(uv.x * 18.0, t * 1.0));
          w = clamp(band * (0.75 + 0.35 * n), 0.0, 1.0) + smoothstep(0.55, 1.0, t) * 0.35 * smoothstep(0.45, 0.7, n);
        }
        vec3 dyedB = dye(s, uHairB, meanY, 0.62, 0.92);
        dyed = mix(dyedA, dyedB, clamp(w, 0.0, 1.0));
      }
      // tabiiy porlash: asl blik maqsad rang bilan to'liq bo'yalmaydi
      float hl = smoothstep(1.6, 3.5, rel);
      dyed = mix(dyed, vec3(luma(dyed)) * 1.05, hl * 0.35);
      col = mix(col, toSrgb(dyed), m * uHairAmt);
    }
  }

  vec4 feat = texture2D(uFeat, uv);
  vec3 skin = toLin(max(uSkin, vec3(0.05)));

  // ---------- QOSH ----------
  // Pigment terining ustiga emas, ichiga tushadi: "multiply" — teri teksturasi, g'ovaklar va tuklar ko'rinib turadi.
  if (uBrowAmt > 0.0 && feat.g > 0.002) {
    vec3 s = toLin(col);
    vec3 b = toLin(uBrow);
    vec3 ratio = clamp(b / skin, 0.03, 1.0);
    float a = feat.g * uBrowAmt * mix(0.8, 1.0, noise(px * 0.7));   // pudrali "nuqta" donadorligi
    vec3 o = max(s * ratio, min(s, b * 0.75));                      // tabiiy tuklar ko'mirdek qorayib ketmaydi
    col = toSrgb(mix(s, o, clamp(a, 0.0, 1.0)));
  }

  // ---------- LAB ----------
  if (uLipAmt > 0.0 && feat.r > 0.002) {
    vec3 s = toLin(col);
    float ys = luma(s);
    // tishlarni himoya qilish: och va rangsiz piksellar bo'yalmaydi
    float chroma = max(max(col.r, col.g), col.b) - min(min(col.r, col.g), col.b);
    float teeth = smoothstep(0.5, 0.72, max(max(col.r, col.g), col.b)) * (1.0 - smoothstep(0.1, 0.22, chroma));
    // mahalliy o'rtacha — mayda burmalar va blikni ajratish uchun
    vec2 d = 3.0 / uRes;
    float yl = (luma(toLin(texture2D(uFrame, uv + vec2(d.x, 0.0)).rgb)) + luma(toLin(texture2D(uFrame, uv - vec2(d.x, 0.0)).rgb))
      + luma(toLin(texture2D(uFrame, uv + vec2(0.0, d.y)).rgb)) + luma(toLin(texture2D(uFrame, uv - vec2(0.0, d.y)).rgb))) * 0.25;
    float meanY = pow(max(uLipMeanL, 0.05), 2.2);
    vec3 lip = dye(s, uLip, meanY, 0.75, 0.85);
    float hp = (ys - yl) / max(meanY, 1e-3);   // nisbiy mikro-relyef
    float rel = ys / max(meanY, 1e-3);
    if (uLipFinish == 0) {           // mat: blik va relyef so'nadi, kukunli tekis yuza
      vec3 flat_ = toLin(uLip) * mix(0.82, 1.0, clamp(rel, 0.0, 1.2));
      lip = mix(lip, flat_, 0.55);
    } else if (uLipFinish == 2) {    // glyanets: nam, keskin bliklar
      float spec = smoothstep(0.04, 0.22, hp) + smoothstep(1.25, 2.0, rel) * 0.7;
      lip += vec3(spec) * 0.16 * (0.6 + 0.4 * luma(toLin(uLip)) / 0.1);
      lip = mix(lip, lip * 1.08, 0.5);
    } else {                         // satin: yumshoq atlas yaltirashi
      lip += vec3(smoothstep(0.06, 0.3, hp) + smoothstep(1.4, 2.4, rel) * 0.5) * 0.06;
    }
    if (uPlump > 0.0) {              // hajm: pastki lab o'rtasida tabiiy hajm bligi
      vec2 q = (uv - uLipC - vec2(0.0, uLipR.y * 0.42)) / max(uLipR * vec2(0.42, 0.28), vec2(1e-4));
      lip += vec3(exp(-dot(q, q)) * uPlump * 0.9) * toLin(uLip + 0.25);
    }
    float a = feat.r * uLipAmt * (1.0 - teeth);
    col = toSrgb(mix(s, softClip(lip), clamp(a, 0.0, 1.0)));
  }

  // ---------- XINA ----------
  if (uHennaAmt > 0.0 && feat.b > 0.002) {
    vec3 s = toLin(col);
    // pigment notekis singadi: bir xil chiziqda ham to'qroq/ochroq joylar bor
    float dens = mix(0.55, 1.0, fbm(px * 0.03)) * mix(0.85, 1.0, noise(px * 0.5)) * 0.85;
    float a = clamp(feat.b * uHennaAmt * dens, 0.0, 1.0);
    if (uHennaWhite > 0.5) {
      // oq xina — terining ustidagi bo'rtib turgan bo'yoq: biroz soya bilan
      vec3 paint = vec3(0.93, 0.91, 0.88) * mix(0.82, 1.0, luma(s) / max(luma(skin), 1e-3));
      col = toSrgb(mix(s, paint, a * 0.95));
    } else {
      vec3 ratio = clamp(toLin(uHenna) / skin, 0.02, 1.0);
      col = toSrgb(s * pow(ratio, vec3(a)));   // eksponensial "multiply" — pigment qatlami kabi
    }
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

// Lab hajmi darajalari (0 — o'zgarishsiz). Kattalashtirish koeffitsienti; katta qiymat yuzni buzadi.
export const PLUMP = [0, 0.07, 0.12, 0.17];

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
    this.hairTexel = [1 / w, 1 / h];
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

    const st = s.stats;
    gl.uniform1i(u('uHairMode'), s.hair.mode);
    gl.uniform3fv(u('uHairA'), s.hair.a);
    gl.uniform3fv(u('uHairB'), s.hair.b);
    gl.uniform1f(u('uHairAmt'), s.hair.amount);
    gl.uniform1f(u('uHairMeanL'), st.hairMeanL);
    gl.uniform3fv(u('uHairMeanC'), st.hairMeanC);
    gl.uniform2f(u('uHairBox'), st.hairTop, st.hairBottom);
    gl.uniform2fv(u('uHairTexel'), this.hairTexel);
    gl.uniform4fv(u('uFace'), st.face);

    gl.uniform3fv(u('uLip'), s.lip.color);
    gl.uniform1f(u('uLipAmt'), s.lip.on ? s.lip.amount : 0);
    gl.uniform1i(u('uLipFinish'), s.lip.finish);
    gl.uniform1f(u('uLipMeanL'), st.lipMeanL);
    gl.uniform1f(u('uPlump'), PLUMP[s.lip.plump] ?? 0);
    gl.uniform2fv(u('uLipC'), st.lipC);
    gl.uniform2fv(u('uLipR'), st.lipR);

    gl.uniform3fv(u('uSkin'), st.skin);
    gl.uniform3fv(u('uBrow'), s.brow.color);
    gl.uniform1f(u('uBrowAmt'), s.brow.on ? s.brow.amount : 0);

    gl.uniform3fv(u('uHenna'), s.henna.color);
    gl.uniform1f(u('uHennaAmt'), s.henna.on ? s.henna.amount : 0);
    gl.uniform1f(u('uHennaWhite'), s.henna.white ? 1 : 0);
    gl.uniform1f(u('uNailsOn'), s.nails.on ? 1 : 0);

    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
}
