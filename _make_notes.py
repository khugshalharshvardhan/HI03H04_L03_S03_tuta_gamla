# -*- coding: utf-8 -*-
"""DRAFT speaker notes for the v2 review deck of HI03H04_L03_S03 -> _speaker_notes.json, _gate_notes.json, _review_overview.json"""
import io, json, os
D = os.path.dirname(os.path.abspath(__file__))
DRAFT = "[DRAFT] Drafted from the build, for the SME to check and change."
card = json.load(io.open(os.path.join(D, "card.json"), encoding="utf-8"))
TXT = card["assets"]["audio_text"]
q = lambda v: "“%s”" % TXT[v]
ART = "Picture: PLACEHOLDER drawn in code. Put your own picture on this slide to replace it."
DEV = "Developer Notes:"
dump = lambda n, o: json.dump(o, io.open(os.path.join(D, n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
notes = {"01": [DRAFT, "Recommendation: LANDING", "Heading: “%s”" % card["title"]["hi"], "On Screen:", "The story scene fills the card, the story's name on top, Swiftee in front.",
                "VO: " + q("vo_landing"), "Button: शुरू करें", ART]}


def head(s):
    return [DRAFT, "Recommendation: %s, %s, %s" % (s["id"], s["type"], s["phase"]), "Heading / Question Text:", "“%s”" % s["prompt_hi"]]


def ask(s):
    a, d = s["audio"], s["data"]
    L = ["Question VO: " + q(a["prompt"])]
    if d.get("kind") == "vakya":
        L += ["Sentence: «%s»" % TXT[d["full"]], "Words: " + " · ".join("«%s»" % o["text"] for o in d["options"]) + " (one word is extra)",
              "Gesture: drag a word into a blank, or tap it.", "Hint 1 (shake): " + q(a["hint1"])]
        for i, w in enumerate(d["answers"]):
            L += ["Blank %d «%s» — Hint 2: %s" % (i + 1, w, q(d["clues"][i])), "   Hint 3: " + q(d["reveals"][i])]
        return L + ["Correct VO: " + q(a["correct"])]
    ops = d.get("options") or d["spots"]
    L += ["Option %d: «%s»%s" % (i, o["text"], " ✓" if o.get("ok") else "") for i, o in enumerate(ops, 1)]
    if len([o for o in ops if o.get("ok")]) > 1:
        L += ["More than one right answer: the child taps all of them, in any order.", "After the first right one: " + q(a["more"])]
    hand = " + hand" if d.get("hint3_hand") else ""
    return L + ["Hint 1 (shake): " + q(a["hint1"]), "Hint 2 (a clue): " + q(a["hint2"]), "Hint 3 (glow, the others lock%s): " % hand + q(a["hint3"]) + " No praise after.", "Correct VO: " + q(a["correct"])]


n = 2
for s in card["slides"]:
    a, d, t, k = s.get("audio") or {}, s.get("data") or {}, s["type"], "%02d" % n
    if t == "KATHA_PADHO":
        notes[k] = head(s) + ["On Screen:", "Page %d of %d: picture on top, mic button and this sentence below: «%s»" % (d["page"], d["pages"], d["text"]),
                              "Gesture: tap the mic. The words light up one by one while the child reads, then the voice reads the page. आगे opens after that.",
                              "Instruction VO (page 1 at once, other pages after 7 seconds): " + q(a["prompt"]), "Story VO: " + q(a["narration"]), ART,
                              DEV, "The mic is a reading cue only: no sound is recorded and the reading is not checked (same as the Grade 2 lesson)."]
    elif t == "CHITRA_PAHELI":
        notes[k] = head(s) + ["On Screen:", "Six puzzle pieces with a ? on each. Tapping one opens its question; the right answer opens that part of the picture.", "VO: " + q(a["prompt"]),
                              DEV, "Pieces may be opened in any order. This screen is in round 3 «अब आपकी बारी!», as in the Grade 2 lesson."]
        for i, x in enumerate(d["questions"], 1):
            notes["%02d" % (n + i)] = [DRAFT, "Recommendation: %s, question on piece %d" % (x["id"], i), "Heading / Question Text:", "“%s”" % x["prompt_hi"]] + ask(x) + ([ART] if any(o.get("img") for o in x["data"]["options"]) else [])
        notes["%02d" % (n + 7)] = [DRAFT, "Recommendation: PAHELI, joining the picture", "Heading: “%s”" % d["join_hi"], "All six parts are open but mixed up. Gesture: drag a part to its place (or tap two parts to swap them). A part in its own place stays there.", "VO: " + q(d["join_audio"])]
        notes["%02d" % (n + 8)] = [DRAFT, "Recommendation: PAHELI, picture finished", "Heading: “%s”" % d["end_hi"], "VO: " + q(a["correct"]) + " with confetti, then the end screen.", ART]
        n += 8
    elif t == "CELEBRATION":
        notes[k] = [DRAFT, "Recommendation: CELEBRATION", "VO: " + q("vo_cel_prompt")]
    else:
        notes[k] = head(s) + ask(s) + [ART]
    n += 1
dump("_speaker_notes.json", notes)
pt = card["phase_transition_title"]
dump("_gate_notes.json", {g: ["[DRAFT] Gate before the %s part." % g, "Title on screen: “%s”" % pt[p], "VO: " + q("vo_pt_" + p)]
                          for g, p in (("tutorial", "tutorial"), ("guided", "guided"), ("independent", "independent"), ("round3", "independent"))})
dump("_review_overview.json", [
    "v3: आपके v2 deck के बदलाव लगा दिए: नया प्रश्न «गेंद से कौन-कौन खेल रहा था?» (पेज 13) · पेज 15, 19 और 20 के शब्द।",
    "G3 · HI03H04_L03_S03 · कहानी «टूटा गमला»: पढ़कर चिंतन और कल्पना वाले प्रश्नों के उत्तर देना।",
    "ढाँचा ग्रेड 2 के «आलू-मालू-कालू» जैसा: 10 पन्नों की कहानी → 5 प्रश्न → 6 टुकड़ों की चित्र पहेली → अंत।",
    "कहानी: माइक पर टैप करके बच्चा पढ़ता है, शब्द चमकते हैं, फिर आवाज़ पढ़कर सुनाती है। माइक आवाज़ रिकॉर्ड नहीं करता।",
    "ग्रेड 3 के लिए कठिन: ज़्यादातर पन्नों पर दो वाक्य · «क्यों» और «क्या हो सकता था» वाले प्रश्न · कारण के साथ उत्तर · दो खाली जगह के लिए तीन शब्द।",
    "Hint: हिलना → सोचने का संकेत → सही उत्तर चमकता है (उसके बाद शाबाश नहीं)।",
    "SME जाँचें: कहानी के वाक्य, सारे प्रश्न, विकल्प और संकेत।",
    "चित्र अभी code से बने placeholder हैं · आवाज़ Swara (edge-tts), एक बार सुनकर जाँचें।"])
print("OK notes", len(notes), "last page", n - 1)
