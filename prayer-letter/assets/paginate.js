/* 기도편지 쪽 나누기
   #src 안의 블록(인사말, 소식, 기도제목...)을 A4 쪽에 차례로 채우고,
   넘치면 문단 단위(필요하면 문장 중간)로 잘라 다음 쪽으로 넘깁니다. */
(function () {
  "use strict";

  var pagesEl, body, pageCount = 0;

  function newPage(first) {
    var tpl = document.getElementById(first ? "tpl-first" : "tpl-page");
    var page = tpl.content.firstElementChild.cloneNode(true);
    pagesEl.appendChild(page);
    pageCount += 1;
    body = page.querySelector(".body");
    return page;
  }

  function fits() {
    return body.scrollHeight <= body.clientHeight + 1 && body.scrollWidth <= body.clientWidth + 1;
  }

  // block 을 넣기 전, 현재 쪽에 남은 공간 비율
  function freeRatio(block) {
    var prev = block.previousElementSibling;
    if (!prev) return 1;
    var top = body.getBoundingClientRect().top;
    var used = prev.getBoundingClientRect().bottom - top;
    return 1 - used / body.clientHeight;
  }

  function isEmptyBody() {
    return body.children.length === 0;
  }

  function moveBack(fromFlow, toFlow) {
    while (fromFlow.firstChild) toFlow.appendChild(fromFlow.firstChild);
  }

  // 문단 하나를 단어 단위로 잘라 앞부분만 현재 쪽에 남김
  function splitParagraph(flow, para) {
    var words = para.textContent.split(/(\s+)/);
    if (words.length < 6) return false;
    var head = document.createElement("p");
    head.className = para.className;
    flow.appendChild(head);
    var lo = 0, hi = words.length, best = 0;
    while (lo <= hi) {
      var mid = (lo + hi) >> 1;
      head.textContent = words.slice(0, mid).join("");
      if (fits()) { best = mid; lo = mid + 1; } else { hi = mid - 1; }
    }
    // 너무 짧게(두 줄 미만) 남으면 통째로 넘김
    head.textContent = words.slice(0, best).join("");
    if (best < 8 || head.getClientRects().length === 0 || head.offsetHeight < parseFloat(getComputedStyle(head).lineHeight) * 1.9) {
      flow.removeChild(head);
      return false;
    }
    para.textContent = words.slice(best).join("").replace(/^\s+/, "");
    head.classList.add("split-head");
    para.classList.add("split-tail");
    return true;
  }

  // 블록이 넘치면 뒷부분을 떼어 낸 '이어지는 블록'을 돌려줌 (못 자르면 null)
  function trySplit(block) {
    var flow = block.querySelector(".flow");
    if (!flow) return null;
    var rest = block.cloneNode(true);
    rest.classList.add("cont");
    var restFlow = rest.querySelector(".flow");
    restFlow.innerHTML = "";

    // (예전: 사진을 글 뒤에 두는 배치용. 지금은 사진이 항상 글 앞이라 쓰지 않음)
    var media = block.querySelector(".sec-media");
    var hidMedia = false;
    if (false && media) {
      media.style.display = "none";
      hidMedia = true;
    }

    while (!fits() && flow.children.length > 0) {
      restFlow.insertBefore(flow.lastElementChild, restFlow.firstChild);
    }
    var first = restFlow.firstElementChild;
    if (first && first.tagName === "P" && !first.classList.contains("sign")) {
      splitParagraph(flow, first);
    }
    // 소제목(기도제목 묶음 제목)만 덩그러니 남지 않게
    while (flow.lastElementChild && flow.lastElementChild.classList.contains("ghead")) {
      restFlow.insertBefore(flow.lastElementChild, restFlow.firstChild);
    }
    if (flow.children.length === 0) {
      moveBack(restFlow, flow);
      if (hidMedia) media.style.display = "";
      return null;
    }
    if (hidMedia) {
      media.remove();
      rest.classList.add("keep-media");
      return rest;
    }
    if (restFlow.children.length === 0) return null;
    return rest;
  }

  function place(block, depth) {
    depth = depth || 0;
    body.appendChild(block);
    if (fits()) return;

    if (block.dataset.split) {
      var rest = trySplit(block);
      if (rest) {
        newPage(false);
        place(rest, depth + 1);
        return;
      }
    }
    // 쪽에 빈 공간이 많이 남으면, 다음 쪽으로 넘기기 전에 사진을 줄여서 넣어 봄
    if (block.classList.contains("sec") && body.children.length > 1 && freeRatio(block) > 0.3) {
      for (var q = 1; q <= 2; q++) {
        block.dataset.squeeze = String(q);
        if (fits()) return;
        var restQ = trySplit(block);
        if (restQ) { newPage(false); place(restQ, depth + 1); return; }
      }
      delete block.dataset.squeeze;
    }
    if (!isEmptyBody() && body.children.length > 1) {
      body.removeChild(block);
      newPage(false);
      place(block, depth + 1);
      return;
    }
    // 빈 쪽에도 안 들어감: 사진을 줄여 봄
    for (var s = 1; s <= 2 && !fits(); s++) block.dataset.squeeze = String(s);
    if (!fits() && block.dataset.split) {
      var rest2 = trySplit(block);
      if (rest2) { newPage(false); place(rest2, depth + 1); }
    }
  }

  function layoutOnce(srcHTML) {
    var src = document.getElementById("src");
    src.innerHTML = srcHTML;
    pagesEl.innerHTML = "";
    pageCount = 0;
    var blocks = Array.prototype.slice.call(src.children);
    newPage(true);
    blocks.forEach(function (b) { place(b, 0); });
    // 마지막 쪽이 비어 있으면 제거
    var pages = pagesEl.querySelectorAll(".page");
    var last = pages[pages.length - 1];
    if (last && last.querySelector(".body").children.length === 0 && pages.length > 1) last.remove();
    return pagesEl.querySelectorAll(".page").length;
  }

  function setLevel(lv) {
    for (var i = 0; i <= 5; i++) document.body.classList.remove("dens-" + i);
    document.body.classList.add("dens-" + lv);
  }

  // 글 양에 맞춰 촘촘함 단계(0~5)를 고름: 쪽수가 가장 적게 나오는 단계 중 가장 여유로운 것
  function run() {
    pagesEl = document.getElementById("pages");
    var srcHTML = document.getElementById("src").innerHTML;
    var counts = [];
    for (var lv = 0; lv <= 5; lv++) {
      setLevel(lv);
      counts.push(layoutOnce(srcHTML));
    }
    // 2쪽에 들어가면 2쪽으로 (가장 적은 쪽수 중 글씨가 가장 큰 단계)
    // 3쪽 이상이면 사진·글씨를 너무 줄이지 않도록 단계 0~3 안에서 고름 (최대 4쪽까지)
    var best = Math.min.apply(null, counts);
    var roomy = Math.min.apply(null, counts.slice(0, 4));
    if (best > 2 && roomy <= 4) best = roomy;
    var chosen = counts.indexOf(best);
    setLevel(chosen);
    var n = layoutOnce(srcHTML);
    var pages = pagesEl.querySelectorAll(".page");
    pages.forEach(function (p, i) {
      var el = p.querySelector(".pno");
      if (el) el.textContent = (i + 1) + " / " + pages.length;
    });
    document.body.setAttribute("data-level", String(chosen));
    document.body.setAttribute("data-counts", counts.join(","));
    document.body.setAttribute("data-pages", String(n));
    document.body.setAttribute("data-ready", "1");
  }

  function start() {
    var imgs = Array.prototype.slice.call(document.images);
    var waitImgs = Promise.all(imgs.map(function (im) {
      return im.complete ? Promise.resolve() : new Promise(function (r) { im.onload = im.onerror = r; });
    }));
    var waitFonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    // 글꼴을 실제로 불러오도록 한 번씩 요청
    var fams = ["Pretendard", "NanumMyeongjo", "GowunBatang", "GowunDodum", "NanumPenScript", "BlackHanSans"];
    var loads = [];
    if (document.fonts && document.fonts.load) {
      fams.forEach(function (f) {
        loads.push(document.fonts.load("400 12px " + f, "가나다").catch(function () {}));
        loads.push(document.fonts.load("700 12px " + f, "가나다").catch(function () {}));
      });
    }
    Promise.all([waitImgs, waitFonts].concat(loads)).then(run, run);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
