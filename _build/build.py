# -*- coding: utf-8 -*-
"""Build HI03H04_L03_S03 «टूटा गमला» on the engine of the Grade 2 «आलू-मालू-कालू» build.
usage: build.py [--no-tts]"""
import json, os, re, shutil, subprocess, sys, asyncio
sys.path.insert(0, os.path.dirname(__file__))
from lesson import *
from PIL import Image

SP = '/private/tmp/claude-501/s/907331862244/scratchpad/'
REF = SP + 'ref/Alu_malu_Kalu_HI02H04_L03_S01/HI02H04_L04_S01/'
OUT = '/Users/harshiiii/FLN /GRADE 3/HI03H04_L03_S03_file-3/HI03H04_L03_S03/'
TTS = SP + 'tts/'
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = 'hi-IN-SwaraNeural'
AV = 'v=1'

# ------------------------------------------------------------------ folder
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT + 'assets/Images'); os.makedirs(OUT + 'assets/VO'); os.makedirs(OUT + 'assets/SFX')
for sub in ('UI', 'swiftpal_buttons'):
    shutil.copytree(REF + 'assets/' + sub, OUT + 'assets/' + sub)
for f in os.listdir(REF + 'assets/SFX'):
    if f != 'sfx_dog_bark.ogg':                      # the puppy's bark belonged to the Grade 2 story
        shutil.copy(REF + 'assets/SFX/' + f, OUT + 'assets/SFX/' + f)

# ------------------------------------------------------------------ pictures
def webp(src, name, size=None, q=88):
    im = Image.open(os.path.join(os.path.dirname(__file__), 'art', src))
    im = im.convert('RGBA' if im.mode == 'RGBA' else 'RGB')
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(OUT + 'assets/Images/' + name + '.webp', 'WEBP', quality=q, method=6)
    return 'assets/Images/' + name + '.webp'
IMG = {}
for n in range(1, 11):
    IMG[f'story_{n:02d}'] = webp(f'story_{n:02d}.png', f'story_{n:02d}')
for k in ('q_g2', 'q_g3', 'q_g4', 'face_khush', 'face_ghabraya', 'face_neend'):
    IMG[k] = webp(k + '.png', k)
IMG['scene_people'] = webp('scene_g1.png', 'scene_people')
IMG['puzzle_full'] = webp('puzzle_full.png', 'puzzle_full')
webp('title_page.png', 'title_page')
for f in ('last_swifty_happy.webp', 'last_swifty_shabaash.webp', 'last_swifty_talk.webp'):   # Swiftee on the end screen
    webp(f[:-5] + '.png', f[:-5])

# ------------------------------------------------------------------ the voice lines
for t in TAP:
    k = t['id'].lower()
    VO[f'vo_{k}_q'] = t['q_vo']; VO[f'vo_{k}_hint2'] = t['hint2']; VO[f'vo_{k}_hint3'] = t['hint3']; VO[f'vo_{k}_ok'] = t['ok']
    if 'more' in t: VO[f'vo_{k}_more'] = t['more']
for (sid, img, q, opts, right, h2, h3) in MCQ_GUIDED + [p for p in PUZZLE if p[2]]:
    k = sid.lower()
    VO[f'vo_{k}_q'] = q; VO[f'vo_{k}_hint2'] = h2; VO[f'vo_{k}_hint3'] = h3
    for i, o in enumerate(opts, 1):
        VO[f'vo_{k}_o{i}'] = o[0] if isinstance(o, tuple) else o
VO['vo_p4_q'] = FILL['prompt']; VO['vo_p4_ok'] = FILL['ok']
for w, aid in FILL['words']: VO[aid] = w
for b, (h2, h3) in enumerate(FILL['blanks'], 1):
    VO[f'vo_p4_b{b}_hint2'] = h2; VO[f'vo_p4_b{b}_hint3'] = h3

def tts_all():
    import edge_tts
    os.makedirs(TTS, exist_ok=True)
    async def one(k, text):
        mp3 = TTS + k + '.mp3'
        stamp = TTS + k + '.txt'
        if os.path.exists(mp3) and os.path.exists(stamp) and open(stamp, encoding='utf-8').read() == text:
            return
        await edge_tts.Communicate(text, VOICE, rate='-8%').save(mp3)
        open(stamp, 'w', encoding='utf-8').write(text)
    async def run():
        sem = asyncio.Semaphore(6)
        async def g(k, t):
            async with sem: await one(k, t)
        await asyncio.gather(*[g(k, t) for k, t in VO.items()])
    asyncio.run(run())
