// Ovozli boshqaruv: tap the mic, say a command. Speech goes to our server (which asks Gemini) or, as a fallback,
// to the browser's own speech service. Buttons always keep working; the mic is hidden where nothing is supported.
(function () {
  "use strict";
  var btn = document.querySelector("[data-voice]");
  if (!btn) return;
  var server = btn.getAttribute("data-server") === "1" && window.MediaRecorder && navigator.mediaDevices && navigator.mediaDevices.getUserMedia;
  var Rec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!server && !Rec) return;
  btn.hidden = false;

  var msgsEl = document.querySelector("[data-voice-msgs]");
  var M = {};
  try { M = JSON.parse(msgsEl.innerHTML); } catch (e) { M = { names: {} }; }
  var statusEl = document.querySelector("[data-voice-status]");
  var consent = document.querySelector("[data-voice-consent]");
  var confirmDlg = document.querySelector("[data-voice-confirm]");
  var help = document.querySelector("[data-voice-help]");
  var lang = btn.getAttribute("data-lang") === "ru" ? "ru" : "uz";
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";
  var recorder = null, chunks = [], stopTimer = null, pendingUrl = null;

  function say(text, keep) {
    statusEl.textContent = text || "";
    statusEl.hidden = !text;
    if (!keep && text) setTimeout(function () { if (statusEl.textContent === text) statusEl.hidden = true; }, 6000);
  }
  function open(dlg) { if (dlg && dlg.showModal) dlg.showModal(); }
  document.querySelectorAll("[data-voice-close]").forEach(function (b) {
    b.addEventListener("click", function () { b.closest("dialog").close(); });
  });
  function agreed() { try { return localStorage.getItem("voice-consent") === "1"; } catch (e) { return false; } }

  btn.addEventListener("click", function () {
    if (recorder && recorder.state === "recording") { recorder.stop(); return; }
    if (!agreed()) { open(consent); return; }
    start();
  });
  var ok = document.querySelector("[data-voice-ok]");
  if (ok) ok.addEventListener("click", function () {
    try { localStorage.setItem("voice-consent", "1"); } catch (e) { /* private mode: ask again next time */ }
    consent.close(); start();
  });
  var yes = document.querySelector("[data-voice-yes]");
  if (yes) yes.addEventListener("click", function () { if (pendingUrl) window.location.assign(pendingUrl); });

  function start() { if (server) record(); else listenInBrowser(); }

  function record() {
    navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
      var type = ["audio/webm", "audio/mp4", "audio/ogg"].filter(function (t) { return MediaRecorder.isTypeSupported && MediaRecorder.isTypeSupported(t); })[0];
      recorder = type ? new MediaRecorder(stream, { mimeType: type, audioBitsPerSecond: 32000 }) : new MediaRecorder(stream);
      chunks = [];
      recorder.ondataavailable = function (e) { if (e.data && e.data.size) chunks.push(e.data); };
      recorder.onstop = function () {
        clearTimeout(stopTimer);
        stream.getTracks().forEach(function (t) { t.stop(); });
        btn.classList.remove("is-on"); btn.setAttribute("aria-pressed", "false");
        var blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
        chunks = [];
        if (blob.size < 800) { say(M.not_understood); return; }
        say(M.thinking, true);
        var fd = new FormData();
        fd.append("audio", blob, "ovoz");
        fd.append("page", location.pathname);
        post("/ovoz/", fd);
      };
      recorder.start();
      btn.classList.add("is-on"); btn.setAttribute("aria-pressed", "true");
      say(M.listening, true);
      stopTimer = setTimeout(function () { if (recorder.state === "recording") recorder.stop(); }, 8000);
    }).catch(function () { say(M.mic_denied); });
  }

  function listenInBrowser() {
    var r = new Rec();
    r.lang = lang === "ru" ? "ru-RU" : "uz-UZ";
    r.interimResults = false; r.maxAlternatives = 1;
    btn.classList.add("is-on"); say(M.listening, true);
    r.onresult = function (e) {
      var text = e.results[0][0].transcript;
      var fd = new FormData(); fd.append("text", text); fd.append("page", location.pathname);
      say(M.thinking, true); post("/ovoz/matn", fd);
    };
    r.onerror = function (e) { say(e.error === "not-allowed" ? M.mic_denied : M.not_understood); };
    r.onend = function () { btn.classList.remove("is-on"); };
    r.start();
  }

  function post(url, body) {
    fetch(url, { method: "POST", body: body, headers: { "X-CSRFToken": csrf }, credentials: "same-origin" })
      .then(function (res) { return res.json().then(function (d) { return { ok: res.ok, d: d }; }); })
      .then(function (r) { if (!r.ok) { say(r.d.error || M.error); return; } act(r.d); })
      .catch(function () { say(M.error); });
  }

  function act(d) {
    var heard = d.text ? M.heard.replace("{text}", d.text) + " " : "";
    if (d.action === "go" && d.url && d.url.charAt(0) === "/") {
      var name = M.names[d.command] || "";
      if (d.confident) { say(heard + "→ " + name, true); window.location.assign(d.url); return; }
      pendingUrl = d.url;
      document.querySelector("[data-voice-question]").textContent = M.did_you_mean.replace("{name}", name);
      say(""); open(confirmDlg); return;
    }
    if (d.action === "next" || d.action === "back") {
      var link = document.querySelector(d.action === "next" ? "[data-voice-next]" : "[data-voice-prev]");
      if (link) window.location.assign(link.href); else if (d.action === "back") history.back();
      return;
    }
    if (d.action === "search") {
      window.location.assign("/bozor/?q=" + encodeURIComponent(d.q || "")); return;
    }
    if (d.action === "help") { say(""); open(help); return; }
    if (d.action === "read") { readPage(); return; }
    if (d.action === "calc_fill" || d.action === "calc_submit") {
      var form = document.querySelector('form[action="/kalkulyator/"]');
      if (!form) return;
      Object.keys(d.fields || {}).forEach(function (k) {
        var input = form.querySelector('[name="' + k + '"]');
        if (input) { input.value = d.fields[k]; input.classList.add("voice-filled"); }
      });
      if (d.action === "calc_fill") say(heard + M.filled, true);
      if (d.action === "calc_submit" || d.submit) form.querySelector('button[type="submit"]').click();
      return;
    }
    say(heard + M.not_understood);
  }

  // Reading aloud: Azure voice from our server if configured, otherwise the browser's voice for the language.
  function readPage() {
    var main = document.querySelector(".vtext-body") || document.querySelector("main");
    var text = (document.querySelector("h1") ? document.querySelector("h1").innerText + ". " : "") + (main ? main.innerText : "");
    text = text.replace(/\s+/g, " ").slice(0, 2400);
    if (btn.getAttribute("data-tts") === "azure") {
      var fd = new FormData(); fd.append("text", text);
      fetch("/ovoz/oqish", { method: "POST", body: fd, headers: { "X-CSRFToken": csrf }, credentials: "same-origin" })
        .then(function (res) { if (!res.ok) throw new Error(); return res.blob(); })
        .then(function (b) { var a = new Audio(URL.createObjectURL(b)); a.play(); say(""); })
        .catch(function () { browserSpeak(text); });
      return;
    }
    browserSpeak(text);
  }
  function browserSpeak(text) {
    if (!window.speechSynthesis) { say(M.no_tts); return; }
    var want = lang === "ru" ? "ru" : "uz";
    var voice = speechSynthesis.getVoices().filter(function (v) { return v.lang && v.lang.toLowerCase().indexOf(want) === 0; })[0];
    if (!voice) { say(M.no_tts); return; }
    var u = new SpeechSynthesisUtterance(text); u.voice = voice; u.lang = voice.lang;
    speechSynthesis.cancel(); speechSynthesis.speak(u);
  }
})();
