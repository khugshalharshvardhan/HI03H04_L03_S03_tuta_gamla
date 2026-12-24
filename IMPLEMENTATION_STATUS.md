# HI03H04_L03_S03 — «टूटा गमला» (Grade 3 Hindi, कथा चिंतन) — implementation status

**Stage:** version 3, the edits of the user's v2 deck applied (2026-12-23, list in `CHANGES.md`). Not dev-ready.
**Deck:** `HI03H04_L03_S03_Built_Review_v3.pptx` (`_v2.pptx` is the user's edited copy, left as it is). Version 1 (cycle game) has its own deck, `HI03H04_L03_S03_Built_Review.pptx`; its files are in `_quarantine/v1_cycle_game/`.

**Skill (G3 catalogue):** 2–3 पात्रों वाली एक सरल कहानी पढ़कर चिंतन (सोच-विचार) और कल्पना आधारित प्रश्नों के उत्तर देता है।

**Why version 2:** the user asked for the same structure and game as the Grade 2 lesson «आलू-मालू-कालू» (https://alumalukalugame.vercel.app/), a little harder, with the रिया–अमन story.

## Flow (17 screens + landing)
| Screens | What happens |
|---|---|
| T1–T10 | Story pages: tap the mic, read while the words light up, then hear the page |
| G1 | Tap the right person in the picture |
| G1B | Tap everyone who was playing (two right answers) |
| G2–G4 | Picture + question + three answers |
| PAHELI | Six puzzle pieces, one question each; then drag the open parts into the finished picture |
| CEL | Celebration |

**Harder than Grade 2:** two sentences on most pages · «क्यों» and «क्या हो सकता था» questions · full-phrase answers with reasons · three words for two blanks · Hint 2 is a clue.

## Differs from the kit rules, at the user's request
- The child reads aloud in the tutorial (the kit says watch only).
- The puzzle is in round 3 «अब आपकी बारी!» (the kit leaves that round to the developer).

## New in this lesson's engine copy (`engine_local/patch_s03.py`)
Screens `KATHA_PADHO`, `CHITRA_CHUNO`, `KATHA_PRASHN`, `CHITRA_PAHELI`; picture landing. The version 1 voice-cut fixes are kept.

Rebuild: `sh rebuild.sh`, then record any missing voice clips and run it again.

## Checked (headless Chrome, real clicks and drags)
- T1 played through; आगे stays shut until the page has been read out; hand after 7 seconds of silence.
- G1 and piece 1: Hint 1 → 2 → 3, glow, others locked, no praise after. G4: wrong, then right, then the round 3 gate.
- All six puzzle questions, a wrong word in the sentence, joining by drag and by tap, celebration. No errors, no cut clips.
- T2–T10 and G2 were captured but not played to the end; they use the same screens as T1 and G4.
- v3: G1B with a wrong tap, with both orders and with Hint 3; G3 to the end; the whole puzzle again. No errors, no cut clips.
- Pictures 14/14, voice 99/99.
- `verify_bundle.py`: 16 pass · 3 FAIL · 5 warn. The three FAILs are the known ones (HI03H02_L02_S02 has them too): older engine version, background colour and picture names expected. The «pick dominates» warning does not count the word drag or joining the picture.

## For the SME / still open
- Story sentences, questions, options and hints were written for this build. Please check them.
- The mic does not record or judge the child's reading (same as Grade 2).
- Pictures are placeholders drawn in code (`_art/draw_scenes.py`).
- Voice is hi-IN-SwaraNeural (edge-tts). Nobody has listened to all the clips yet.
