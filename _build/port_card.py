"""Add the ported animations' data to the card (embedded #cardData in index.html AND card.json):
CARD.gate (three-piece gate art + timing), CARD.end_anim (celebration sprite meta from HI03H05_L02_S01,
with THIS lesson's lip-sync bits measured from vo_cel), and each gate caption's voiced stretches
(taken from the clip's own audio_timing segments).
usage: python3 port_card.py <prev_card_json> <index_html> <card_json> <bits>
"""
import sys, json, re

prev_card, idx_path, card_path, bits = sys.argv[1:5]
P = json.load(open(prev_card, encoding="utf-8"))
end_anim = dict(P["end_anim"]); end_anim["bits"] = bits; end_anim["step_ms"] = 25
gate = {k: P["gate"][k] for k in ("img", "peek", "talk", "rest", "peek_ms", "hold_ms")}

def patch(c):
    c["gate"] = gate
    c["end_anim"] = end_anim
    timing = c["assets"]["audio_timing"]
    for sl in c["slides"]:
        if sl["type"] != "PHASE_TRANSITION": continue
        cap = sl["data"]["caption"]
        vo = sl["audio"]["prompt"]
        segs = timing[vo]["segs"]
        if sl["id"] == "PT3":       # «वाह!» first - the title waits for «अब आपकी बारी!»
            cap["at_ms"] = segs[1][0]
        cap["voiced_ms"] = [s for s in segs if s[1] > cap["at_ms"]]
        cap["voiced_ms"][0] = [max(cap["voiced_ms"][0][0], cap["at_ms"]), cap["voiced_ms"][0][1]]
        print(sl["id"], cap)
    return c

# card.json
c = patch(json.load(open(card_path, encoding="utf-8")))
json.dump(c, open(card_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# embedded copy
s = open(idx_path, encoding="utf-8").read()
m = re.search(r'(<script type="application/json" id="cardData">)(.*?)(</script>)', s, re.S)
emb = patch(json.loads(m.group(2)))
txt = json.dumps(emb, ensure_ascii=False).replace("</", "<\\/")
s = s[:m.start(2)] + txt + s[m.end(2):]
open(idx_path, "w", encoding="utf-8").write(s)
print("card patched")
