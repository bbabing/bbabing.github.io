// 이관우 플래너 — 내 보험료 누수 1분 셀프 진단
// 5문항 라디오 선택 → 항목별 점검 포인트 표시 + 누수 신호/확인 필요 집계.
// 어떤 값도 서버로 보내거나 브라우저에 저장하지 않는다(메모리에서만 계산).
(function () {
  "use strict";

  var form = document.getElementById("diag-form");
  if (!form) return;

  var fieldsets = Array.prototype.slice.call(form.querySelectorAll(".diag-q"));
  var doneEl = document.getElementById("diag-done");
  var leakEl = document.getElementById("diag-leak");
  var checkEl = document.getElementById("diag-check");
  var listEl = document.getElementById("diag-result-list");
  var emptyEl = document.getElementById("diag-result-empty");
  var titleEl = document.getElementById("diag-result-title");
  var progressEl = document.getElementById("diag-progress");
  var progressBar = document.getElementById("diag-progress-bar");
  var progressText = document.getElementById("diag-progress-text");
  var progressTrack = document.getElementById("diag-progress-track");
  var totalQ = fieldsets.length || 5;

  function firstSentence(text) {
    if (!text) return "";
    var i = text.indexOf(". ");
    var head = i > 20 ? text.slice(0, i + 1) : text;
    if (head.length > 110) head = head.slice(0, 108).replace(/[,、]\s*$/, "") + "…";
    return head;
  }

  function update() {
    var answered = 0, leaks = 0, checks = 0;
    var items = [];

    fieldsets.forEach(function (fs) {
      var picked = fs.querySelector('input[type="radio"]:checked');
      // 선택되지 않은 문항의 포인트는 접는다
      Array.prototype.forEach.call(fs.querySelectorAll(".diag-point"), function (p) {
        p.classList.toggle("on", !!picked && p.getAttribute("data-idx") === picked.value);
      });
      if (!picked) return;
      answered++;
      var signal = picked.getAttribute("data-signal");
      if (signal === "leak") leaks++;
      if (signal === "check") checks++;
      if (signal === "ok") return;

      var point = fs.querySelector('.diag-point[data-idx="' + picked.value + '"]');
      var raw = point ? point.querySelectorAll("p") : [];
      var body = raw.length > 1 ? raw[1].textContent : "";
      var li = document.createElement("li");
      li.className = signal === "leak" ? "leak" : "";
      var strong = document.createElement("strong");
      strong.textContent = fs.getAttribute("data-title") || "점검 항목";
      li.appendChild(strong);
      li.appendChild(document.createTextNode(" — " + firstSentence(body)));
      items.push(li);
    });

    if (doneEl) doneEl.textContent = String(answered);
    if (leakEl) leakEl.textContent = String(leaks);
    if (checkEl) checkEl.textContent = String(checks);

    var pct = Math.round((answered / totalQ) * 100);
    if (progressBar) progressBar.style.width = pct + "%";
    if (progressText) progressText.textContent = answered + " / " + totalQ + " 문항";
    if (progressTrack) progressTrack.setAttribute("aria-valuenow", String(answered));
    if (progressEl) progressEl.classList.toggle("is-done", answered >= totalQ);

    if (listEl) {
      listEl.textContent = "";
      items.forEach(function (li) { listEl.appendChild(li); });
    }

    if (emptyEl) {
      if (answered === 0) {
        emptyEl.textContent = "문항을 하나 골라 보세요. 고른 항목의 점검 포인트가 바로 표시됩니다.";
        emptyEl.classList.remove("off");
      } else if (items.length === 0) {
        emptyEl.textContent = "선택하신 범위에서는 누수 신호가 뚜렷하게 보이지 않습니다. 진단은 방향일 뿐, 실제 보장과 지급 조건은 증권과 약관으로 확인해야 합니다.";
        emptyEl.classList.remove("off");
      } else {
        emptyEl.classList.add("off");
      }
    }

    if (titleEl) {
      titleEl.textContent = items.length
        ? "지금 확인할 점검 포인트 " + items.length + "개"
        : "점검 포인트가 여기에 모입니다";
    }
  }

  form.addEventListener("change", function (e) {
    if (e.target && e.target.type === "radio") update();
  });

  // 결과로 바로 넘어가는 링크(다른 페이지의 #diagnose, #diag-summary)를 위해
  // 응답이 3개 이상이면 요약 카드로 부드럽게 이동할 수 있게 둔다.
  update();
})();
