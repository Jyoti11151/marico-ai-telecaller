"""Rule-based NLU for Hinglish/English retailer speech: language id, yes/no, intents, SKU + quantity parsing.
(Production design replaces this with LLM tool-calling; the deterministic tool layer is unchanged.)"""
import re
import unicodedata
from .scripts import romanize

NUMW = {"ek": 1, "one": 1, "do": 2, "two": 2, "teen": 3, "three": 3, "char": 4, "chaar": 4, "four": 4,
        "paanch": 5, "panch": 5, "five": 5, "chhe": 6, "chhah": 6, "che": 6, "six": 6, "saat": 7, "seven": 7,
        "aath": 8, "eight": 8, "nau": 9, "nine": 9, "das": 10, "ten": 10, "gyarah": 11, "eleven": 11,
        "barah": 12, "baarah": 12, "twelve": 12, "pandrah": 15, "fifteen": 15, "bees": 20, "twenty": 20,
        "pachees": 25, "tees": 30, "thirty": 30, "chalis": 40, "pachas": 50, "fifty": 50, "sau": 100, "hundred": 100,
        "terah": 13, "chaudah": 14, "solah": 16, "satrah": 17, "atharah": 18, "unnis": 19, "saathh": 60, "sattar": 70, "assi": 80, "nabbe": 90}
UNIT_WORDS = r"(?:piece|pieces|pcs|pc|litre|litres|ltr|liter|liters|darjan|dozen|dozens|box|boxes|carton|cartons|peti|petti|bottle|bottles|pack|packs|sachet|sachets|dabba|case|cases|nag)"
BOX_WORDS = {"box", "boxes", "carton", "cartons", "peti", "petti", "dabba", "case", "cases"}
DOZEN_WORDS = {"darjan", "dozen", "dozens", "dozan"}
PACK_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(ml|ltr|litre|liter|l|gm|gram|g|kg)\b")
KNOWN_PACKS = {"500ml", "200ml", "1l", "5l", "500g", "1kg", "40g", "100ml", "50ml", "250g", "150ml", "100g", "340g"}

YES = {"haan", "han", "ha", "haa", "ji", "yes", "yeah", "yep", "sure", "ok", "okay", "theek", "thik", "bilkul", "confirm", "sahi",
       "correct", "right", "done", "kar", "karo", "kardo", "dijiye", "krdo", "proceed", "place",
       "हाँ", "हां", "ठीक", "जी", "ஆமா", "ஆம்", "சரி", "હા", "ઠીક", "हो", "అవును", "ಹೌದು", "അതെ", "হ্যাঁ", "ହଁ"}
NO = {"nahi", "nahin", "nai", "no", "nope", "mat", "cancel", "नहीं", "नही", "இல்லை", "வேண்டாம்", "ના", "नाही", "లేదు", "ಇಲ್ಲ", "ഇല്ല", "না", "ନା"}
EN_WORDS = set("""i you we the a an is are was were to of and for with please send give want need order orders last time much many how what
which your my our me no yes not do does can could will would should have has had it this that these those on in at from by but
or so just also all more less same bottle bottles pieces piece litre litres box boxes stock out low price rate cost discount
speak talk call back later tomorrow morning evening afternoon today now busy sorry thanks thank hello hi okay fine good
mistake wrong received delivered short quantity complain complaint manager representative human person agent instead make change
actually sorry that's i'd i'll don't can't won't""".split())
HI_MARKERS = set("""haan han kya hai hain nahi nahin chahiye bhej bhejo bhejna dena dijiye kijiye karo kar kam zyada thoda aur ke ki ka
mein me se par abhi baad kal aap main mujhe humein bataiye batao theek thik accha achha wala wali pichhli baar dukaan
stock khatam bhara bas ho gaya tha the liye lena matlab hi de dedo rehne dekhte hain kuch nahin sirf toh""".split())

PRODUCT_VOCAB = set("parachute saffola livon nihar set wet gold active oats masala honey peanut butter serum gel deodorant cream jasmine aloe vera advansed coconut oil ml g kg l ltr".split())
SCRIPT_LANG = [("ऀ", "ॿ", "hi"), ("஀", "௿", "ta"), ("઀", "૿", "gu"), ("ఀ", "౿", "te"),
               ("ಀ", "೿", "kn"), ("ഀ", "ൿ", "ml"), ("ঀ", "৿", "bn"), ("଀", "୿", "or")]

