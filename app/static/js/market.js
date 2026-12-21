// Hunarmand bozori form: preview chosen photos and shrink big phone photos before upload,
// so 2-3 camera photos fit and upload fast on a slow mobile network. Works without JS too.
(function () {
  var input = document.getElementById("f-photos");
  if (!input) return;
  var form = input.form;
  var max = parseInt(input.getAttribute("data-max") || "3", 10);
  var list = document.createElement("ul");
  list.className = "product-thumbs product-thumbs--new";
  list.setAttribute("aria-live", "polite");
  input.insertAdjacentElement("afterend", list);
  var note = document.getElementById("photos-count");

  input.addEventListener("change", function () {
    list.innerHTML = "";
    var files = Array.prototype.slice.call(input.files || []);
    files.slice(0, max).forEach(function (f) {
      var li = document.createElement("li");
      var img = document.createElement("img");
      img.alt = "";
      img.width = 72; img.height = 72;
      img.src = URL.createObjectURL(f);
      li.appendChild(img);
      list.appendChild(li);
    });
    if (note) note.hidden = files.length <= max;
  });

  function shrink(file) {
    if (!window.createImageBitmap || !/^image\/(jpeg|png|webp)$/.test(file.type) || file.size < 1.5 * 1024 * 1024) {
      return Promise.resolve(file);
    }
    return createImageBitmap(file, { imageOrientation: "from-image" }).then(function (bmp) {
      var side = 1600, scale = Math.min(1, side / Math.max(bmp.width, bmp.height));
      var c = document.createElement("canvas");
      c.width = Math.round(bmp.width * scale); c.height = Math.round(bmp.height * scale);
      c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
      return new Promise(function (resolve) {
        c.toBlob(function (blob) {
          resolve(blob ? new File([blob], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" }) : file);
        }, "image/jpeg", 0.85);
      });
    }).catch(function () { return file; });
  }

  var ready = false;
  form.addEventListener("submit", function (e) {
    if (ready || !input.files || !input.files.length || typeof DataTransfer === "undefined") return;
    e.preventDefault();
    var files = Array.prototype.slice.call(input.files);
    Promise.all(files.map(shrink)).then(function (out) {
      try {
        var dt = new DataTransfer();
        out.forEach(function (f) { dt.items.add(f); });
        input.files = dt.files;
      } catch (err) { /* keep the original files */ }
      ready = true;
      form.submit();
    });
  });
})();
