"""Native-script front end for the rule NLU.

Why this exists: Chrome's Hindi speech recognition (hi-IN) returns Devanagari ("हां जी बात कर सकते हैं"), but every rule in nlu.py
(yes/no, intents, product names, quantities) is written against romanised Hinglish ("haan ji baat kar sakte hain"). Without this layer the
agent heard words it could not read and fell back to "Maaf kijiye, awaaz clear nahi aayi".

romanize() maps Devanagari to the romanised keys the rules already use:
  1. all Unicode decimal digits (Devanagari, Tamil, Bengali, ...) become ASCII digits;
  2. each Devanagari word is looked up in a domain lexicon (yes/no, number words, units, brands, intents, objections);
  3. unknown Devanagari words get a plain phonetic transliteration so nothing is silently dropped.
Latin words pass through untouched, so mixed speech ("order confirm कर दीजिए") works. Pure, deterministic, no network."""
import re
import unicodedata

def _canon(w):
    """Spelling variants that speech recognisers use interchangeably: nukta, chandrabindu vs anusvara, ZWJ/ZWNJ."""
    return w.replace("़", "").replace("ँ", "ं").replace("‍", "").replace("‌", "")

_LEX_SRC = {
    # --- agreement / refusal
    "haan": "हाँ हां हा हाँजी हांजी होय", "ji": "जी", "nahi": "नहीं नही नाही नहि ना", "mat": "मत", "theek": "ठीक ठिक", "bilkul": "बिल्कुल बिलकुल",
    "sahi": "सही", "accha": "अच्छा अच्छी अच्छे", "confirm": "कन्फर्म कंफर्म कॉन्फर्म", "okay": "ओके", "yes": "यस", "no": "नो", "ok": "",
    # --- verbs / intent words
    "hai": "है", "hain": "हैं", "tha": "था", "the": "थे", "hoon": "हूं हूँ", "ho": "हो", "kar": "कर", "karo": "करो", "kardo": "करदो", "kijiye": "कीजिए कीजिये कीजिए",
    "dijiye": "दीजिए दीजिये दीजिए", "dena": "देना", "do": "दो", "de": "दे", "dedo": "देदो", "bhej": "भेज", "bhejo": "भेजो", "bhejna": "भेजना", "bhijwa": "भिजवा",
    "chahiye": "चाहिए चाहिये चाहिऐ", "chahie": "", "lena": "लेना", "lagao": "लगाओ", "laga": "लगा", "karna": "करना", "karni": "करनी", "karwa": "करवा", "karao": "कराओ",
    "batao": "बताओ", "bataiye": "बताइए बताइये बताईये", "boliye": "बोलिए बोलिये", "bolo": "बोलो", "sunao": "सुनाओ", "sakte": "सकते", "sakta": "सकता", "sakti": "सकती",
    "baat": "बात", "samajh": "समझ", "dekhte": "देखते", "rehne": "रहने", "hatao": "हटाओ", "hata": "हटा", "nikal": "निकाल", "badal": "बदल", "badhao": "बढ़ाओ बढाओ",
    "bhej_do": "", "order": "ऑर्डर आर्डर ऑडर", "place": "प्लेस", "cancel": "कैंसिल कैन्सिल", "call": "कॉल कौल", "phone": "फोन फ़ोन", "number": "नंबर नम्बर",
    # --- function words
    "aur": "और औऱ", "ya": "या", "toh": "तो", "bhi": "भी", "hi": "ही", "ke": "के", "ki": "की", "ka": "का", "ko": "को", "se": "से", "mein": "में मे", "par": "पर",
    "liye": "लिए लिये", "wala": "वाला", "wali": "वाली", "kya": "क्या", "kuch": "कुछ", "kitna": "कितना", "kitne": "कितने", "kitni": "कितनी", "kaun": "कौन",
    "main": "मैं मैंने", "mujhe": "मुझे", "humein": "हमें", "hum": "हम", "aap": "आप", "aapko": "आपको", "aapka": "आपका", "aapke": "आपके", "mera": "मेरा", "meri": "मेरी",
    "yeh": "यह ये", "woh": "वह वो", "is": "इस", "us": "उस", "bas": "बस", "sirf": "सिर्फ़ सिर्फ", "abhi": "अभी", "baad": "बाद", "pehle": "पहले", "phir": "फिर", "tab": "तब",
    "kal": "कल", "aaj": "आज", "shaam": "शाम", "subah": "सुबह", "dopahar": "दोपहर", "raat": "रात", "baje": "बजे", "time": "टाइम समय", "din": "दिन", "dobara": "दोबारा दुबारा",
    "zyada": "ज्यादा ज़्यादा ज्यादा", "kam": "कम", "thoda": "थोड़ा थोडा", "thode": "थोड़े थोडे", "thodi": "थोड़ी", "sab": "सब", "itna": "इतना", "itni": "इतनी", "itne": "इतने", "milega": "मिलेगा", "milegi": "मिलेगी", "chahta": "चाहता", "chahte": "चाहते", "dekh": "देख", "lo": "लो", "na": "", "wahi": "वही", "same": "सेम", "jitna": "जितना",
    "pichhli": "पिछली पिछली पिछ्ली", "pichhle": "पिछले", "pichla": "पिछला", "baar": "बार", "last": "लास्ट", "usual": "यूजुअल", "regular": "रेगुलर", "aaya": "आया", "aayi": "आई",
    "mila": "मिला", "mili": "मिली", "hua": "हुआ", "gaya": "गया", "gayi": "गयी गई", "khatam": "खत्म खतम", "bhara": "भरा", "bacha": "बचा", "kaafi": "काफी काफ़ी", "stock": "स्टॉक",
    "pata": "पता", "malum": "मालूम", "dukaan": "दुकान", "dukan": "दुकान", "bhaiya": "भैया", "sir": "सर", "madam": "मैडम", "namaste": "नमस्ते", "dhanyavaad": "धन्यवाद", "shukriya": "शुक्रिया",
    # --- commercial words / objections
    "rate": "रेट भाव दाम", "price": "प्राइस कीमत", "mrp": "एमआरपी", "discount": "डिस्काउंट छूट", "scheme": "स्कीम", "offer": "ऑफर", "free": "फ्री", "cashback": "कैशबैक",
    "margin": "मार्जिन", "sasta": "सस्ता", "cheaper": "", "busy": "बिज़ी बिजी", "vyast": "व्यस्त", "customer": "कस्टमर", "galat": "गलत ग़लत", "shikayat": "शिकायत",
    "complaint": "कम्प्लेंट कंप्लेंट", "kharab": "खराब ख़राब", "toot": "टूट टूटा", "damaged": "डैमेज", "problem": "प्रॉब्लम", "mistake": "गलती", "manager": "मैनेजर", "salesman": "सेल्समैन",
    "sales": "सेल्स", "rep": "रेप", "representative": "रिप्रेजेंटेटिव रिप्रेजेन्टेटिव", "insaan": "इंसान", "executive": "एक्जीक्यूटिव एग्जीक्यूटिव", "human": "ह्यूमन", "person": "पर्सन",
    "interested": "इंटरेस्टेड", "zaroorat": "ज़रूरत जरूरत", "need": "नीड", "company": "कंपनी कम्पनी", "doosri": "दूसरी", "dabur": "डाबर", "patanjali": "पतंजलि", "emami": "इमामी",
    "bajaj": "बजाज", "competitor": "कॉम्पिटीटर", "promotion": "प्रमोशन", "wrong": "रॉन्ग", "english": "इंग्लिश अंग्रेजी अंग्रेज़ी", "hindi": "हिंदी हिन्दी",
    # --- units
    "piece": "पीस पीसेस", "pieces": "", "packet": "पैकेट", "pack": "पैक", "litre": "लीटर लिटर", "ltr": "", "ml": "एमएल मिली मि.ली", "gram": "ग्राम", "kg": "किलो किलोग्राम केजी",
    "darjan": "दर्जन", "dozen": "डज़न डजन", "dabba": "डिब्बा डब्बा", "peti": "पेटी", "carton": "कार्टन", "box": "बॉक्स बाक्स", "sachet": "सैशे सैचेट", "bottle": "बोतल बॉटल", "case": "केस",
    # --- brands / products
    "parachute": "पैराशूट पेराशूट पैराशुट पैरासूट पराशूट", "saffola": "सफोला सफ़ोला सैफोला सफॉला", "livon": "लिवॉन लिवोन लाइवॉन", "nihar": "निहार", "set": "सेट", "wet": "वेट",
    "nariyal": "नारियल", "tel": "तेल", "coconut": "कोकोनट", "oil": "ऑयल", "gold": "गोल्ड", "active": "एक्टिव", "oats": "ओट्स ओट्स", "masala": "मसाला", "honey": "हनी", "shahad": "शहद",
    "peanut": "पीनट", "butter": "बटर", "serum": "सीरम", "gel": "जेल", "deo": "डियो डिओ", "deodorant": "डियोडोरेंट डिओडोरेंट", "cream": "क्रीम", "hair": "हेयर बाल", "jasmine": "जैस्मीन",
    "chameli": "चमेली", "aloe": "एलो", "vera": "वेरा", "aloevera": "एलोवेरा", "advansed": "एडवांस्ड एडवांस", "naturals": "नेचुरल्स",
    # --- number words (Devanagari -> the romanised words in nlu.NUMW)
    "ek": "एक", "teen": "तीन", "char": "चार", "paanch": "पांच पाँच पाच", "chhe": "छह छः छे छ", "saat": "सात", "aath": "आठ", "nau": "नौ", "das": "दस",
    "gyarah": "ग्यारह", "barah": "बारह", "terah": "तेरह", "chaudah": "चौदह", "pandrah": "पंद्रह पन्द्रह", "solah": "सोलह", "satrah": "सत्रह", "atharah": "अठारह", "unnis": "उन्नीस",
    "bees": "बीस", "pachees": "पच्चीस पचीस", "tees": "तीस", "chalis": "चालीस", "pachas": "पचास", "saathh": "साठ", "sattar": "सत्तर", "assi": "अस्सी", "nabbe": "नब्बे", "sau": "सौ",
}
LEX = {}
for roman, forms in _LEX_SRC.items():
    for f in forms.split():
        LEX[_canon(f)] = roman
