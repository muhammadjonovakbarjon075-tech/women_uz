// Runs before first paint to avoid a light/dark flash. Kept tiny and blocking on purpose.
(function () {
  var d = document.documentElement;
  d.classList.remove("no-js");
  try {
    var saved = localStorage.getItem("theme");
    if (saved === "light" || saved === "dark") d.setAttribute("data-theme", saved);
  } catch (e) { /* storage blocked: follow system theme */ }
})();
