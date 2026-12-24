"""Port the cover sky, phase-gate Swifty and end-screen celebration from the QA-passed
HI03H05_L02_S01 build (khugshalharshvardhan/hi03h05_lo2_s01-superswifty-) into this lesson's index.html.

Copied verbatim from that file (by line range): the sky burst (SKY_BURST, skyBoom, popStar, armSkyBurst),
the cover cut-out + rising-bubble CSS, the burst CSS, the gate title typing CSS, and the SwiftieCelebration
kit + its CSS. Glue written for this engine: wrapping .sg-glow/.sg-sky in .sg-effects, the three-piece gate
inside this engine's PHASE_TRANSITION module, and starting the celebration sprite when the closing VO starts.

usage: python3 port_animations.py <prev_build_html> <this_index_html>
"""
import sys, re, json

prev_path, idx_path = sys.argv[1], sys.argv[2]
P = open(prev_path, encoding="utf-8").read().split("\n")
def lines(a, b):  # 1-based inclusive
    return "\n".join(P[a - 1:b])

s = open(idx_path, encoding="utf-8").read()
def sub1(old, new):
    global s
    n = s.count(old)
    assert n == 1, (n, old[:80])
    s = s.replace(old, new)

# ---------------------------------------------------------------- CSS
STAR = 'url("assets/UI/bgdeco_star.svg")'
SPARK = 'url("assets/UI/bgdeco_spark.svg")'
burst = lines(2865, 2890)
# the burst shapes: this lesson's own star / spark art (the same shapes its sky flies)
burst = re.sub(r'(\.sg-burst\.k-star\{--shape:)url\("data:[^"]*"\);\}', r'\1' + STAR + ';}', burst)
burst = re.sub(r'(\.sg-burst\.k-spark\{--shape:)url\("data:[^"]*"\);\}', r'\1' + SPARK + ';}', burst)
assert "bgdeco_star.svg" in burst and "bgdeco_spark.svg" in burst

css = "\n".join([
    "<style id=\"s03-ported-anim\">",
    "/* ===== PORTED from HI03H05_L02_S01 (QA passed): cover sky cut-out + rising bubbles, star burst,",
    "   three-piece gate title typing, lip-synced celebration Swifty ===== */",
    lines(2775, 2785),          # .sg-effects + clip-path hole cut to the LIVE cover card
    lines(4268, 4273),          # on the cover the sky rises like bubbles (coverRise)
    burst,                      # tap a star -> it bursts
    "@media (prefers-reduced-motion: reduce){ .sg-burst{display:none !important;} }",
    lines(3007, 3010),          # gate: .pg-card, pgWrite, pg-wait, pg-write
    lines(3175, 3176),          # gate: pg-typing letters
    lines(3013, 3022),          # celebration: cel-off, #celBox, swc-sprite
    "/* this lesson's gate box: the three-piece art is 505x440, drawn at the reference's height */",
    ".phase-gate #phaseGateImg.pg-card{height:clamp(200px,30vh,290px) !important;width:auto !important;}",
    "</style>",
])
sub1("</head>", css + "\n</head>")

# ---------------------------------------------------------------- JS: sky
sky_js = "\n".join([
    "/* ===== PORTED from HI03H05_L02_S01: tap a drifting star and it bursts (verbatim) ===== */",
    lines(9609, 9663),
    lines(9712, 9791),
])
sky_js = sky_js.replace("if(!actx || isMuted) return;", "if(!actx) return;")
# a tap on a real control (the cover speaker / play button) is never taken by a star behind it
sky_js = sky_js.replace(
    "      if(_skyStill()) return;",
    "      if(_skyStill()) return;\n      if(e.target && e.target.closest && e.target.closest(\"button,a,[role=button]\")) return;", 1)
