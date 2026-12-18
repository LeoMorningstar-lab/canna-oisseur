// Loaded as a plain script in <head> so saved theme and text size apply before the page draws.
(function () {
  try {
    var p = JSON.parse(localStorage.getItem("co_prefs") || "{}");
    var r = document.documentElement;
    if (p.theme && p.theme !== "auto") r.setAttribute("data-theme", p.theme);
    if (p.text) r.setAttribute("data-text", p.text);
    if (p.motion) r.setAttribute("data-motion", p.motion);
  } catch (e) {
    /* storage blocked: defaults apply */
  }
})();
