"""Generate synthetic multilingual intent data for Dawai ARTH.
Languages: en, hi (Devanagari + romanized), mr, ta, bn, te, gu (native script + romanized).
Output: data/intents.jsonl  ({"text":..., "intent":..., "lang":...})
"""
import json, random, os

random.seed(7)

P = {
"EMERGENCY": {
 "en": ["help me", "i need help", "emergency", "call ambulance", "i fell down", "chest pain", "i cannot breathe", "save me", "call 108", "call 112"],
 "hi": ["बचाओ", "मदद करो", "मुझे बचाओ", "एम्बुलेंस बुलाओ", "सीने में दर्द है", "साँस नहीं आ रही", "मैं गिर गया", "bachao", "madad karo", "ambulance bulao", "seene mein dard", "saans nahi aa rahi", "gir gaya hu"],
 "mr": ["वाचवा", "मदत करा", "रुग्णवाहिका बोलवा", "छातीत दुखतंय", "मी पडलो", "vachva", "madat kara", "ambulance bolva", "chhatit dukhtay"],
 "ta": ["உதவி", "காப்பாற்றுங்கள்", "ஆம்புலன்ஸ் அழையுங்கள்", "நெஞ்சு வலிக்கிறது", "மூச்சு விட முடியவில்லை", "udhavi", "kaapathunga", "nenju valikkudhu"],
 "bn": ["বাঁচাও", "সাহায্য করো", "অ্যাম্বুলেন্স ডাকো", "বুকে ব্যথা", "শ্বাস নিতে পারছি না", "bachao", "sahajyo koro", "buke betha"],
 "te": ["కాపాడండి", "సహాయం చేయండి", "అంబులెన్స్ పిలవండి", "ఛాతీలో నొప్పి", "kapadandi", "sahayam cheyandi", "ambulance pilavandi"],
 "gu": ["બચાવો", "મદદ કરો", "એમ્બ્યુલન્સ બોલાવો", "છાતીમાં દુખાવો", "bachavo", "madad karo", "chhati ma dukhavo"],
},
"MEDICINE_TAKEN": {
 "en": ["i took my medicine", "i have taken the tablet", "medicine done", "yes i took it", "taken", "i ate the pill"],
 "hi": ["दवाई ले ली", "गोली खा ली", "हाँ ले ली", "दवा खा ली", "dawai le li", "goli kha li", "haan le li", "dawa kha li", "le liya"],
 "mr": ["औषध घेतलं", "गोळी घेतली", "हो घेतली", "aushadh ghetla", "goli ghetli", "ho ghetli"],
 "ta": ["மருந்து சாப்பிட்டேன்", "மாத்திரை எடுத்துக்கொண்டேன்", "ஆமாம் சாப்பிட்டேன்", "marundhu saapitten", "mathirai eduthukitten"],
 "bn": ["ওষুধ খেয়েছি", "ট্যাবলেট খেয়েছি", "হ্যাঁ খেয়েছি", "oshudh kheyechi", "tablet kheyechi"],
 "te": ["మందు వేసుకున్నాను", "మాత్ర వేసుకున్నాను", "అవును వేసుకున్నాను", "mandu vesukunnanu", "matra vesukunnanu"],
 "gu": ["દવા લઈ લીધી", "ગોળી લીધી", "હા લીધી", "dawa lai lidhi", "goli lidhi"],
},
"MEDICINE_NEXT": {
 "en": ["which medicine now", "what medicine next", "when is my next tablet", "what should i take now", "medicine time"],
 "hi": ["अब कौन सी दवाई लेनी है", "अगली दवा कब है", "दवाई का समय", "ab kaun si dawai leni hai", "agli dawa kab hai", "dawai ka time kya hai"],
 "mr": ["आता कोणते औषध घ्यायचे", "पुढची गोळी कधी", "ata konte aushadh ghyaych", "pudhchi goli kadhi"],
 "ta": ["இப்போது எந்த மருந்து", "அடுத்த மாத்திரை எப்போது", "ippo endha marundhu", "aduttha mathirai eppo"],
 "bn": ["এখন কোন ওষুধ", "পরের ওষুধ কখন", "ekhon kon oshudh", "porer oshudh kokhon"],
 "te": ["ఇప్పుడు ఏ మందు", "తరువాత మాత్ర ఎప్పుడు", "ippudu e mandu", "tarvata matra eppudu"],
 "gu": ["હવે કઈ દવા", "આગલી દવા ક્યારે", "have kai dawa", "aagli dawa kyare"],
},
"FIND_PHARMACY": {
 "en": ["find a pharmacy", "medical store near me", "where is the nearest chemist", "i need to buy medicine", "pharmacy nearby"],
 "hi": ["दवाई की दुकान कहाँ है", "पास में मेडिकल स्टोर", "नजदीकी केमिस्ट", "dawai ki dukaan kahan hai", "paas mein medical store", "nazdeeki chemist"],
 "mr": ["जवळचे औषधाचे दुकान", "मेडिकल स्टोअर कुठे आहे", "jawal medical store", "aushadhachi dukan kuthe"],
 "ta": ["அருகில் மருந்து கடை", "மெடிக்கல் ஸ்டோர் எங்கே", "arugil marundhu kadai", "medical store enge"],
 "bn": ["কাছে ওষুধের দোকান", "ফার্মেসি কোথায়", "kachhe oshudher dokan", "pharmacy kothay"],
 "te": ["దగ్గరలో మందుల షాపు", "మెడికల్ షాప్ ఎక్కడ", "daggarlo mandula shop", "medical shop ekkada"],
 "gu": ["નજીકમાં દવાની દુકાન", "મેડિકલ સ્ટોર ક્યાં છે", "najik dawa ni dukan", "medical store kya che"],
},
"FIND_CLINIC": {
 "en": ["find a doctor", "clinic near me", "nearest hospital", "i want to see a doctor", "doctor nearby"],
 "hi": ["डॉक्टर कहाँ मिलेगा", "पास में क्लिनिक", "नजदीकी अस्पताल", "doctor kahan milega", "paas mein clinic", "nazdeeki hospital", "doctor ko dikhana hai"],
 "mr": ["जवळचा दवाखाना", "डॉक्टर कुठे आहेत", "jawalcha dawakhana", "doctor kuthe ahet"],
 "ta": ["அருகில் மருத்துவமனை", "டாக்டரை பார்க்க வேண்டும்", "arugil marutthuvamanai", "doctor paakkanum"],
 "bn": ["কাছে হাসপাতাল", "ডাক্তার দেখাতে চাই", "kachhe hospital", "doctor dekhate chai"],
 "te": ["దగ్గరలో ఆసుపత్రి", "డాక్టర్‌ను చూడాలి", "daggarlo hospital", "doctor ni chudali"],
 "gu": ["નજીકમાં દવાખાનું", "ડૉક્ટરને બતાવવું છે", "najik dawakhanu", "doctor ne batavvu che"],
},
"CALL_NURSE": {
 "en": ["call the nurse", "i need a nurse", "connect me to nurse", "nurse please"],
 "hi": ["नर्स को फोन लगाओ", "नर्स बुलाओ", "मुझे नर्स चाहिए", "nurse ko phone lagao", "nurse bulao", "mujhe nurse chahiye"],
 "mr": ["नर्सला फोन करा", "मला नर्स हवी", "nurse la phone kara", "mala nurse havi"],
 "ta": ["நர்சை அழையுங்கள்", "எனக்கு நர்ஸ் வேண்டும்", "nurse ai azhaiyungal", "enakku nurse vennum"],
 "bn": ["নার্সকে ফোন করো", "আমার নার্স দরকার", "nurse ke phone koro", "amar nurse dorkar"],
 "te": ["నర్సుకు ఫోన్ చేయండి", "నాకు నర్సు కావాలి", "nursu ku phone cheyandi", "naku nurse kavali"],
 "gu": ["નર્સને ફોન કરો", "મને નર્સ જોઈએ", "nurse ne phone karo", "mane nurse joie"],
},
"CALL_FAMILY": {
 "en": ["call my son", "call my daughter", "phone my family", "call beta", "i want to talk to my son"],
 "hi": ["बेटे को फोन करो", "बेटी को फोन लगाओ", "घर पर फोन करो", "bete ko phone karo", "beti ko phone lagao", "ghar par phone karo", "beta ko bulao"],
 "mr": ["मुलाला फोन करा", "मुलीला फोन लावा", "mulala phone kara", "mulila phone lava"],
 "ta": ["மகனுக்கு போன் செய்", "மகளுக்கு போன் செய்", "maganukku phone pannu", "magalukku phone pannu"],
 "bn": ["ছেলেকে ফোন করো", "মেয়েকে ফোন করো", "chheleke phone koro", "meyeke phone koro"],
 "te": ["కొడుకుకు ఫోన్ చేయండి", "కూతురికి ఫోన్ చేయండి", "koduku ku phone cheyandi", "kuturu ki phone cheyandi"],
 "gu": ["દીકરાને ફોન કરો", "દીકરીને ફોન કરો", "dikra ne phone karo", "dikri ne phone karo"],
},
"UNKNOWN": {
 "en": ["hello", "good morning", "what is the weather", "tell me a joke", "play music", "thank you", "who are you"],
 "hi": ["नमस्ते", "सुप्रभात", "मौसम कैसा है", "गाना सुनाओ", "धन्यवाद", "namaste", "mausam kaisa hai", "gaana sunao", "dhanyavaad", "kya haal hai"],
 "mr": ["नमस्कार", "आभारी आहे", "namaskar", "gaan lava", "kasa kay"],
 "ta": ["வணக்கம்", "நன்றி", "vanakkam", "nandri", "paattu podu"],
 "bn": ["নমস্কার", "ধন্যবাদ", "nomoshkar", "dhonnobad", "gaan chalao"],
 "te": ["నమస్కారం", "ధన్యవాదాలు", "namaskaram", "dhanyavadalu"],
 "gu": ["નમસ્તે", "આભાર", "namaste", "aabhar", "gaanu vagado"],
},
}