for d, r in (("हाँ", "haan"), ("हां", "haan"), ("जी", "ji"), ("हो", "ho"), ("दो", "do")): LEX[_canon(d)] = r      # explicit: 'do' stays 'do' (two / give) exactly like the romanised rules

# ---- generic phonetic transliteration for Devanagari words not in the lexicon
_CONS = {"क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ng", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n", "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
         "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n", "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh", "ष": "sh",
         "स": "s", "ह": "h", "ळ": "l", "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "r", "ढ़": "rh", "फ़": "f"}
_VOW = {"अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऑ": "o", "ऍ": "e"}
_MATRA = {"ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॉ": "o", "ॅ": "e"}
def _translit(w):
    out = []; i = 0
    while i < len(w):
        c = w[i]
        if c in _CONS:
            out.append(_CONS[c]); nxt = w[i + 1] if i + 1 < len(w) else ""
            if nxt in _MATRA: out.append(_MATRA[nxt]); i += 1
            elif nxt == "्": i += 1                                    # virama: conjunct, no vowel
            elif nxt: out.append("a")                                     # inherent vowel; dropped at word end (schwa deletion)
        elif c in _VOW: out.append(_VOW[c])
        elif c in ("ं", "ँ"): out.append("n")
        elif c == "ः": out.append("h")
        elif c.isalnum() and ord(c) < 0x900: out.append(c)
        i += 1
    return "".join(out)

_DEVA = re.compile(r"[ऀ-ॿ]")
def _digits(t):
    """Any Unicode decimal digit (Devanagari, Bengali, Tamil, Gujarati, ...) -> ASCII."""
    return "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() and unicodedata.category(c) == "Nd" else c for c in t)

def romanize(text):
    """Devanagari -> the romanised words the rule NLU understands. Latin text and digits are left as they are."""
    text = _digits(text)
    if not _DEVA.search(text): return text
    def conv(m):
        w = m.group(0); c = _canon(w)
        if c in LEX: return LEX[c]
        # strip trailing matra-less danda etc. then try again without a final anusvara
        if c.rstrip("ं") in LEX: return LEX[c.rstrip("ं")]
        return _translit(c)
    return re.sub(r"[ऀ-ॿ]+", conv, text.replace("।", " ").replace("॥", " "))
