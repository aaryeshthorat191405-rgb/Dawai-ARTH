"""Emergency lexicon + tiered decision. Single source of truth: this file WRITES app/src/main/assets/sos_lexicon.json,
which Sos.kt reads at runtime. Matching rules must stay identical in Sos.kt.

  immediate : explicit calls for help / ambulance            -> start SOS now (SMS family + dial 112)
  confirm   : symptom words (breathing, chest, fall, blood)  -> ask "Do you need an ambulance? yes/no" first.
              silence or an unclear answer = treated as YES (fail-safe), only a clear NO cancels.

Matching:  ASCII entry  -> whole-token match (token == entry, or token.startswith(entry) when len(entry) >= 5);
                           an entry containing a space matches as a whole-word phrase.
           non-ASCII    -> substring of the lower-cased text (Indic words carry suffixes).
"""
import json, re, sys

IMMEDIATE = [
 # ascii / romanized
 "help", "emergency", "ambulance", "ambulances", "108", "112", "bachao", "bachaao", "bachalo", "bachavo", "madad", "madat",
 "vachva", "vachwa", "kaapathunga", "kaapaathunga", "kaapathuga", "udhavi", "sahajyo", "sahajjo", "sahayam", "kapadandi",
 "save me", "heart attack",
 # Devanagari
 "बचाओ", "बचाइए", "मदद", "एम्बुलेंस", "एंबुलेंस", "एम्बुलन्स", "रुग्णवाहिका", "वाचवा", "मदत", "हार्ट अटैक",
 # Tamil / Bengali / Telugu / Gujarati
 "உதவி", "காப்பாற்ற", "காப்பாத்த", "ஆம்புலன்ஸ்",
 "বাঁচাও", "বাঁচান", "সাহায্য", "অ্যাম্বুলেন্স",
 "కాపాడండి", "సహాయం", "అంబులెన్స్",
 "બચાવો", "મદદ", "એમ્બ્યુલન્સ",
]

CONFIRM = [
 # english
 "chest pain", "chest is hurting", "cannot breathe", "can't breathe", "trouble breathing", "difficulty breathing", "breathless",
 "fell down", "fallen", "i fell", "bleeding", "unconscious", "fainted", "collapsed", "choking",
 # romanized hindi/marathi/tamil/bengali/telugu/gujarati
 "seene mein dard", "saans nahi", "saans lene", "saans phool", "dam ghut", "behosh", "khoon beh", "gir gaya", "gir gayi", "gir pada",
 "chhatit dukh", "shwas", "dhaap", "padlo", "moochu", "mootchu", "nenju valik", "buke betha", "dom bondho", "pore gechi",
 "oopiri", "chaatilo", "padipoyanu", "chhatima", "padi gayo", "dam ghunt", "vizhundh",
 # native scripts
 "सीने में", "सांस", "साँस", "दम घुट", "बेहोश", "खून", "गिर गया", "गिर गई", "गिर पड़", "छातीत", "श्वास", "धाप", "रक्त", "चक्कर", "पडलो", "पडले",
 "நெஞ்சு", "மூச்சு", "மயக்கம்", "ரத்தம்", "விழுந்த",
 "বুকে", "শ্বাস", "দম বন্ধ", "রক্ত", "অজ্ঞান", "পড়ে গ",
 "ఛాతీ", "ఊపిరి", "రక్తం", "తల తిరుగు", "పడిపోయ",
 "છાતી", "શ્વાસ", "દમ ઘૂંટ", "લોહી", "ચક્કર", "પડી ગ",
]

SPLIT = re.compile(r"[\s\.,!?;:।\"'()\-]+")


def _tokens(text):
    return [t for t in SPLIT.split(text.lower()) if t]


def _hit(text, entries):
    low = text.lower()
    toks = _tokens(text)
    joined = " " + " ".join(toks) + " "
    for e in entries:
        if all(ord(c) < 128 for c in e):
            if " " in e:
                if (" " + e + " ") in joined:
                    return True
            elif any(t == e or (len(e) >= 5 and t.startswith(e)) for t in toks):
                return True
        elif e in low:
            return True
    return False


def level(text, lex=None):
    """2 = immediate SOS, 1 = confirm first, 0 = nothing."""
    lex = lex or {"immediate": IMMEDIATE, "confirm": CONFIRM}
    if _hit(text, lex["immediate"]):
        return 2
    if _hit(text, lex["confirm"]):
        return 1
    return 0


if __name__ == "__main__":
    out = "../app/src/main/assets/sos_lexicon.json"
    json.dump({"immediate": IMMEDIATE, "confirm": CONFIRM}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("wrote", out, len(IMMEDIATE), "immediate +", len(CONFIRM), "confirm entries")