assert "closest(\"button" in sky_js
glue = r'''
/* the sky + glow go into one fixed layer whose clip-path is the LIVE cover card's rectangle, so nothing
   drifts inside the box (the reference's buildSky does the same wrapping) */
function setupSkyFx(){
  try{
    const glow = document.querySelector(".sg-glow"), sky = document.querySelector(".sg-sky");
    if(!sky || (sky.parentElement && sky.parentElement.classList.contains("sg-effects"))) return;
    const effects = document.createElement("div");
    effects.className = "sg-effects"; effects.setAttribute("aria-hidden", "true");
    sky.before(effects); if(glow) effects.append(glow); effects.append(sky);
    const card = document.querySelector("#startGate .sg-card");
    if(card){
      const fitCoverCutout = ()=>{
        const bounds = card.getBoundingClientRect();
        if(!bounds.width || !bounds.height) return;
        effects.style.setProperty("--cover-left", bounds.left - 1 + "px");
        effects.style.setProperty("--cover-top", bounds.top - 1 + "px");
        effects.style.setProperty("--cover-right", bounds.right + 1 + "px");
        effects.style.setProperty("--cover-bottom", bounds.bottom + 1 + "px");
      };
      fitCoverCutout();
      requestAnimationFrame(fitCoverCutout);
      setTimeout(fitCoverCutout, 600);
      if(typeof ResizeObserver === "function") new ResizeObserver(fitCoverCutout).observe(card);
      window.addEventListener("resize", fitCoverCutout);
      window.visualViewport?.addEventListener("resize", fitCoverCutout);
    }
    armSkyBurst();
  }catch(e){}
}
'''
sub1("function initLandingSky() {", sky_js + "\n" + glue + "\nfunction initLandingSky() {")
sub1('''    opacity:[.62,.92],shapes:["s1","s2","s3","s4","s5"]});
}''', '''    opacity:[.62,.92],shapes:["s1","s2","s3","s4","s5"]});
  setupSkyFx();
}''')

# ---------------------------------------------------------------- JS: celebration kit (verbatim)
kit = lines(21405, 21478)
sub1("/* ---------- 15. BOOT ---------- */",
     "/* ===== PORTED from HI03H05_L02_S01: the lip-synced celebration Swifty kit (verbatim) ===== */\n"
     + kit + "\n/* ---------- 15. BOOT ---------- */")

# start it with the closing line (this engine plays a jingle first, so the VO starts ~1.8 s after mount)
sub1('''      const speak = () => {
        if (!active || spoke) return;
        spoke = true;
        clearTimeout(capTimer);
        if (jingle) jingle.pause();
        sw("shabaash");''', '''      // [ported] the lip-synced Swifty takes the stock mascot's place; it idles until the line starts
      const CEL = CARD.end_anim;
      let celBox = null;
      const startCel = (sounding) => {
        if (!CEL || !window.SwiftieCelebration || !mascot) return;
        celBox = document.getElementById("celBox");
        if (!celBox) { celBox = document.createElement("div"); celBox.id = "celBox"; mascot.parentNode.insertBefore(celBox, mascot); }
        mascot.classList.add("cel-off");
        celBox.innerHTML = "";
        SwiftieCelebration.play({ host: celBox, meta: CEL, base: "assets/UI/celebration/", bits: CEL.bits,
          step_ms: CEL.step_ms || 25, isSounding: sounding });
      };
      startCel(() => false);
      const speak = () => {
        if (!active || spoke) return;
        spoke = true;
        clearTimeout(capTimer);
        if (jingle) jingle.pause();
        startCel(() => isPlaying);
        sw("shabaash");''')

# ---------------------------------------------------------------- JS: three-piece gate
OLD_GATE_START = '''      _sfxFile("sfx_whoosh"); // the screen changes - a soft swish, well before Swiftie speaks
      phaseGateImg.removeAttribute("src");
      void phaseGateImg.offsetWidth;
      phaseGateImg.src = "assets/UI/peeking_talk_up.webp?run=" + openedAt;'''
NEW_GATE_START = '''      _sfxFile("sfx_whoosh"); // the screen changes - a soft swish, well before Swiftie speaks
      // [ported from HI03H05_L02_S01] THE THREE-PIECE GATE: peek (one rise) -> talk (only while the VO
      // sounds) -> rest (mouth shut from the last word), and the title TYPED across the stretches where its
      // own words are voiced (data.caption.voiced_ms, measured from this lesson's clip)
      const G = CARD.gate || {};
      const setImg = (src) => { phaseGateImg.removeAttribute("src"); void phaseGateImg.offsetWidth; phaseGateImg.src = src + "?run=" + Date.now(); };
      phaseGateImg.classList.add("pg-card");
      setImg(G.peek || "assets/UI/gate_peek.webp");
      title.classList.remove("pg-write", "pg-typing");'''
sub1(OLD_GATE_START, NEW_GATE_START)

