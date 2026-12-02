"""Native-script tests: the agent must understand Devanagari speech (what Chrome hi-IN returns) exactly as it understands the
romanised Hinglish the rules were written for. Parity test: same conversation in both scripts -> identical replies and outcome.
Regression for: retailer said "हां जी बात कर सकते हैं" and the agent answered "Maaf kijiye, awaaz clear nahi aayi".   python tests/test_native_script.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.pop("MARICO_LLM", None)
from marico_agent.data import Data
from marico_agent.agent import CallSession
from marico_agent import nlu
from marico_agent.scripts import romanize
D = Data(); res = []
def check(name, ok, info=""): res.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  <- {info}"))
rid = next(r for r in D.ret.index if D.ret.loc[r, "Do_Not_Call_Flag"] != "Yes" and D.ret.loc[r, "Preferred_Language"] == "Hindi"
           and D.stock(D.ret.loc[r, "Distributor_ID"], "P001")[0] >= 40)

def play(lines, n):
    s = CallSession(D, rid, call_no=n); s.start(); out = []
    for t in lines:
        out.append(s.handle(t))
        if s.ended: break
    return s, out

FLOWS = {
 "screenshot flow: greeting yes -> basket -> confirm": (
    ["हां जी बात कर सकते हैं", "हाँ ठीक है", "नहीं बस", "हाँ कन्फर्म कर दीजिए"],
    ["haan ji baat kar sakte hain", "haan theek hai", "nahi bas", "haan confirm kar dijiye"]),
 "explicit order with product, pack and quantity": (
    ["पैराशूट 500 एमएल के 12 पीस चाहिए", "नहीं बस", "हाँ कन्फर्म कर दीजिए"],
    ["parachute 500 ml ke 12 piece chahiye", "nahi bas", "haan confirm kar dijiye"]),
 "Devanagari digits": (
    ["पैराशूट ५०० एमएल के १२ पीस चाहिए", "नहीं बस", "हाँ कन्फर्म कर दीजिए"],
    ["parachute 500 ml ke 12 piece chahiye", "nahi bas", "haan confirm kar dijiye"]),
 "number words: बारह पीस": (
    ["पैराशूट 500 एमएल के बारह पीस चाहिए", "बस", "बिल्कुल सही है"],
    ["parachute 500 ml ke barah piece chahiye", "bas", "bilkul sahi hai"]),
 "mixed script: order confirm कर दीजिए": (
    ["parachute 500 ml के 12 piece चाहिए", "nahi bas", "haan order confirm कर दीजिए"],
    ["parachute 500 ml ke 12 piece chahiye", "nahi bas", "haan order confirm kar dijiye"]),
 "price question": (
    ["हाँ बताइए", "पैराशूट 500 एमएल का रेट क्या है"], ["haan bataiye", "parachute 500 ml ka rate kya hai"]),
 "discount request is deflected, never promised": (
    ["हाँ बताइए", "कुछ डिस्काउंट या स्कीम मिलेगी क्या"], ["haan bataiye", "kuch discount ya scheme milegi kya"]),
 "human handover": (["मैनेजर से बात कराओ"], ["manager se baat karao"]),
 "busy -> callback": (["अभी टाइम नहीं है कल शाम फोन करना"], ["abhi time nahi hai kal shaam phone karna"]),
 "do-not-call request": (["दोबारा कॉल मत करना"], ["dobara call mat karna"]),
 "not interested": (["आज कोई ऑर्डर नहीं"], ["aaj koi order nahi"]),
 "stock low prompts history": (["पैराशूट का स्टॉक कम है"], ["parachute ka stock kam hai"]),
}
for name, (dev, rom) in FLOWS.items():
    a, ra = play(dev, 901); b, rb = play(rom, 901)      # same call number -> same order ID, so replies are directly comparable
    same = [x for x in ra] == [x for x in rb] and a.status == b.status and a.state == b.state
    check(f"parity - {name}", same, list(zip(ra, rb)) if not same else "")
    check(f"  no 'could not understand' fallback - {name}", not any("awaaz clear nahi" in x for x in ra), ra)

# the exact utterance from the bug report
s, out = play(["हां जी बात कर सकते हैं"], 910)
check("bug report: 'हां जी बात कर सकते हैं' -> agent proceeds with the basket pitch", "awaaz clear nahi" not in out[0] and "ke " in out[0] and s.state == "OFFER_BASKET", (s.state, out[0]))
s, out = play(["पैराशूट 500 एमएल के 12 पीस चाहिए", "नहीं बस", "हाँ कन्फर्म कर दीजिए"], 911)
check("end-to-end Devanagari call places a CONFIRMED order for 12 x P001", s.status == "CONFIRMED" and s.final_order["lines"][0]["sku_id"] == "P001" and s.final_order["lines"][0]["qty_units"] == 12, (s.status, s.order))
check("guardrail unchanged: unknown Devanagari gibberish still fails safely, never orders", play(["ज़ ज़ ज़ ख़"], 912)[0].final_order is None)

# NLU unit checks
check("is_yes on common Devanagari yes forms", all(nlu.is_yes(x) for x in ["हाँ", "हां", "जी हां", "ठीक है", "बिल्कुल", "सही है", "कन्फर्म"]))
check("is_no on Devanagari no forms", all(nlu.is_no(x) for x in ["नहीं", "नही", "नहीं चाहिए"]))
check("number words & compounds", nlu.words_to_digits("दो सौ पीस") == "200 piece" and nlu.words_to_digits("दो दर्जन") == "2 darjan" and nlu.words_to_digits("पंद्रह पीस") == "15 piece", nlu.words_to_digits("दो सौ पीस"))
check("digits of other scripts normalise (Bengali/Tamil/Gujarati)", romanize("১২ ௧௨ ૧૨") == "12 12 12", romanize("১২ ௧௨ ૧૨"))
check("ASCII/Latin text passes through unchanged", romanize("parachute 500 ml ke 12 piece") == "parachute 500 ml ke 12 piece")
check("fallback transliteration never drops an unknown word", len(romanize("अनजानशब्द").strip()) > 3)
check("Marathi/Gujarati/Tamil yes-no tokens still recognised", nlu.is_yes("ஆமா") and nlu.is_no("இல்லை") and nlu.is_yes("હા") and nlu.is_no("नाही"))
print(f"\n{sum(res)}/{len(res)} native-script tests passed"); sys.exit(0 if all(res) else 1)
