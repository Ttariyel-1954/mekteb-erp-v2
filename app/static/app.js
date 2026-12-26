(function () {
  "use strict";

  var body = document.body;
  var toggle = document.querySelector("[data-sidebar-toggle]");
  var closers = document.querySelectorAll("[data-sidebar-close]");

  function setSidebar(open) {
    body.classList.toggle("sidebar-open", open);
    if (toggle) toggle.setAttribute("aria-expanded", open ? "true" : "false");
  }

  if (toggle) {
    toggle.addEventListener("click", function () {
      setSidebar(!body.classList.contains("sidebar-open"));
    });
  }
  closers.forEach(function (el) {
    el.addEventListener("click", function () { setSidebar(false); });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") setSidebar(false);
  });
})();
