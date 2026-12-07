/* ÈNVOQUE PRIVATE TREATY GUIDE: THE JOURNEY (scroll engine)
   Pinned-beat routine shared with the Auction journey. New here: the ink line (pencil that firms as you prepare and turns to ink at Exchange). */
(() => {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => r ? [...r.querySelectorAll(s)] : [];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  /* ---------- chapter rail ---------- */
  const secs = $$("main > section[data-name]");
  const rail = $(".rail");
  rail.innerHTML = secs.map(s => `<a href="#${s.id}" aria-label="${s.dataset.title}"><span>${s.dataset.name}</span></a>`).join("");
  const railA = $$("a", rail);

  /* ---------- intro: reveal and pointer parallax ---------- */
  const intro = $("#intro");
  addEventListener("load", () => setTimeout(() => intro.classList.add("go"), 150));
  setTimeout(() => intro.classList.add("go"), 900);
  if (!reduce && matchMedia("(pointer:fine)").matches) {
    let tx = 0, ty = 0, cx = 0, cy = 0;
    intro.addEventListener("pointermove", e => {
      const r = intro.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width - .5) * -34; ty = ((e.clientY - r.top) / r.height - .5) * -24;
    });
    (function loop() { cx += (tx - cx) * .06; cy += (ty - cy) * .06; intro.style.setProperty("--mx", cx.toFixed(1) + "px"); intro.style.setProperty("--my", cy.toFixed(1) + "px"); requestAnimationFrame(loop); })();
  }

  /* ---------- the ink line ----------
     Each chapter carries data-ink (0 = faint pencil, 1 = ink). inkAt() eases between neighbouring chapters by scroll position.
     styleFor() turns that into dash, gap, weight and colour. Both are pure and exposed on window.__ink so the checks can test them without a screenshot.
     Nothing animates on its own: the line is redrawn only when the page scrolls, so reduced motion needs no special case. */
  const inkBox = $("#pulse"), written = $("#pl2"), inkWord = $("#inkword");
  const PENCIL = [239, 213, 226], INK = [248, 223, 124];
  function inkAt(y) {
    /* a chapter can carry data-inkstep="beat:value": the ink holds at that value until the given beat starts, then jumps to the chapter's own value (Exchange) */
    const pts = [];
    secs.forEach(s => { const k = +s.dataset.ink || 0;
      if (s.dataset.inkstep) { const [b, v] = s.dataset.inkstep.split(":").map(Number), n = $$(".beat", s).length, y0 = s.offsetTop + (s.offsetHeight - innerHeight) * (b / n) + innerHeight * .5; pts.push({ mid: y0 - 1, k: v }, { mid: y0, k }); }
      pts.push({ mid: s.offsetTop + s.offsetHeight / 2, k }); });
    if (y <= pts[0].mid) return pts[0].k;
    for (let i = 1; i < pts.length; i++) if (y <= pts[i].mid) { const a = pts[i - 1], b = pts[i], t = (y - a.mid) / (b.mid - a.mid), e = t * t * (3 - 2 * t); return a.k + (b.k - a.k) * e; }
    return pts[pts.length - 1].k;
  }
  function styleFor(k) {
    k = clamp(k); const solid = k >= .995;
    return { solid, dash: +(3 + 30 * k).toFixed(1), gap: solid ? 0 : +(1.5 + 9 * (1 - k)).toFixed(1), width: +(1.2 + 1.4 * k).toFixed(2),
      rgb: PENCIL.map((c, i) => Math.round(c + (INK[i] - c) * k)), word: solid ? "Ink" : "Pencil" };
  }
  let inkShown = 0, inkX = 0;
  function drawInk(y, sp) {
    inkShown = inkAt(y + innerHeight * .5); inkX = clamp(sp);
    const s = styleFor(inkShown);
    written.setAttribute("d", "M0 30 L" + (600 * inkX).toFixed(1) + " 30");
    inkBox.style.setProperty("--ix", inkX.toFixed(4));
    inkBox.style.setProperty("--iw", s.width);
    inkBox.style.setProperty("--id", s.solid ? "none" : s.dash + " " + s.gap);
    inkBox.style.setProperty("--ic", s.rgb.join(" "));
    inkWord.textContent = s.word; inkBox.dataset.state = s.word.toLowerCase();
  }
  window.__ink = { inkAt, styleFor, get shown() { return inkShown; }, get x() { return inkX; } };

  /* ---------- pinned beat sections ---------- */
  const pinned = $$("section").filter(s => $(".pin .beat", s)).map(sec => {
    const beats = $$(".beat", sec), dots = $(".dots", sec), bg = $(".bgimg", sec);
    beats.forEach(() => dots.appendChild(document.createElement("i")));
    return { sec, beats, dotEls: $$("i", dots), bg, last: -1, trio: $$(".trio span", sec), trioLine: $$(".trio-d li", sec), lastTrio: -1,
      trioBeat: beats.findIndex(b => $(".trio", b)), rail: $(".prail, .fbar, .htabs, .oletter", sec), ticks: $$(".prail li, .fbar li, .htabs li, .oletter li", sec), flips: beats.map(b => $(".mbtn", b)), lastFlip: "", ctrls: beats.map(b => $$("a[href], button, input", b)), tabs: $$(".htabs button", sec), tabsOn: null };
  });
  /* which beats show the photographic backdrop */
  const BG = { meaning: [1, 3], welcome: [1, 4] };
  const bgSet = id => BG[id] || [];
  /* the ground colour per beat: pinkdeep = hero word, charcoal and night = quiet (charcoal is the print's own dark), wine = reading, rose = energy, wine2 = authority */
  const GROUND = {
    meaning: ["pinkdeep", "wine2", "charcoal", "wine", "rose", "night"],
    welcome: ["pinkdeep", "charcoal", "wine2", "night", "charcoal", "pinkdeep"],
    different: ["wine2", "charcoal", "rose", "wine"],
    expect: ["night", "wine2", "charcoal", "wine"],
    process: ["wine", "wine2", "charcoal", "night", "wine", "wine2", "charcoal", "wine", "wine2", "night", "pinkdeep", "night"],
    fundamentals: ["wine2", "charcoal", "wine", "night", "wine2", "charcoal", "night"],
    offer: ["wine", "charcoal", "wine2", "night", "wine", "charcoal", "night"],
    dealing: ["wine2", "night", "charcoal"],
    tools: ["wine2", "charcoal", "wine", "night", "wine2", "charcoal", "night"],
    myths: ["wine", "charcoal", "wine2", "night", "wine", "charcoal", "wine2", "night", "wine", "charcoal"],
    power: ["wine", "charcoal", "wine2", "night", "wine", "charcoal", "wine2", "night", "wine", "charcoal", "wine2", "night", "wine2"],
    types: ["wine2", "charcoal", "wine", "night", "wine2", "charcoal", "night"],
    jargon: ["wine2", "night"],
    close: ["pinkdeep"]
  };

  /* ---------- pro tip drawers (every chapter that carries one) ---------- */
  $$(".tipbtn").forEach(btn => {
    const body = document.getElementById(btn.getAttribute("aria-controls"));
    btn.addEventListener("click", () => { const open = btn.getAttribute("aria-expanded") !== "true"; btn.setAttribute("aria-expanded", open); body.hidden = !open; });
  });
  /* ---------- 5 journey path: five steps lit in turn, the point of light sits beside the active numeral ---------- */
  const JS5 = $("#journey"), jItems = $$("#jpath li"), jLight = $("#jlight");
  if (JS5) $$(".dots", JS5).forEach(d => { for (let k = 0; k < jItems.length; k++) d.appendChild(document.createElement("i")); });
  function updatePath(prog) {
    const n = jItems.length, idx = Math.min(n - 1, Math.floor(prog * n * .999));
    jItems.forEach((li, k) => { li.classList.toggle("is-on", k === idx); li.classList.toggle("is-done", k < idx); });
    const pr = $(".jpin", JS5).getBoundingClientRect(), nr = $(".jn", jItems[idx]).getBoundingClientRect(), jr = $("#jpath").getBoundingClientRect();
    jLight.style.setProperty("--jtop", (nr.top + nr.height / 2 - 8 - pr.top).toFixed(1) + "px");
    jLight.style.setProperty("--jleft", (jr.left - pr.left - 30).toFixed(1) + "px");
    JS5.dataset.step = idx + 1;
    $$(".dots i", JS5).forEach((d, k) => d.classList.toggle("is-on", k === idx));
  }
  /* ---------- card deck: one card open at a time ---------- */
  $$(".deck").forEach(deck => { const btns = $$(".dbtn", deck);
    btns.forEach(btn => btn.addEventListener("click", () => btns.forEach(b => { const open = b === btn; b.setAttribute("aria-expanded", open); document.getElementById(b.getAttribute("aria-controls")).hidden = !open; }))); });
  function setFlip(btn, open) { btn.setAttribute("aria-expanded", open); document.getElementById(btn.getAttribute("aria-controls")).hidden = !open; }
  /* ---------- flip cards (myths): tap, Enter or Space flips a card ---------- */
  $$(".mbtn").forEach(btn => btn.addEventListener("click", () => setFlip(btn, btn.getAttribute("aria-expanded") !== "true")));
  /* ---------- checklist: tick the boxes, the ring fills. Nothing is stored or sent. ---------- */
  $$(".beat.cl").forEach(cl => { const boxes = $$("input[type=checkbox]", cl), ring = $(".ring", cl), num = $(".ring b", cl);
    const upd = () => { const k = boxes.filter(b => b.checked).length; ring.style.setProperty("--k", (k / boxes.length).toFixed(4)); num.textContent = k; cl.classList.toggle("is-full", k === boxes.length); cl.dataset.done = k; };
    boxes.forEach(b => b.addEventListener("change", upd)); upd(); });
  pinned.forEach(p => p.ctrls.forEach(cs => cs.forEach(c => c.setAttribute("tabindex", "-1"))));

  /* ---------- button strip: tapping an icon scrolls to that beat (scroll position stays the single source of truth) ---------- */
  $$(".htabs").forEach(strip => { const sec = strip.closest("section"), off = +strip.dataset.off || 1, n = $$(".beat", sec).length;
    $$("button", strip).forEach((btn, k) => btn.addEventListener("click", () => scrollTo({ top: sec.offsetTop + (sec.offsetHeight - innerHeight) * ((k + off + .5) / n), behavior: reduce ? "auto" : "smooth" }))); });
  /* ---------- the lookup (Jargon and lingo): search and first-letter filter over the forty printed terms ---------- */
  const LG = $("#lingo");
  if (LG) { const cards = $$(".lt", LG), q = $("#lq", LG), az = $$(".laz button", LG), cnt = $(".lcount", LG), none = $(".lnone", LG), auc = $("#lauc", LG), gen = $("#lgen", LG), bar = $(".lbar", LG); let letter = "";
    const key = c => ($("dt", c).textContent + " " + $("dd", c).textContent).toLowerCase();
    const apply = () => { const s = q.value.trim().toLowerCase(); let n = 0;
      cards.forEach(c => { const show = (!letter || c.dataset.k === letter) && (!s || key(c).includes(s)); c.hidden = !show; if (show) n++; });
      cnt.textContent = n + " / " + cards.length; none.hidden = n > 0; LG.dataset.shown = n;
      auc.hidden = !$$(".lt", auc).some(c => !c.hidden); gen.hidden = !$$(".lt", gen).some(c => !c.hidden);
      az.forEach(b => b.setAttribute("aria-pressed", b.dataset.k === letter)); };
    q.addEventListener("input", apply);
    az.forEach(b => b.addEventListener("click", () => { letter = b.dataset.k === letter ? "" : b.dataset.k; apply(); }));
    const size = () => LG.style.setProperty("--lbh", bar.offsetHeight + "px"); size(); addEventListener("resize", size);
    window.__lingoReset = () => { q.value = ""; letter = ""; apply(); };
    apply(); }

  /* ---------- contents: the printed contents page as a menu. Esc or the cross closes it; Tab stays inside while it is open. ---------- */
  const CP = $("#contents"), cBtn = $(".cbtn");
  if (CP) { const links = $$("a", CP), cx = $(".cx", CP);
    const setC = open => { CP.hidden = !open; cBtn.setAttribute("aria-expanded", open); document.documentElement.style.overflow = open ? "hidden" : "";
      if (open) { CP.scrollTop = 0; links[0].focus(); } else cBtn.focus(); };
    cBtn.addEventListener("click", () => setC(CP.hidden));
    cx.addEventListener("click", () => setC(false));
    addEventListener("keydown", e => { if (CP.hidden) return;
      if (e.key === "Escape") setC(false);
      else if (e.key === "Tab") { const f = [...links, cx], k = f.indexOf(document.activeElement);
        if (e.shiftKey && k <= 0) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && (k < 0 || k === f.length - 1)) { e.preventDefault(); f[0].focus(); } } });
    links.forEach(a => a.addEventListener("click", e => { e.preventDefault(); setC(false);
      const id = a.getAttribute("href").slice(1), t = document.getElementById(id); let y;
      if (a.dataset.reset && window.__lingoReset) window.__lingoReset();
      if (a.dataset.beat) y = t.offsetTop + (t.offsetHeight - innerHeight) * ((+a.dataset.beat + .5) / $$(".beat", t).length);
      else if (t.matches("main > section")) y = t.offsetTop;
      else { const bar = $(".lbar"); y = t.getBoundingClientRect().top + scrollY - (50 + (bar ? bar.offsetHeight : 0) + 18); }
      scrollTo(0, Math.round(y)); history.replaceState(null, "", "#" + id); t.setAttribute("tabindex", "-1"); t.focus({ preventScroll: true }); })); }

  /* ---------- scroll loop ---------- */
  let ticking = false;
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  function frame() {
    ticking = false;
    const vh = innerHeight, y = scrollY, H2 = document.documentElement.scrollHeight - vh, sp = H2 > 0 ? y / H2 : 0;
    document.documentElement.style.setProperty("--sp", sp.toFixed(4));
    inkBox.classList.toggle("is-on", y > 40);
    drawInk(y, sp);
    if (JS5) { const r = JS5.getBoundingClientRect(); if (r.top < vh && r.bottom > 0) updatePath(clamp(-r.top / (r.height - vh))); }

    pinned.forEach(p => {
      const r = p.sec.getBoundingClientRect();
      /* strip buttons only take Tab focus while their chapter is the one on screen */
      if (p.tabs.length) { const here = r.top < vh * .5 && r.bottom > vh * .5; if (here !== p.tabsOn) { p.tabsOn = here; p.tabs.forEach(b => here ? b.removeAttribute("tabindex") : b.setAttribute("tabindex", "-1")); } }
      if (!(r.top < vh && r.bottom > 0)) return;
      const prog = clamp(-r.top / (r.height - vh));
      const n = p.beats.length;
      const i = Math.min(n - 1, Math.floor(prog * n));
      if (i !== p.last) {
        p.last = i;
        p.beats.forEach((b, k) => b.classList.toggle("is-on", k === i));
        /* controls in a beat that is not on screen leave the Tab order (their text stays readable to assistive tech) */
        p.ctrls.forEach((cs, k) => cs.forEach(c => k === i ? c.removeAttribute("tabindex") : c.setAttribute("tabindex", "-1")));
        p.dotEls.forEach((d, k) => d.classList.toggle("is-on", k === i));
        if (p.bg) p.bg.style.opacity = bgSet(p.sec.id).includes(i) ? 1 : 0;
        const g = (GROUND[p.sec.id] || [])[i]; if (g) $(".pin", p.sec).dataset.g = g;
        /* a rail of stops: beat 0 is the title, beats 1..n are stops, anything after is past the last stop */
        if (p.rail) { const n2 = p.ticks.length, st = i - (+p.rail.dataset.off || 1); p.rail.classList.toggle("is-show", st >= 0);
          p.ticks.forEach((t, k) => { t.classList.toggle("is-here", k === st); t.classList.toggle("is-done", k < st); });
          p.rail.style.setProperty("--pm", clamp(st / (n2 - 1)).toFixed(4)); p.sec.dataset.stop = st >= 0 && st < n2 ? st + 1 : 0; }
      }
      /* flip cards: passing the middle of a card's beat flips it (edge-triggered, so a tap still wins until the next crossing) */
      { const fb = p.flips[i]; if (fb) { const half = (prog * n - i) >= .45, key = i + ":" + half; if (key !== p.lastFlip) { p.lastFlip = key; setFlip(fb, half); } } }
      /* three words that light in turn; if the beat has definitions (.trio-d) the matching one shows */
      if (p.trio.length && i === p.trioBeat) {
        const local = clamp((prog * n - i));
        const lit = Math.min(3, Math.floor(local * 3.6));
        if (lit !== p.lastTrio) {
          p.lastTrio = lit;
          p.trio.forEach((s, k) => s.classList.toggle("is-lit", k < lit));
          p.trioLine.forEach((li, k) => { li.hidden = k !== lit - 1; });
        }
      }
    });

    /* in the flowing lookup the ink band gets a night backing so terms never read through the line */
    if (LG) { const r = LG.getBoundingClientRect(); inkBox.classList.toggle("is-backed", r.top < vh - 46 && r.bottom > vh - 46); }
    let cur = 0;
    secs.forEach((s, k) => { const r = s.getBoundingClientRect(); if (r.top <= vh * .5) cur = k; });
    railA.forEach((a, k) => a.classList.toggle("is-on", k === cur));
    $("#chapname").textContent = secs[cur].dataset.name;
    const cr = secs[cur].getBoundingClientRect();
    $(".chapnow b i").style.setProperty("--p", clamp(-cr.top / Math.max(1, cr.height - vh)).toFixed(3));
  }
  addEventListener("scroll", req, { passive: true });
  addEventListener("resize", req);
  addEventListener("load", req);
  railA.forEach(a => a.addEventListener("click", e => { e.preventDefault(); const t = document.getElementById(a.getAttribute("href").slice(1)); scrollTo(0, t.offsetTop); history.replaceState(null, "", a.getAttribute("href")); }));
  frame();
})();