if '--no-tts' not in sys.argv:
    tts_all()

TIMING = {}
def encode_and_time(k):
    mp3, ogg = TTS + k + '.mp3', OUT + 'assets/VO/' + k + '.ogg'
    # 140 ms of lead-in, like the Grade 2 recordings; mono 48 kHz Opus
    subprocess.run([FF, '-y', '-loglevel', 'error', '-i', mp3, '-af', 'adelay=140,apad=pad_dur=0.25',
                    '-ac', '1', '-ar', '48000', '-c:a', 'libopus', '-b:a', '32k', ogg], check=True)
    r = subprocess.run([FF, '-hide_banner', '-i', ogg, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', r).group(3)) * 1000 + \
        int(re.search(r'Duration: (\d+):(\d+):', r).group(2)) * 60000
    starts = [float(x) * 1000 for x in re.findall(r'silence_start: ([\d.]+)', r)]
    ends = [float(x) * 1000 for x in re.findall(r'silence_end: ([\d.]+)', r)]
    sil = []
    for i, s in enumerate(starts):
        sil.append((s, ends[i] if i < len(ends) else dur))
    segs, t = [], 0.0
    for s, e in sil:
        if s - t > 40: segs.append([round(t / 20) * 20, round(s / 20) * 20])
        t = e
    if dur - t > 40: segs.append([round(t / 20) * 20, round(dur / 20) * 20])
    if not segs: segs = [[0, round(dur)]]
    TIMING[k] = {'s': segs[0][0], 'e': segs[-1][1], 'segs': segs}
for k in VO:
    encode_and_time(k)

AUD = {k: f'assets/VO/{k}.ogg?{AV}' for k in VO}
# ids the engine asks for by name
AUD['vo_story_idle_nudge'] = AUD['vo_read_instr']
AUD['vo_review_puzzle_assemble'] = AUD['vo_puzzle_assemble']
for f in sorted(os.listdir(OUT + 'assets/SFX')):
    AUD[f[:-4]] = 'assets/SFX/' + f

def caption_at(k, caption):
    """when the gate's caption appears: the start of the spoken stretch where the caption begins"""
    text, segs = VO[k], TIMING[k]['segs']
    ratio = text.find(caption) / max(1, len(text))
    guess = TIMING[k]['s'] + ratio * (TIMING[k]['e'] - TIMING[k]['s'])
    return min((s for s, _ in segs), key=lambda s: abs(s - guess))

# ------------------------------------------------------------------ the card
def gate(i, phase, vo, caption, icon, step):
    return {"id": f"PT{i}", "phase": phase, "eis": "iconic", "type": "PHASE_TRANSITION", "prompt_hi": VO[vo],
            "audio": {"prompt": vo}, "data": {"caption": {"text": caption, "at_ms": caption_at(vo, caption)},
            "headline_hi": VO[vo], "icon": icon, "step": step, "total_steps": 3, "to_phase": phase}}

slides = [gate(1, "tutorial", "vo_pt1", "चलिए, शुरू करें!", "📖", 1)]
for n, (img, text) in enumerate(STORY, 1):
    slides.append({"id": f"T{n}", "phase": "tutorial", "eis": "iconic", "type": "STORY_READALONG",
                   "prompt_hi": "आइए कहानी पढ़ें।", "audio": {"prompt": "vo_read_instr"} if n == 1 else {},
                   "data": {"passage": {"image_id": img, "lines": [{"text": text, "audio": f"vo_story_{n}"}]},
                            "read_with_mic": True, "page_no": n, "page_total": 10}, "signals": {"on_complete": []}})
slides.append(gate(2, "guided", "vo_pt2", "चलिए, साथ में करें!", "🤝", 2))
for t in TAP:
    k = t['id'].lower()
    au = {"prompt": f"vo_{k}_q", "try_again": "vo_try", "hint": f"vo_{k}_hint2", "reveal": f"vo_{k}_hint3", "correct": f"vo_{k}_ok"}
    if 'more' in t: au['more'] = f"vo_{k}_more"
    slides.append({"id": t['id'], "phase": "guided", "eis": "iconic", "type": "TAP_IN_SCENE", "prompt_hi": t['q'], "audio": au,
                   "data": {"image_id": "scene_people", "visible_boxes": True,
                            "hotspots": [{"x": x, "y": y, "w": w, "h": h, "correct": name in t['right'], "label_hi": name}
                                         for name, x, y, w, h in PEOPLE],
                            "signal_name": "scene_tap_first_try"}, "signals": {"on_complete": []}})
def mcq(sid, phase, img, q, opts, right, puzzle):
    k = sid.lower()
    options = []
    for i, o in enumerate(opts, 1):
        lbl, pic = (o if isinstance(o, tuple) else (o, None))
        op = {"label_hi": lbl, "audio": f"vo_{k}_o{i}"}
        if pic: op["img"] = pic
        if i - 1 == right: op["correct"] = True
        options.append(op)
    d = {"qtype": "inference", "passage": {"image_id": img, "lines": []}, "evidence": [], "options": options,
         "signal_name": "evidence_qa_first_try", "highlight": False, "auto": False, "shuffle": False,
         "reveal_seq": True, "silent_options": True}
    if puzzle:
        d.update({"mastery": True, "puzzle": True, "puzzle_image": "puzzle_full"})
        if not isinstance(opts[0], tuple): d["big_card"] = {"wide": True, "extra_top": 34}
    else:
        d.update({"image_above_options": True, "hint1_vo": True})
    return {"id": sid, "phase": phase, "eis": "iconic", "type": "EVIDENCE_QA", "prompt_hi": q,
            "audio": {"prompt": f"vo_{k}_q", "question": f"vo_{k}_q", "try_again": "vo_try", "hint": f"vo_{k}_hint2",
                      "reveal": f"vo_{k}_hint3", "correct": f"vo_{k}_o{right + 1}"},
            "data": d, "signals": {"on_complete": ["evidence_qa_first_try"]}}
for (sid, img, q, opts, right, h2, h3) in MCQ_GUIDED:
    slides.append(mcq(sid, "guided", img, q, opts, right, False))
slides.append(gate(3, "practice", "vo_pt3", "अब आपकी बारी!", "⭐", 3))
qs = []
for p in PUZZLE:
    if p[0] != 'P4':
        qs.append(mcq(p[0], "practice", p[1], p[2], p[3], p[4], True)); continue
    qs.append({"id": "P4", "phase": "practice", "eis": "iconic", "type": "EVIDENCE_QA", "prompt_hi": FILL['prompt'],
               "audio": {"prompt": "vo_p4_q", "try_again": "vo_try", "correct": "vo_p4_ok", "reveal": "vo_p4_b1_hint3"},
               "data": {"kind": "fill_blanks", "sentence": FILL['sentence'], "answers": FILL['answers'],
                        "passage": {"image_id": "story_03", "lines": []}, "evidence": [],
                        "options": [{"label_hi": w, "audio": a} for w, a in FILL['words']],
                        "blank_hints": [{"hint": f"vo_p4_b{b}_hint2", "reveal": f"vo_p4_b{b}_hint3"} for b in (1, 2)],
                        "hint1_try": True, "signal_name": "evidence_qa_first_try", "mastery": True, "shuffle": False,
                        "highlight": False, "puzzle": True, "puzzle_image": "puzzle_full",
                        "big_card": {"wide": True, "extra_top": 34}}, "signals": {"on_complete": []}})
slides.append({"id": "PUZZLE_INTRO", "phase": "practice", "eis": "iconic", "type": "PICTURE_PUZZLE",
               "prompt_hi": "प्रश्नों के उत्तर देकर चित्र पूरा कीजिए।", "audio": {"prompt": "vo_puzzle_cards"},
               "data": {"image_id": "puzzle_full", "questions": qs, "interactive_questions": True}, "signals": {"on_complete": []}})
slides.append({"id": "CEL", "phase": "practice", "eis": "enactive", "type": "CELEBRATION", "prompt_hi": VO['vo_cel'],
               "audio": {"prompt": "vo_cel"}, "data": {}})

ref = json.load(open(REF + 'card.json', encoding='utf-8'))
card = {
    "version": "0.1", "skill_code": "HI03H04_L03_S03", "lo_code": "HI03H04_L03", "grade": "03", "attribute": "H04",
    "skill_type": "CORE", "part_label": "",
    "title": {"hi": "टूटा गमला", "en": "Reflective and imaginative story questions — Toota Gamla"},
    "subtitle_hi": "कहानी पढ़िए और प्रश्नों के उत्तर दीजिए",
    "skill_description_hi": "2–3 पात्रों वाली एक सरल कहानी पढ़कर चिंतन (सोच-विचार) और कल्पना आधारित प्रश्नों के उत्तर देता है।",
    "credits": "",
    "theme": ref["theme"],
    "phase_distribution": {"tutorial": 11, "guided": 6, "practice": 3},
    "scaffold_rules": ref["scaffold_rules"],
    "signals_expected": ref["signals_expected"],
    "_emoji_fallback": {"story_%02d" % n: "📖" for n in range(1, 11)} | {"scene_people": "👨‍👧‍👦", "puzzle_full": "🧩",
                        "face_khush": "😄", "face_ghabraya": "😰", "face_neend": "😴"},
    "slides": slides,
    "assets": {"audio": AUD, "audio_text": {k: v for k, v in VO.items()}, "image": IMG,
               "audio_ext": "ogg", "img_ext": "webp", "audio_timing": TIMING},
    "review_source": "HI03H04_L03_S03_Built_Review_v3.pptx",
}
json.dump(card, open(OUT + 'card.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ the page
h = open(REF + 'index.html', encoding='utf-8').read()
def sub1(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, (old[:80], n)
    h = h.replace(old, new)

a = h.index('<script type="application/json" id="cardData">') + len('<script type="application/json" id="cardData">')
b = h.index('</script>', a)
h = h[:a] + json.dumps(card, ensure_ascii=False).replace('</', '<\\/') + h[b:]

sub1('<title>SwiftPAL · HI02H04_L04_S01 · आलू-मालू-कालू</title>', '<title>SwiftPAL · HI03H04_L03_S03 · टूटा गमला</title>')
sub1('<div class="sg-title" id="sgTitle">आलू-मालू-कालू</div>', '<div class="sg-title" id="sgTitle">टूटा गमला</div>')
sub1('<div class="sg-sub">कहानी पढ़ो और प्रश्नों के उत्तर दो</div>', '<div class="sg-sub">कहानी पढ़िए और प्रश्नों के उत्तर दीजिए</div>')

# (1) TAP_IN_SCENE: a picture question can have more than one right person (G1B: अमन and रिया).
#     The first right tap is kept lit and data audio "more" asks for the next; the last one finishes as before.
sub1('''          if (h.correct) {
            done = true;''', '''          if (h.correct) {
            const _need = (d.hotspots || []).filter((x) => x.correct).length;
            if (_need > 1) {
              if (hs.classList.contains("hit")) return;
              hs.classList.remove("reveal-hold");
              hs.classList.add("hit");
              if (frame.querySelectorAll(".tis-hot.correct-hot.hit").length < _need) {
                stopNudge();
                sfxCorrect();
                setSwMood("happy");
                const _left = [...frame.querySelectorAll(".tis-hot.correct-hot:not(.hit)")];
                if (sceneAttempts >= (CARD.scaffold_rules.max_attempts || 3) && _left[0]) pointNudgeAt(_left[0]);
                play(audioFor(slide, "more") || null, () => {});
                return;
              }
            }
            done = true;''')

# (2) Fill in the blanks: hint 1 can be the try-again line, and hints 2 and 3 can be per blank (data.blank_hints).
sub1('''      if (wrong === 1) { state.scaffoldLevel = 1; if (d.hint1_question)''',
     '''      const _bh = d.blank_hints && d.blank_hints[bi];
      if (wrong === 1 && d.hint1_try) { state.scaffoldLevel = 1; play(audioFor(q, "try_again") || null, () => { busy = false; }); }
      else if (wrong === 2 && _bh) { state.scaffoldLevel = 2; setTimeout(() => { if (isCurrent()) play(audioAsset(_bh.hint), () => { busy = false; }); }, HINT2_PAUSE_MS); }
      else if (wrong >= 3 && _bh) { state.scaffoldLevel = 3; handOn = true; setSwMood("hint"); pointAtAnswer();
             play(audioAsset(_bh.reveal), () => { busy = false; if (swMood === "hint") setSwMood("point"); }); }
      else if (wrong === 1) { state.scaffoldLevel = 1; if (d.hint1_question)''')
# after a blank is filled while the hand is showing, the next blank's own hint-3 line is said with it
sub1('''          showActive();
          if (handOn) pointAtAnswer();''', '''          showActive();
          if (handOn) { pointAtAnswer(); const _nb = d.blank_hints && d.blank_hints[bi]; if (_nb) { busy = true; play(audioAsset(_nb.reveal), () => { busy = false; }); } }''')

# (3) Same rectangle as HI03H05_L02_S01 (file-1): 52px in from every edge of the 1333x750 stage.
#     Cover: 1229x646 card, 8px white rim, 40px corners. Story pages: the blue board spans the same
#     width (52px each side) and ends 52px above the bottom; what is inside it moves by half the extra width.
css = '''
<style id="s03-frame">
:root{ --activity-frame-inset:52px; }
.sg-card{left:var(--activity-frame-inset);top:var(--activity-frame-inset);width:calc(1333px - 2*var(--activity-frame-inset));height:calc(750px - 2*var(--activity-frame-inset));box-sizing:border-box;border:8px solid #FFFFFF;border-radius:40px;}
.sg-card::before{border-radius:32px;background:#55C5F6 url("assets/Images/title_page.webp") center/cover no-repeat;}
.sg-mascot{left:-40px;top:auto;bottom:-22px;}
.sg-vo{left:76px;top:auto;bottom:-14px;}
.sg-btn{left:50%;top:auto;bottom:28px;}
.read-with-mic .ev-passage.big{left:var(--activity-frame-inset);width:calc(1333px - 2*var(--activity-frame-inset));height:520px;}
.read-with-mic .ev-passage.big .story-frame{left:calc(50% - 243.5px);}
.read-with-mic .ev-passage.big .story-caption{left:calc(50% - 245.5px);}
/* story pages: no heading bar; the board fills the 52px frame like the cover */
.stage.story-reading .header-row,.stage.story-reading .sw-buddy,.stage.story-reading .audio-chip{display:none !important;}
.stage.story-reading .nav-btn{display:none !important;}
/* cover intro video: no आगे skip button; the video moves on by itself when it ends */
#coverSkip{display:none !important;}
/* QA BUG_01: cover play button grey + dead while the speaker replays the greeting */
.sg-btn.sg-busy{filter:grayscale(1) brightness(1.15) !important;opacity:.55 !important;animation:none !important;pointer-events:none !important;cursor:default;}
/* QA BUG_07: answered screen - leftover options take no hover and no tap */
body.answer-locked :is(.opt-cell,.tis-hot):not(.reveal-hold):not(.identify-glow){pointer-events:none !important;cursor:default !important;}
/* G1 / G1B: no box around the people - a line that follows each person's own outline (ring_*.png, cut from
   scene_people at its 1774x887 size, padded 30px = 17.2px on the stage). The tap area is still the rectangle. */
.identify-boxes .tis-hot,.identify-boxes .tis-hot:hover,.identify-boxes .tis-hot.hit,.identify-boxes .tis-hot.pulse,
.identify-boxes .tis-hot.identify-glow,.identify-boxes .tis-hot.reveal-hold{border:none !important;background:transparent !important;box-shadow:none !important;}
.identify-boxes .tis-hot{filter:drop-shadow(0 1px 2px rgba(11,42,90,.35));}
.identify-boxes .tis-hot::after{content:"";position:absolute;inset:-17.2px;pointer-events:none;background:#FFFFFF;
  -webkit-mask:var(--ring) 0 0/100% 100% no-repeat;mask:var(--ring) 0 0/100% 100% no-repeat;transition:background .18s;}
.identify-boxes .tis-hot[aria-label="अमन"]{--ring:url("assets/Images/ring_aman.png");}
.identify-boxes .tis-hot[aria-label="दादाजी"]{--ring:url("assets/Images/ring_dadaji.png");}
.identify-boxes .tis-hot[aria-label="रिया"]{--ring:url("assets/Images/ring_riya.png");}
.identify-boxes .tis-hot:hover::after{background:#FFE69A;}
.identify-boxes .tis-hot.hit::after{background:var(--correct,#00B132);}
.identify-boxes .tis-hot.identify-glow,.identify-boxes .tis-hot.reveal-hold{filter:drop-shadow(0 0 6px rgba(255,194,35,.9));}
.identify-boxes .tis-hot.identify-glow::after,.identify-boxes .tis-hot.reveal-hold::after{background:#FFD23F;}
.identify-boxes .tis-hot.pulse::after{background:var(--correct,#00B132);}
/* the faded (not-the-answer) people: the blur follows the person's shape too, not the tap rectangle */
.identify-boxes .tis-hot[aria-label="अमन"]{--sil:url("assets/Images/sil_aman.png");}
.identify-boxes .tis-hot[aria-label="दादाजी"]{--sil:url("assets/Images/sil_dadaji.png");}
.identify-boxes .tis-hot[aria-label="रिया"]{--sil:url("assets/Images/sil_riya.png");}
.identify-boxes .tis-hot.faded{-webkit-backdrop-filter:none !important;backdrop-filter:none !important;filter:none !important;}
.identify-boxes .tis-hot.faded::before{content:"";position:absolute;inset:-17.2px;pointer-events:none;
  -webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px);
  -webkit-mask:var(--sil) 0 0/100% 100% no-repeat;mask:var(--sil) 0 0/100% 100% no-repeat;}
.stage.story-reading .read-with-mic .ev-passage.big{top:var(--activity-frame-inset);height:calc(750px - 2*var(--activity-frame-inset));}
.stage.story-reading .read-with-mic .ev-passage.big .story-frame{top:53px;left:calc(50% - 360px);width:720px;height:370px;max-width:none;max-height:none;min-height:0;flex-basis:auto;}
.stage.story-reading .read-with-mic .ev-passage.big .story-caption{top:439px;left:calc(50% - 360px);width:720px;max-width:none;height:130px;min-height:130px;max-height:130px;flex-basis:auto;font-size:38px !important;line-height:1.4;padding:10px 24px;}
.stage.story-reading .read-with-mic .ev-passage.big .story-caption .ev-line{font-size:38px;line-height:1.4;}
/* P4's sentence is longer than the Grade 2 one: a little smaller so it stays on one line */
.fb-line{font-size:33px;gap:10px 12px;}
</style>
</head>'''
# story mic: tap plays the sentence VO straight away with synced word highlight (no fake reading pass first)
sub1('    mic.classList.add("p2-rec");\n    // Match the reference\'s reading beat: a visual voice meter, without audio capture.\n    // the child reads: a steady WORD_MS per word, then the voice reads the line\n    const readMs=line.querySelectorAll(".ev-word").length*WORD_MS;\n    stopWords=evWordKaraoke(line,readMs);\n    timer=setTimeout(narrate,readMs+300);\n  };', '    // tap -> the voice reads the line at once, words lit in sync with it (no silent pre-highlight pass)\n    narrate();\n  };')
# story pages: auto-advance 1 s after the sentence VO (the nav button is hidden on these pages)
sub1('      mode="done";setNavActive(true);\n      $("audioChip").classList.remove("chip-locked");\n      $("navBtn").classList.add("nav-pulse"); // story VO finished: आगे pulses right away (page 1 also gets the hand after 7 s)\n    };', '      mode="done";\n      $("audioChip").classList.remove("chip-locked");\n      // no आगे button on story pages: the page turns by itself 1 s after the sentence is read\n      timer=setTimeout(()=>{if(current())completeSlide(true);},1000);\n    };')
# QA bugs ported from HI03H05_L02_S01 (BUG_01 cover play busy, BUG_07 answered options locked)
sub1('  nudgeTimer: null,\n};\n', '  nudgeTimer: null,\n};\n/* QA BUG_07 (from HI03H05_L02_S01): once a screen is answered (state.locked) the options left on it take no\n   hover and no tap until the screen changes. Mirrored onto <body> so the stylesheet can do it; the answer the\n   hand points at after the 3rd miss (.reveal-hold / .identify-glow) stays tappable. */\n(function () {\n  let v = state.locked;\n  Object.defineProperty(state, "locked", {\n    configurable: true, enumerable: true,\n    get() { return v; },\n    set(x) { v = !!x; if (document.body) document.body.classList.toggle("answer-locked", v); },\n  });\n})();\n')
sub1('  const refresh = () => { setStartBtnReady(voDone); setSpeakerLive(!speaking); };', '  const refresh = () => {\n    setStartBtnReady(voDone); setSpeakerLive(!speaking);\n    // QA BUG_01: while the speaker replays the greeting, the play button is grey and takes no tap\n    const pb = $("sgBtn"); if (pb) pb.classList.toggle("sg-busy", voDone && speaking);\n  };')
sub1('    if ($("sgBtn").classList.contains("sg-waiting") || coverCard.classList.contains("intro-playing")) return;', '    if ($("sgBtn").classList.contains("sg-waiting") || $("sgBtn").classList.contains("sg-busy") || coverCard.classList.contains("intro-playing")) return;')
sub1('</head>', css)
open(OUT + 'index.html', 'w', encoding='utf-8').write(h)

# deploy settings, as in the Grade 2 repo
json.dump({"$schema": "https://openapi.vercel.sh/vercel.json", "outputDirectory": "HI03H04_L03_S03"},
          open(os.path.dirname(OUT.rstrip('/')) + '/vercel.json', 'w'), indent=2)
print('slides', len(slides), 'vo', len(VO), 'images', len(IMG) + 1, 'index', len(h))
