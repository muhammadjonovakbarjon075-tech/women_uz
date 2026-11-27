// AI chat: streaming answers (SSE over fetch), voice input (uz-UZ) with graceful fallback.
// Model output is ALWAYS inserted as text (never innerHTML). Only known internal paths become links.
(function () {
  var INTERNAL = /(\/(?:akademiya|buyurtmalar|kalkulyator|ai|bolim\/[a-z-]+)\/?)(?![\w/])/g;

  function linkify(el) {
    var text = el.textContent;
    el.textContent = "";
    var last = 0, m;
    INTERNAL.lastIndex = 0;
    while ((m = INTERNAL.exec(text))) {
      el.appendChild(document.createTextNode(text.slice(last, m.index)));
      var a = document.createElement("a");
      a.href = m[1];
      a.textContent = m[1];
      el.appendChild(a);
      last = m.index + m[1].length;
    }
    el.appendChild(document.createTextNode(text.slice(last)));
  }

  document.querySelectorAll("[data-linkify]").forEach(linkify);

  var form = document.querySelector("[data-chat-form]");
  if (!form) return;
  var log = document.querySelector("[data-chat-log]");
  var input = form.querySelector("textarea");
  var sendBtn = form.querySelector("button[type=submit]");
  var status = form.querySelector("[data-chat-status]");
  var usage = document.querySelector("[data-usage]");
  var d = form.dataset;

  function addMessage(role, text) {
    var wrap = document.createElement("div");
    wrap.className = "msg " + (role === "user" ? "msg--user" : "msg--bot");
    var who = document.createElement("p");
    who.className = "msg-who";
    who.textContent = role === "user" ? d.tYou : d.tBot;
    var body = document.createElement("div");
    body.className = "msg-text";
    body.textContent = text || "";
    wrap.appendChild(who);
    wrap.appendChild(body);
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
    return body;
  }

  function addNote(text) {
    var p = document.createElement("p");
    p.className = "msg-note";
    p.textContent = text;
    log.appendChild(p);
  }

  function bumpUsage() {
    if (!usage) return;
    var used = parseInt(usage.dataset.used, 10) + 1;
    usage.dataset.used = used;
    usage.textContent = d.tUsed.replace("{used}", used).replace("{limit}", usage.dataset.limit);
  }

  function setBusy(busy) {
    sendBtn.disabled = busy;
    input.disabled = busy;
    status.textContent = busy ? d.tThinking : "";
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var text = input.value.trim();
    if (!text) return;
    addMessage("user", text);
    input.value = "";
    setBusy(true);
    var answer = null;

    fetch(d.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-CSRFToken": d.csrf },
      body: JSON.stringify({ message: text, conversation_id: d.conversation || null }),
    }).then(function (resp) {
      var ctype = resp.headers.get("Content-Type") || "";
      if (!resp.ok || ctype.indexOf("text/event-stream") === -1) {
        return resp.json().catch(function () { return {}; }).then(function (j) {
          addNote(j.error || d.tUnavailable);
        });
      }
      bumpUsage();
      var reader = resp.body.getReader();
      var decoder = new TextDecoder();
      var buffer = "";

      function handle(block) {
        var event = "message", data = "";
        block.split("\n").forEach(function (line) {
          if (line.indexOf("event:") === 0) event = line.slice(6).trim();
          else if (line.indexOf("data:") === 0) data += line.slice(5).trim();
        });
        if (!data) return;
        var payload = JSON.parse(data);
        if (event === "meta") {
          d.conversation = payload.conversation_id;
          if (history.replaceState) history.replaceState(null, "", "?suhbat=" + payload.conversation_id);
        } else if (event === "delta") {
          if (!answer) answer = addMessage("bot", "");
          answer.textContent += payload.text;
          log.scrollTop = log.scrollHeight;
        } else if (event === "done") {
          if (answer) linkify(answer);
          if (payload.notice) addNote(payload.notice);
          (payload.notes || []).forEach(addNote);
        } else if (event === "error") {
          addNote(payload.message);
        }
      }

      function pump() {
        return reader.read().then(function (r) {
          if (r.done) return;
          buffer += decoder.decode(r.value, { stream: true });
          var parts = buffer.split("\n\n");
          buffer = parts.pop();
          parts.forEach(handle);
          return pump();
        });
      }
      return pump();
    }).catch(function () {
      addNote(d.tUnavailable);
    }).then(function () {
      setBusy(false);
      input.focus();
    });
  });

  input.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
      e.preventDefault();
      form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit"));
    }
  });

  // Voice input: Web Speech API. Shown only where supported; uz-UZ recognition quality depends on the browser.
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var mic = form.querySelector("[data-mic]");
  var micNote = form.querySelector("[data-mic-note]");
  if (!Recognition) {
    status.textContent = "";
    return;
  }
  mic.hidden = false;
  micNote.hidden = false;
  var rec = new Recognition();
  rec.lang = "uz-UZ";
  rec.interimResults = true;
  rec.maxAlternatives = 1;
  var listening = false, base = "";

  mic.addEventListener("click", function () {
    if (listening) { rec.stop(); return; }
    base = input.value ? input.value.trim() + " " : "";
    try { rec.start(); } catch (err) { status.textContent = d.tMicError; }
  });
  rec.onstart = function () { listening = true; mic.classList.add("is-on"); status.textContent = d.tListening; };
  rec.onend = function () { listening = false; mic.classList.remove("is-on"); if (status.textContent === d.tListening) status.textContent = ""; input.focus(); };
  rec.onerror = function (ev) {
    status.textContent = ev.error === "language-not-supported" || ev.error === "service-not-allowed"
      ? d.tMicUnsupported : d.tMicError;
  };
  rec.onresult = function (ev) {
    var text = "";
    for (var i = 0; i < ev.results.length; i++) text += ev.results[i][0].transcript;
    input.value = base + text;
  };
})();