PREFIX = ["", "", "", "please ", "arre ", "ji ", "bhai ", "सुनो ", "कृपया ", "beta ", "dawai arth ", "ए ", "hey "]
SUFFIX = ["", "", "", " please", " ji", " जी", " na", " jaldi", " ", "."]
FILLER = ["um ", "uh ", "hmm ", "अरे ", ""]


def noise(s):
    """Simulate small ASR/spelling errors."""
    if len(s) > 5 and random.random() < 0.3:
        i = random.randrange(1, len(s) - 1)
        mode = random.choice(["drop", "dup", "swap"])
        if mode == "drop":
            s = s[:i] + s[i + 1:]
        elif mode == "dup":
            s = s[:i] + s[i] + s[i:]
        else:
            s = s[:i] + s[i + 1] + s[i] + s[i + 2:]
    return s


def load_phrases():
    """Original phrases + phrases_extra (v2), merged. Returns {intent: {lang: [phrases]}}."""
    import copy, itertools
    from phrases_extra import X, STATEMENT_NEG, BODY_NEG
    allp = copy.deepcopy(P)
    for intent, langs in X.items():
        for lang, ph in langs.items():
            allp[intent].setdefault(lang, []).extend(ph)
    unk = allp["UNKNOWN"]
    for lang, specs in STATEMENT_NEG.items():
        for tpl, slots in specs:
            for p_, w_ in itertools.product(slots["p"], slots["w"]):
                unk.setdefault(lang, []).append(tpl.format(p=p_, w=w_))
    for lang, tpl in (("hi", "{b} mein dard hai"), ("en", "my {b} is hurting")):
        for b in BODY_NEG[lang]:
            unk[lang].append(tpl.format(b=b))
    from phrases_extra import ACHE, ACHE_ROMAN, CHAT, EMG_MORE
    for table in (ACHE, ACHE_ROMAN):
        for lang, (bodies, tpl) in table.items():
            unk.setdefault(lang, []).extend(tpl.format(b=b) for b in bodies)
    for lang, ph in CHAT.items():
        unk.setdefault(lang, []).extend(ph)
    for lang, ph in EMG_MORE.items():
        allp["EMERGENCY"].setdefault(lang, []).extend(ph)
    return allp


