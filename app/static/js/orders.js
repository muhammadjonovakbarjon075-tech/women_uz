// Buyurtma: "AI bilan aniqroq yozish" — sends the draft to our server, puts the suggestion into the textarea.
(function () {
  "use strict";
  var box = document.querySelector("[data-order-ai]");
  if (!box) return;
  var btn = box.querySelector("button"), status = box.querySelector("[data-order-ai-status]");
  var form = box.closest("form");
  var csrf = (document.querySelector('meta[name="csrf-token"]') || {}).content || "";
  btn.addEventListener("click", function () {
    var fd = new FormData();
    ["title", "description", "category"].forEach(function (k) { var el = form.elements[k]; fd.append(k, el ? el.value : ""); });
    btn.disabled = true; status.textContent = "…";
    fetch("/buyurtmalar/ai-tavsif", { method: "POST", body: fd, headers: { "X-CSRFToken": csrf }, credentials: "same-origin" })
      .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (r) {
        if (!r.ok || !r.d.description) { status.textContent = r.d.error || box.getAttribute("data-error"); return; }
        form.elements.description.value = r.d.description;
        status.textContent = "✓";
        form.elements.description.focus();
      })
      .catch(function () { status.textContent = box.getAttribute("data-error"); })
      .finally(function () { btn.disabled = false; });
  });
})();
