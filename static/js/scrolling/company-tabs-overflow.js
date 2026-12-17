// แท็บบริษัท (#myTab): แสดงแถวเดียวเท่าที่ความกว้างพอ แท็บที่เหลือย้ายไปไว้ใน dropdown "เพิ่มเติม"
// ถ้าบริษัทที่เลือกอยู่อยู่ใน dropdown ปุ่ม "เพิ่มเติม" จะเป็นสถานะ active
(function () {
  function init() {
    const nav = document.getElementById("myTab");
    if (!nav) return;
    const more = nav.querySelector(".company-tabs-more");
    const toggle = more.querySelector(".dropdown-toggle");
    const menu = more.querySelector(".dropdown-menu");
    const count = more.querySelector(".company-tabs-count");
    // จำลำดับและ class เดิมของแท็บไว้ ใช้ตอนย้ายกลับมาแสดงในแถว
    const tabs = Array.from(nav.querySelectorAll(":scope > a.nav-link"));
    tabs.forEach(function (tab) {
      tab.dataset.tabClass = tab.className;
      tab.style.whiteSpace = "nowrap";
    });
    // บังคับแถวเดียว (ไม่พึ่งไฟล์ CSS เผื่อเบราว์เซอร์ยังแคชไฟล์เก่า)
    nav.style.flexWrap = "nowrap";

    // ล้น = รายการสุดท้ายในแถวเกินขอบขวา หรือถูกตัดลงบรรทัดใหม่
    // (ไม่ใช้ scrollWidth เพราะเมนู dropdown ที่เปิดอยู่จะถูกนับรวมด้วย)
    function overflowing() {
      const rowItems = Array.from(nav.children).filter(function (el) {
        return !el.classList.contains("d-none");
      });
      if (rowItems.length === 0) return false;
      const first = rowItems[0].getBoundingClientRect();
      const last = rowItems[rowItems.length - 1].getBoundingClientRect();
      // ขอบขวาที่ใช้ได้ = ขอบขวาของแถบ ลบ padding ด้านขวา
      const limit = nav.getBoundingClientRect().right - parseFloat(getComputedStyle(nav).paddingRight || 0);
      // ตกบรรทัด = รายการสุดท้ายอยู่ใต้รายการแรกทั้งตัว (ปุ่มกลมเตี้ยกว่าแท็บ เทียบ top ตรง ๆ ไม่ได้)
      return last.right > limit + 1 || last.top >= first.bottom;
    }

    function layout() {
      // คืนทุกแท็บกลับเข้าแถวก่อน แล้วค่อยวัดใหม่
      tabs.forEach(function (tab) {
        tab.className = tab.dataset.tabClass;
        nav.insertBefore(tab, more);
      });
      menu.replaceChildren();
      setOpen(false);
      more.classList.add("d-none");
      toggle.classList.remove("active");
      if (!overflowing()) return;

      more.classList.remove("d-none");
      count.textContent = "0";
      // ย้ายแท็บท้ายสุดเข้า dropdown ไปเรื่อย ๆ จนแถวเดียวพอดีความกว้าง
      for (let i = tabs.length - 1; i >= 0 && overflowing(); i--) {
        const tab = tabs[i];
        const li = document.createElement("li");
        tab.className = tab.dataset.tabClass
          .replace(/\bnav-item\b|\bnav-link\b/g, "")
          .trim() + " dropdown-item";
        li.appendChild(tab);
        menu.insertBefore(li, menu.firstChild);
        // อัปเดตตัวเลข/สถานะปุ่มก่อนวัดรอบถัดไป เพราะตัวเลข (เช่น 9 → 10) และตัวหนาทำให้ปุ่มกว้างขึ้น
        count.textContent = menu.children.length;
        if (tab.classList.contains("active")) {
          toggle.classList.add("active");
        }
      }
    }

    // เปิด/ปิด dropdown เอง ไม่ใช้ data-bs-toggle="dropdown"
    // เพราะหน้านี้โหลด Bootstrap 2 ชุด คลิกครั้งเดียวจะถูกสั่ง toggle 2 รอบ (เปิดแล้วปิดทันที)
    function setOpen(open) {
      menu.classList.toggle("show", open);
      toggle.classList.toggle("show", open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      // จัดเมนูชิดขวาใต้ปุ่ม
      menu.style.position = "absolute";
      menu.style.top = "100%";
      menu.style.right = "0";
      menu.style.left = "auto";
    }
    toggle.addEventListener("click", function (e) {
      e.preventDefault();
      setOpen(!menu.classList.contains("show"));
    });
    document.addEventListener("click", function (e) {
      if (!more.contains(e.target)) setOpen(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setOpen(false);
    });

    let timer;
    let lastWidth = -1;
    // จัดใหม่เฉพาะเมื่อความกว้างเปลี่ยนจริง (กันเมนูที่เปิดอยู่ถูกปิดเมื่อ scrollbar โผล่)
    function relayout(force) {
      clearTimeout(timer);
      timer = setTimeout(function () {
        const width = nav.parentElement.clientWidth;
        if (force !== true && width === lastWidth) return;
        lastWidth = width;
        layout();
      }, 100);
    }

    lastWidth = nav.parentElement.clientWidth;
    layout();
    window.addEventListener("resize", relayout);
    window.addEventListener("load", function () { relayout(true); });
    // ตอนแท็บเบราว์เซอร์ถูกซ่อน ResizeObserver อาจไม่ทำงาน กลับมาแสดงแล้ววัดใหม่
    document.addEventListener("visibilitychange", function () {
      if (!document.hidden) relayout(true);
    });
    // ฟอนต์โหลดเสร็จทีหลัง ความกว้างแท็บเปลี่ยน ต้องวัดใหม่
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { relayout(true); });
    }
    // sidebar ยุบ/ขยาย ทำให้ความกว้างเปลี่ยนโดยไม่มี resize event ของ window
    if (window.ResizeObserver) {
      new ResizeObserver(relayout).observe(nav.parentElement);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
