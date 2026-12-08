// 이관우 플래너 자료실 — 주제 필터 · 키워드 검색 · 맨 위로
(function () {
  "use strict";

  var grid = document.getElementById("post-list");
  if (grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".post-card"));
    var chips = Array.prototype.slice.call(document.querySelectorAll(".chip"));
    var input = document.getElementById("q");
    var empty = document.getElementById("empty");
    var count = document.getElementById("result-count");
    var active = "all";

    function norm(s) {
      return (s || "").toLowerCase().replace(/\s+/g, " ");
    }

    function apply() {
      var q = norm(input ? input.value : "").trim();
      var terms = q ? q.split(" ").filter(Boolean) : [];
      var shown = 0;
      cards.forEach(function (card) {
        var cat = card.getAttribute("data-cat");
        var hay = norm(card.getAttribute("data-keywords") + " " + card.textContent);
        var okCat = active === "all" || cat === active;
        var okText = terms.every(function (t) { return hay.indexOf(t) !== -1; });
        var show = okCat && okText;
        card.style.display = show ? "" : "none";
        if (show) shown++;
      });
      if (empty) empty.classList.toggle("on", shown === 0);
      if (count) {
        count.textContent = shown === cards.length
          ? "전체 " + cards.length + "편"
          : shown + "편 표시 중 (전체 " + cards.length + "편)";
      }
    }

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        active = chip.getAttribute("data-cat");
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        apply();
      });
    });

    if (input) {
      var timer = null;
      input.addEventListener("input", function () {
        window.clearTimeout(timer);
        timer = window.setTimeout(apply, 90);
      });
      input.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { input.value = ""; apply(); }
      });
    }

    // 주소에 ?cat=1 이 있으면 그 주제로 시작
    var m = /[?&]cat=(\d)/.exec(window.location.search);
    if (m) {
      var target = chips.filter(function (c) { return c.getAttribute("data-cat") === m[1]; })[0];
      if (target) {
        active = m[1];
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === target ? "true" : "false"); });
      }
    }
    apply();
  }

  // 맨 위로
  var toTop = document.getElementById("to-top");
  if (toTop) {
    window.addEventListener("scroll", function () {
      toTop.classList.toggle("on", window.scrollY > 700);
    }, { passive: true });
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
})();