def norm(t):
    t = romanize(unicodedata.normalize("NFKC", t)).lower()      # Devanagari speech (Chrome hi-IN) -> the romanised words every rule below expects
    t = re.sub(r"[?!.,;:।]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def toks(t): return norm(t).split()

def detect_lang(text, current):
    """Return language code for this utterance (keeps `current` when there is no signal)."""
    for ch in text:
        for lo, hi, lang in SCRIPT_LANG:
            if lo <= ch <= hi:
                if lang == "hi" and current in ("hi", "mr"): return current
                return lang
    if has_phrase(text, ["in english", "english mein", "english me", "english please", "speak english"]): return "en"
    ts = [t for t in toks(text) if t.isalpha() and t not in PRODUCT_VOCAB]
    if not ts: return current
    en = sum(t in EN_WORDS and t not in HI_MARKERS for t in ts); hi = sum(t in HI_MARKERS for t in ts)
    if len(ts) >= 3 and en >= 0.5 * len(ts) and hi == 0: return "en"
    if hi >= 1 and en < 0.6 * len(ts): return current if current in ("hi", "mr") else "hi"
    return current

def has_word(t, words): 
    s = set(toks(t)); return any(w in s for w in words)

def has_phrase(t, phrases):
    n = " " + norm(t) + " "
    return any(" " + p + " " in n for p in phrases)

# ----------------------------------------------------------------- intent flags
STRONG_YES = {"haan", "han", "ha", "haa", "yes", "yeah", "yep", "ok", "okay", "bilkul", "confirm", "sure", "correct", "right", "theek", "thik", "sahi", "हाँ", "हां"}
def is_yes(t):
    n = norm(t)
    if bare_number(t) and not any(w in STRONG_YES for w in n.split()): return False
    if has_phrase(t, ["kar do", "kar dijiye", "kar dena", "theek hai", "thik hai", "sahi hai", "go ahead", "that's right", "that is right", "ho jayega", "ok done"]): return True
    return any(w in YES for w in n.split()) and not is_no(t)

def is_no(t):
    return any(w in NO for w in norm(t).split()) and not has_phrase(t, ["nahi to", "kyun nahi"])

def intents(t):
    n = norm(t); I = {}
    I["dnc"] = has_phrase(t, ["dobara call mat", "call mat karna", "call mat karo", "do not call", "don't call", "dont call", "never call", "mat call karna", "call na karein", "call na karo", "phone mat"])
    I["human"] = has_phrase(t, ["sales representative", "sales rep", "representative se", "rep se baat", "kisi insaan", "insaan se", "human", "real person", "manager se", "manager", "someone else", "executive se", "bande se", "salesman se", "talk to a person", "speak to a person", "speak to someone", "talk to someone", "sales person", "salesperson"])
    I["complaint"] = has_phrase(t, ["galat", "wrong quantity", "wrong order", "incorrect", "kam aaya", "kam mila", "kam deliver", "damaged", "toot", "complaint", "shikayat", "delivery nahi", "nahi aaya", "short", "mistake", "last order", "pichhla order", "pichhle order", "previous order"]) and \
        has_phrase(t, ["galat", "wrong", "incorrect", "kam", "damaged", "toot", "complaint", "shikayat", "nahi aaya", "short", "mistake", "problem", "issue"])
    I["discount"] = has_phrase(t, ["discount", "extra margin", "scheme", "rate kam", "kam rate", "sasta", "cheaper", "better price", "special rate", "offer do", "free", "cashback"]) and not has_phrase(t, ["scheme nahi"])
    I["busy"] = has_phrase(t, ["busy", "vyast", "customer hai", "baad mein", "baad me", "later", "call back", "callback", "kal call", "shaam ko call", "abhi time nahi", "time nahi", "not now", "abhi nahi", "call me", "call kar lena", "call karna baad", "phir call", "dobara call"]) or bool(re.search(r"(after|baad)\s*\d|\d\s*(pm|baje)", n))
    I["wrong_person"] = has_phrase(t, ["wrong number", "galat number", "this is not", "yeh woh nahi", "yeh wo nahi", "not the", "koi aur", "main unka", "woh yahan nahi", "nobody by that name", "who is", "kaun sharma", "nahi hai yeh", "you have the wrong", "wrong person"])
    I["not_interested"] = has_phrase(t, ["not interested", "interested nahi", "nahi chahiye", "rehne do", "koi order nahi", "order nahi", "no order", "nothing today", "aaj nahi", "don't need", "dont need", "need nahi", "zaroorat nahi", "no thanks", "no thank you", "mat bhejo", "nahi lena", "not required"])
    I["stocked"] = has_phrase(t, ["stock bhara", "stock hai", "stock full", "bhara hua", "stocked up", "already have", "enough stock", "plenty", "kaafi stock", "stock pada", "pehle se stock", "have stock"])
    I["competitor"] = has_phrase(t, ["competitor", "dabur", "patanjali", "emami", "bajaj", "kps", "fortune", "dhara", "sundrop", "gemini", "other company", "doosri company", "promotion", "promo", "offer chal", "scheme chal", "kisi aur company", "free de raha", "bonus"])
    I["done_ordering"] = has_phrase(t, ["bas", "that's all", "thats all", "that is all", "nothing else", "aur kuch nahi", "kuch nahi", "itna hi", "enough", "bas itna", "no more", "nothing more", "bs"])
    I["price_q"] = has_phrase(t, ["rate", "price", "kitne ka", "kitna paisa", "mrp", "kya rate", "kitne ki", "cost"]) and not I["discount"]
    I["stock_low"] = has_phrase(t, ["stock kam", "kam hai", "khatam", "low", "running out", "ran out", "almost over", "finish", "khali", "out of", "thoda kam", "nahi bacha", "bacha nahi", "need more"])
    I["same_as_last"] = has_phrase(t, ["same as last", "pichhli baar jitna", "pichli baar jitna", "jitna last", "wahi", "same as before", "same quantity", "usual", "regular"])
    I["vague_qty"] = has_phrase(t, ["a few more", "few more", "thode zyada", "thoda zyada", "thode jyada", "kuch zyada", "thoda aur", "thode aur", "kuch aur", "more than last", "last time se", "pichhli baar se", "pichli baar se", "some more", "little more", "thoda sa"])
    I["abuse"] = has_phrase(t, ["bakwas", "stupid", "idiot", "pagal", "bewakoof", "shut up", "chup", "bloody", "harami"])
    I["remove"] = has_phrase(t, ["hata do", "hatao", "remove", "cancel", "nikal do", "delete", "mat bhejo", "nahi chahiye"])
    I["change"] = has_phrase(t, ["make it", "change", "badal", "instead", "nahi", "no", "actually", "sorry", "wait", "ruko", "not", "ke bajay", "ki jagah", "badhao", "kam karo", "se", "kar do"]) and bool(re.search(r"\d", words_to_digits(t))) or has_phrase(t, ["change", "badal", "nahi", "no", "actually", "wait", "ruko"])
    return I

# ----------------------------------------------------------------- quantities
def words_to_digits(t):
    n = norm(t)
    # ek/do only as numbers when followed by a unit word or after 'ke'
    n = re.sub(r"\b(ek|do|one|two)\b(?=\s+" + UNIT_WORDS + r"\b)", lambda m: str(NUMW[m.group(1)]), n)
    n = re.sub(r"\b(ke|ki|ka)\s+(ek|do)\b", lambda m: m.group(1) + " " + str(NUMW[m.group(2)]), n)
    n = re.sub(r"\b(ek|one)\s+(?=\d)", "", n)
    n = re.sub(r"\b(ek|do|teen|char|chaar|paanch|panch|chhe|saat|aath|nau|one|two|three|four|five)\s+sau\b", lambda m: str(NUMW[m.group(1)] * 100), n)   # 'do sau' = 200
    for w, v in NUMW.items():
        if w in ("ek", "do", "one", "two"): continue
        n = re.sub(r"\b" + w + r"\b", str(v), n)
    return n

def extract_numbers(clause):
    """-> (packs[(value,unit)], qty_tokens[(value, unit_word or None)])  from a digitised clause"""
    packs = []
    def pk(m):
        packs.append((float(m.group(1)), m.group(2))); return " PACK "
    c = clause
    # a number+unit counts as a pack only if it matches a known pack size
    def repl(m):
        v, u = float(m.group(1)), m.group(2)
        key = f"{int(v) if v == int(v) else v}{ {'litre':'l','liter':'l','ltr':'l','gm':'g','gram':'g'}.get(u,u) }"
        if key in KNOWN_PACKS: packs.append((v, u)); return " PACK "
        return m.group(0)
    c = PACK_RE.sub(repl, c)
    qty = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(" + UNIT_WORDS + r"|l|ltr)?\b", c):
        qty.append((float(m.group(1)), (m.group(2) or None)))
    if re.search(r"\b(?:" + "|".join(DOZEN_WORDS) + r")\b", c) and not qty:
        qty.append((1.0, "dozen"))
    return packs, qty

# ----------------------------------------------------------------- product matching
BRAND_KEYS = {"Parachute": ["parachute", "paracute", "parashoot", "coconut oil", "nariyal"], "Saffola": ["saffola", "safola", "sapola"],
              "Livon": ["livon", "lyvon", "leevon"], "Set Wet": ["set wet", "setwet", "set-wet", "set vet"], "Nihar": ["nihar", "neehar"]}
PROD_KEYS = {  # sku -> distinguishing tokens (any)
    "P004": ["jasmine", "chameli"], "P005": ["aloe", "aloevera"], "P006": ["gold"], "P007": ["gold"], "P008": ["active"],
    "P009": ["oats"], "P010": ["oats"], "P011": ["masala"], "P012": ["serum"], "P013": ["serum"], "P014": ["gel"], "P015": ["deo", "deodorant", "spray"],
    "P016": ["cream", "hair cream"], "P019": ["honey", "shahad"], "P020": ["peanut", "butter"]}
PACK_KEY = {"P001": "500ml", "P002": "200ml", "P003": "1l", "P004": "200ml", "P005": "200ml", "P006": "1l", "P007": "5l", "P008": "1l",
            "P009": "500g", "P010": "1kg", "P011": "40g", "P012": "100ml", "P013": "50ml", "P014": "250g", "P015": "150ml",
            "P016": "100g", "P017": "200ml", "P018": "500ml", "P019": "500g", "P020": "340g"}

def pack_key(v, u):
    u = {"litre": "l", "liter": "l", "ltr": "l", "gm": "g", "gram": "g"}.get(u, u)
    return f"{int(v) if v == int(v) else v}{u}"

def match_skus(clause, data, ctx_brand=None, ctx_skus=None, hist_skus=()):
    """Return (candidates[list of sku], resolved: bool, info). `ctx_*` = conversation context used when the clause omits the brand."""
    n = norm(clause); packs, _ = extract_numbers(words_to_digits(clause))
    brand = None
    for b, keys in BRAND_KEYS.items():
        if any(k in n for k in keys): brand = b; break
    prodtok = [s for s, ks in PROD_KEYS.items() if any(k in n.split() or k in n for k in ks)]
    cand = list(data.prod.index)
    explicit = False
    if brand:
        cand = [s for s in cand if data.prod.loc[s, "Brand"] == brand]; explicit = True
    elif "coconut oil" in n or "tel" in n.split():
        cand = [s for s in cand if data.prod.loc[s, "Category"] == "Coconut oil"]; explicit = True
    if prodtok:
        keyset = set(prodtok)
        c2 = [s for s in cand if s in keyset]
        if c2: cand = c2; explicit = True
    if not explicit and ctx_brand:
        cand = [s for s in cand if data.prod.loc[s, "Brand"] == ctx_brand]
    pks = [pack_key(v, u) for v, u in packs]
    if pks:
        c2 = [s for s in cand if PACK_KEY[s] in pks]
        if c2: cand = c2
        elif explicit or ctx_brand: pass
        else: cand = []
    if brand is None and not prodtok and not pks:
        return [], False, {"brand": None}
    # a bare brand mention (no product word) defaults to the retailer's core line only if pack given
    if len(cand) > 1 and pks and not prodtok:   # plain product (no variant word) beats Advansed/variant lines
        core = [s for s in cand if s not in PROD_KEYS]
        if core: cand = core
    if len(cand) > 1 and ctx_skus:
        inter = [s for s in cand if s in ctx_skus]
        if pks and inter: cand = inter
    if len(cand) > 1 and pks:
        h = [s for s in cand if s in hist_skus]
        if len(h) == 1: cand = h
    return cand, len(cand) == 1, {"brand": brand, "packs": pks, "explicit": explicit}

def split_clauses(t):
    n = norm(t)
    parts = re.split(r"\b(?:aur|and|plus|tatha|saath me|saath mein|also|phir|then)\b|,", n)
    return [p.strip() for p in parts if p.strip()]

def parse_items(text, data, ctx_brand=None, ctx_skus=None, hist_skus=()):
    """Parse an utterance into item dicts: {clause, cands, resolved, qty, unit, box, dozen, litres}.
    A clause that has a product or qty becomes an item; qty may be None."""
    items = []
    for cl in split_clauses(text):
        dig = words_to_digits(cl)
        cands, resolved, info = match_skus(cl, data, ctx_brand, ctx_skus, hist_skus)
        packs, qtys = extract_numbers(dig)
        order_verb = bool(re.search(r"\b(chahiye|chahie|bhej|bhejo|bhejna|dena|de do|dijiye|order|send|want|need|lagao|laga do|mangwa|lena|add|give|de dena|de dijiye)\b", dig))
        if not cands and not qtys:
            continue
        q = unit = None; box = dozen = litres = False
        if qtys:
            v, u = qtys[0]
            if len(qtys) > 1:
                if "instead of" in dig: v, u = qtys[0]
                elif re.search(r"\b(nahi|no|not|nai)\b", dig): v, u = qtys[-1]   # '10 pieces nahi 10 box' -> last wins
                else:
                    for vv, uu in qtys:
                        if uu: v, u = vv, uu; break
            q = v; unit = u
            if u in BOX_WORDS: box = True
            elif u in DOZEN_WORDS: dozen = True; q = v * 12
            elif u in ("litre", "litres", "ltr", "liter", "liters", "l"): litres = True
        if dozen is False and re.search(r"\b(?:" + "|".join(DOZEN_WORDS) + r")\b", dig) and q is not None and not box:
            q = q * 12; dozen = True
        items.append({"clause": cl, "cands": cands, "resolved": resolved, "qty": q, "unit": unit, "box": box,
                      "dozen": dozen, "litres": litres, "order_verb": order_verb, "info": info})
    return items

def has_signal(text):
    ts = set(toks(text))
    if re.search(r"\d", text) or any(ord(c) > 0x900 for c in text): return True
    return bool(ts & (HI_MARKERS | EN_WORDS | YES | NO | PRODUCT_VOCAB | set(NUMW)))

def bare_number(text):
    """If the utterance is essentially 'a number' (e.g. 'nahi 15 kar do', 'make it 15') return it."""
    dig = words_to_digits(text); packs, q = extract_numbers(dig)
    return (q[0][0], q[0][1]) if q else None

def parse_callback_time(text):
    n = norm(text)
    m = re.search(r"(?:after|baad|by|at|around)?\s*(\d{1,2})\s*(?::\d{2})?\s*(am|pm|baje)?", n)
    when = None
    if "kal" in n.split() or "tomorrow" in n: when = "tomorrow"
    if re.search(r"shaam|evening|sham", n): when = (when + " evening") if when else "evening (17:00-19:00)"
    elif re.search(r"subah|morning", n): when = (when + " morning") if when else "morning (10:00-12:00)"
    elif re.search(r"dopahar|afternoon", n): when = (when + " afternoon") if when else "afternoon (12:00-14:00)"
    if m and (m.group(2) or "after" in n or "baad" in n or "baje" in n) and 1 <= int(m.group(1)) <= 12:
        h = int(m.group(1)); ap = m.group(2)
        if ap == "pm" or (ap in (None, "baje") and h <= 8): h = h % 12 + 12
        when = (when + " " if when else "") + f"after {h:02d}:00"
    return when or "later (preferred window)"