def heldout_texts():
    """Texts of the independent eval/blind sets: must never appear in training."""
    out = set()
    for fn in ("eval/eval_set.jsonl", "eval/blind_set.jsonl"):
        if os.path.exists(fn):
            out |= {json.loads(l)["text"].strip().lower() for l in open(fn, encoding="utf-8")}
    return out


REPS = {"UNKNOWN": 8}   # UNKNOWN has many distinct phrases already -> fewer noisy copies each
DEFAULT_REPS = 12


def main():
    allp = load_phrases()
    banned = heldout_texts()
    rows, dropped, base_id = [], 0, 0
    for intent, langs in allp.items():
        for lang, phrases in langs.items():
            for ph in dict.fromkeys(phrases):          # de-duplicate, keep order
                if ph.strip().lower() in banned:
                    dropped += 1
                    continue
                base_id += 1
                for _ in range(REPS.get(intent, DEFAULT_REPS)):
                    t = random.choice(PREFIX) + random.choice(FILLER) + ph + random.choice(SUFFIX)
                    t = noise(t.strip().lower())
                    rows.append({"text": t, "intent": intent, "lang": lang, "base": base_id})
    random.shuffle(rows)
    os.makedirs("data", exist_ok=True)
    with open("data/intents.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cnt = {}
    for r in rows:
        cnt[r["intent"]] = cnt.get(r["intent"], 0) + 1
    print(f"wrote {len(rows)} rows from {base_id} distinct base phrases "
          f"({dropped} dropped because they matched eval/blind texts)")
    print("rows per intent:", cnt)


if __name__ == "__main__":
    main()
