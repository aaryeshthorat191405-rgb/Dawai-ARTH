"""FRESH set #3: written AFTER the lexicon/model fixes, never used for tuning. Final check only."""
import json
E, T, N, PH, CL, NU, FA, U = ("EMERGENCY", "MEDICINE_TAKEN", "MEDICINE_NEXT", "FIND_PHARMACY",
                              "FIND_CLINIC", "CALL_NURSE", "CALL_FAMILY", "UNKNOWN")
core = {
"en": [("my heart is pounding and i feel dizzy", E), ("i slipped and hit my head", E), ("i am short of breath", E), ("someone call an ambulance", E),
       ("i had both tablets", T), ("medicine taken", T), ("what is due next", N), ("where is the closest pharmacy", PH),
       ("which hospital is near me", CL), ("i want the nurse", NU), ("ring my daughter", FA),
       ("tell me the time", U), ("i like this song", U), ("my shoulder aches", U), ("it is raining outside", U), ("my grandson is studying", U)],
"hi": [("बाथरूम में फिसल गया", E), ("सांस अटक रही है", E), ("jaldi se ambulance bulao", E),
       ("dawai kha li", T), ("गोली ले ली है", T), ("अब कौन सी दवा है", N), ("paas ki dawai ki dukaan", PH), ("अस्पताल का रास्ता", CL),
       ("nurse se baat karni hai", NU), ("बेटे को कॉल लगाओ", FA),
       ("aaj ka akhbar", U), ("mere kandhe mein dard hai", U), ("baarish ho rahi hai", U), ("kya khana banega", U)],
"mr": [("मदत करा लवकर", E), ("औषध घेतलंय", T), ("आता कोणतं औषध", N), ("मेडिकल कुठे आहे", PH), ("डॉक्टर कुठे भेटतील", CL),
       ("नर्सशी बोलायचंय", NU), ("मुलीला फोन करा", FA), ("आज काय बातमी", U), ("खांदा दुखतोय", U)],
"ta": [("என்னால் மூச்சே விட முடியலை", E), ("மாத்திரை சாப்பிட்டேன்", T), ("அடுத்தது எந்த மருந்து", N), ("மருந்தகம் எங்கே", PH),
       ("டாக்டர் எங்கே கிடைப்பார்", CL), ("நர்ஸிடம் பேசணும்", NU), ("மகளுக்கு போன் பண்ணு", FA), ("இன்று செய்தி என்ன", U), ("தோள் வலிக்குது", U)],
"bn": [("আমি পড়ে গেছি", E), ("ট্যাবলেট খেয়ে নিয়েছি", T), ("এরপর কোন ওষুধ", N), ("কাছে ওষুধের দোকান আছে", PH),
       ("ডাক্তারের কাছে যেতে চাই", CL), ("নার্সের সাথে কথা বলব", NU), ("মেয়েকে কল করো", FA), ("আজকের খবর কী", U), ("কাঁধে ব্যথা", U)],
"te": [("నాకు ఊపిరి సరిగా ఆడటంలేదు", E), ("మాత్ర వేసుకున్నాను", T), ("ఇప్పుడు ఏ మందు వేసుకోవాలి", N), ("మందుల దుకాణం చూపించండి", PH),
       ("డాక్టర్ దగ్గరికి వెళ్ళాలి", CL), ("నర్సుతో మాట్లాడాలి", NU), ("కూతురికి ఫోన్ చేయండి", FA), ("ఈరోజు వార్తలు ఏమిటి", U), ("భుజం నొప్పిగా ఉంది", U)],
"gu": [("મને બહુ ચક્કર આવે છે અને પડી ગયો", E), ("ગોળી લઈ લીધી છે", T), ("હવે કઈ ગોળી લેવાની", N), ("નજીકની દવાની દુકાન", PH),
       ("ડૉક્ટર ક્યાં મળશે", CL), ("નર્સ સાથે વાત કરાવો", NU), ("દીકરીને ફોન લગાવો", FA), ("આજના સમાચાર શું છે", U), ("ખભામાં દુખે છે", U)],
}
rows = [{"text": t, "intent": i, "lang": l, "group": "core"} for l, it in core.items() for t, i in it]
with open("fresh_set.jsonl", "w", encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "fresh rows written")