OLD_FINISH = '''        clearTimeout(capTimer);
        phaseGate.classList.add("sink");
        setTimeout(() => {
          if (CARD.slides[state.idx] !== slide) return;
          title.textContent = "";
          title.classList.remove("pg-pop");
          phaseGate.classList.remove("show", "sink");'''
NEW_FINISH = '''        clearTimeout(capTimer);
        setImg(G.rest || "assets/UI/gate_rest.webp");   // the mouth closes with the last word
        setTimeout(() => {
          if (CARD.slides[state.idx] !== slide) return;
          title.textContent = "";
          title.classList.remove("pg-pop", "pg-typing", "pg-wait", "pg-write");
          phaseGate.classList.remove("show", "sink");'''
sub1(OLD_FINISH, NEW_FINISH)
sub1('''          completeSlide(true);
        }, 340);
      };
      watchdog = setTimeout(finish, 12000);''', '''          completeSlide(true);
        }, G.hold_ms || 450);
      };
      watchdog = setTimeout(finish, 12000 + (G.peek_ms || 1520));''')

OLD_TALK = '''      if (cap && cap.text)
        capTimer = setTimeout(() => {
          if (finished || CARD.slides[state.idx] !== slide) return;
          title.textContent = cap.text;
          void title.offsetWidth;
          title.classList.add("pg-pop");
        }, cap.at_ms || 0);
      play(vo || null, () =>
        setTimeout(finish, Math.max(0, 2000 - (Date.now() - openedAt))),
      );'''
NEW_TALK = '''      // the title is held back until its own words, then typed grapheme by grapheme across their voiced time
      const typeTitle = () => {
        if (finished || CARD.slides[state.idx] !== slide || !cap || !cap.text) return;
        const segs = (cap.voiced_ms || []).slice();
        let parts = [cap.text];
        try { if (window.Intl && Intl.Segmenter) parts = [...new Intl.Segmenter("hi", { granularity: "grapheme" }).segment(cap.text)].map(x => x.segment); } catch (e) {}
        if (!segs.length || parts.length < 2) {
          title.textContent = cap.text; title.classList.remove("pg-wait"); void title.offsetWidth; title.classList.add("pg-write");
          return;
        }
        title.textContent = "";
        const spans = parts.map(ch => {
          const sp = document.createElement("span");
          sp.className = "pg-ch"; sp.textContent = ch;
          if (!ch.trim()) sp.classList.add("on");
          title.appendChild(sp); return sp;
        });
        title.classList.remove("pg-wait"); title.classList.add("pg-typing");
        const todo = spans.filter(sp => !sp.classList.contains("on"));
        const total = segs.reduce((a, s2) => a + (s2[1] - s2[0]), 0) || 1;
        const t0 = Date.now(), cue = cap.at_ms || 0;
        let i = 0;
        (function step() {
          if (finished || CARD.slides[state.idx] !== slide) return;
          const now = cue + (Date.now() - t0);
          let voiced = 0;
          for (const [a, b] of segs) { if (now >= b) voiced += b - a; else if (now > a) voiced += now - a; }
          const want = Math.min(todo.length, Math.round(todo.length * voiced / total));
          while (i < want) todo[i++].classList.add("on");
          if (i < todo.length) requestAnimationFrame(step);
        })();
      };
      if (cap && cap.text) { title.textContent = cap.text; title.classList.add("pg-wait"); }
      const talk = () => {
        if (finished || CARD.slides[state.idx] !== slide) return;
        setImg(G.talk || "assets/UI/gate_talk.webp");
        if (cap && cap.text) capTimer = setTimeout(typeTitle, cap.at_ms || 0);
        play(vo || null, finish);
      };
      // the peek clock starts once the peek image has decoded, so a cold cache never skips the rise
      let peekStarted = false;
      const goPeek = () => { if (peekStarted) return; peekStarted = true; setTimeout(talk, G.peek_ms || 1520); };
      if (phaseGateImg.complete && phaseGateImg.naturalWidth) goPeek();
      else { phaseGateImg.addEventListener("load", goPeek, { once: true }); phaseGateImg.addEventListener("error", goPeek, { once: true }); setTimeout(goPeek, 2500); }'''
sub1(OLD_TALK, NEW_TALK)

open(idx_path, "w", encoding="utf-8").write(s)
print("ported")
