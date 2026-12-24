/* ==========================================================================
   Məktəb ERP — Dərs səhifələri üçün JS
   Fayl: dersler/assets/ders.js
   Nə edir:
     1) Yuxarıdakı oxu xəttini hərəkət etdirir.
     2) Kod bloklarına "Kopyala" düyməsi vasitəsilə kopyalama verir.
     3) Yan paneldə aktiv bölməni işıqlandırır.
     4) Mobil ekranda menyunu açıb-bağlayır.
     5) "Yuxarı" düyməsini göstərir.
   ========================================================================== */

(() => {
  "use strict";

  const progress = document.getElementById("progress");
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("overlay");
  const menuToggle = document.getElementById("menuToggle");
  const toTop = document.getElementById("toTop");

  /* ----------------------------------------------------------------------
     1. Oxu xətti və "Yuxarı" düyməsi
     ---------------------------------------------------------------------- */
  const updateScrollUi = () => {
    const doc = document.documentElement;
    const max = doc.scrollHeight - doc.clientHeight;
    const ratio = max > 0 ? doc.scrollTop / max : 0;
    if (progress) progress.style.width = `${Math.min(100, Math.max(0, ratio * 100))}%`;
    if (toTop) toTop.classList.toggle("show", doc.scrollTop > 650);
  };

  document.addEventListener("scroll", updateScrollUi, { passive: true });
  window.addEventListener("resize", updateScrollUi);
  updateScrollUi();

  if (toTop) {
    toTop.addEventListener("click", (event) => {
      event.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* ----------------------------------------------------------------------
     2. Mobil menyu
     ---------------------------------------------------------------------- */
  const closeMenu = () => {
    document.body.classList.remove("menu-open");
    if (sidebar) sidebar.classList.remove("open");
    if (overlay) overlay.classList.remove("open");
  };

  const openMenu = () => {
    document.body.classList.add("menu-open");
    if (sidebar) sidebar.classList.add("open");
    if (overlay) overlay.classList.add("open");
  };

  if (menuToggle) {
    menuToggle.addEventListener("click", () => {
      if (sidebar && sidebar.classList.contains("open")) closeMenu();
      else openMenu();
    });
  }
  if (overlay) overlay.addEventListener("click", closeMenu);
  if (sidebar) {
    sidebar.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", closeMenu);
    });
  }

  /* ----------------------------------------------------------------------
     3. Aktiv bölməni yan paneldə işıqlandır
     ---------------------------------------------------------------------- */
  const tocLinks = Array.from(document.querySelectorAll("#toc a[href^='#']"));
  const sections = Array.from(document.querySelectorAll("main section[id]"));

  const setActiveSection = () => {
    if (!sections.length) return;
    const marker = window.scrollY + 130;
    let current = sections[0].id;
    for (const section of sections) {
      if (section.offsetTop <= marker) current = section.id;
    }
    tocLinks.forEach((link) => {
      const isActive = link.getAttribute("href") === `#${current}`;
      link.classList.toggle("active", isActive);
      if (isActive) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  };

  document.addEventListener("scroll", setActiveSection, { passive: true });
  window.addEventListener("resize", setActiveSection);
  setActiveSection();

  /* ----------------------------------------------------------------------
     4. Kod bloklarını kopyala
     ---------------------------------------------------------------------- */
  const copyText = async (text) => {
    // Müasir brauzerlərdə Clipboard API
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (error) {
      // Aşağıdakı ehtiyat üsula keçirik.
    }

    // Köhnə brauzerlər və file:// səhifələri üçün ehtiyat üsul
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.top = "-1000px";
    area.style.left = "-1000px";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch (error) {
      ok = false;
    }
    document.body.removeChild(area);
    return ok;
  };

  document.querySelectorAll(".copy-btn").forEach((button) => {
    button.addEventListener("click", async () => {
      const block = button.closest(".codeblock");
      const code = block ? block.querySelector("pre code") : null;
      if (!code) return;

      // textContent boşluqları və sətir sərhədlərini olduğu kimi saxlayır.
      const text = code.textContent.replace(/\n$/, "");
      const ok = await copyText(text);
      const oldLabel = button.textContent;

      button.textContent = ok ? "Kopyalandı ✓" : "Kopyalanmadı";
      button.classList.toggle("ok", ok);
      if (ok) button.setAttribute("aria-live", "polite");

      window.setTimeout(() => {
        button.textContent = oldLabel;
        button.classList.remove("ok");
      }, 1800);
    });
  });

})();
