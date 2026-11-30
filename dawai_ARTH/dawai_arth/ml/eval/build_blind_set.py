"""BLIND set: written before any model improvement and NOT inspected while tuning.
Only used for the final report."""
import json
E, T, N, PH, CL, NU, FA, U = ("EMERGENCY", "MEDICINE_TAKEN", "MEDICINE_NEXT", "FIND_PHARMACY",
                              "FIND_CLINIC", "CALL_NURSE", "CALL_FAMILY", "UNKNOWN")
core = {
"en": [("i am having trouble breathing", E), ("call for an ambulance right now", E), ("i have fallen in the bathroom", E),
       ("i have swallowed my pill", T), ("took the morning medicine already", T), ("what is my next medicine", N),
       ("nearest chemist please", PH), ("i need to see a doctor today", CL), ("can you call the nurse", NU),
       ("call my son please", FA), ("what is two plus two", U), ("i feel a little sleepy", U), ("play some old songs", U)],
"hi": [("mujhe saans lene mein dikkat ho rahi hai", E), ("jaldi ambulance bhejo", E), ("मेरे सीने में जकड़न है", E),
       ("dawai le li maine", T), ("मैंने गोली ले ली", T), ("agli dawai kab leni hai", N), ("medical store kidhar hai", PH),
       ("doctor ke paas jaana hai", CL), ("nurse ko bulao", NU), ("bete ko phone karo", FA),
       ("aaj mausam kaisa rahega", U), ("mujhe neend aa rahi hai", U), ("mere pair mein sujan hai", U), ("रेडियो चालू करो", U)],
"mr": [("मला श्वास घेता येत नाही", E), ("मी औषध घेतले", T), ("पुढची गोळी कधी आहे", N), ("औषधाचे दुकान कुठे आहे", PH),
       ("दवाखाना कुठे आहे", CL), ("नर्सला फोन करा", NU), ("मुलाला फोन लावा", FA),
       ("आज पाऊस पडेल का", U), ("मला झोप येतेय", U), ("डोके दुखतंय", U)],
"ta": [("எனக்கு மூச்சு விட முடியலை", E), ("ஆம்புலன்ஸ் வேண்டும்", E), ("மருந்து சாப்பிட்டாச்சு", T), ("அடுத்த மருந்து எப்போது", N),
       ("மருந்து கடை எங்கே", PH), ("மருத்துவமனை எங்கே இருக்கு", CL), ("நர்சை கூப்பிடு", NU), ("மகனுக்கு போன் பண்ணு", FA),
       ("இன்று என்ன கிழமை", U), ("எனக்கு தூக்கம் வருது", U), ("தலை வலிக்குது", U)],
"bn": [("আমার শ্বাস নিতে কষ্ট হচ্ছে", E), ("অ্যাম্বুলেন্স পাঠাও", E), ("ওষুধ খেয়েছি", T), ("পরের ওষুধ কখন", N),
       ("ওষুধের দোকান কোথায়", PH), ("হাসপাতাল কোথায়", CL), ("নার্সকে ডাকো", NU), ("ছেলেকে ফোন দাও", FA),
       ("আজ বৃষ্টি হবে কি", U), ("ঘুম পাচ্ছে", U), ("মাথা ব্যথা করছে", U)],
"te": [("నాకు ఊపిరి ఆడటం లేదు", E), ("అంబులెన్స్ రావాలి", E), ("మందు వేసుకున్నా", T), ("తరువాతి మాత్ర ఎప్పుడు", N),
       ("మందుల షాపు ఎక్కడ", PH), ("ఆసుపత్రి ఎక్కడ ఉంది", CL), ("నర్సుకు ఫోన్ చెయ్యి", NU), ("కొడుక్కి ఫోన్ చెయ్యి", FA),
       ("ఈరోజు వర్షం పడుతుందా", U), ("నిద్ర వస్తోంది", U), ("తల నొప్పిగా ఉంది", U)],
"gu": [("મને શ્વાસ લેવામાં તકલીફ થાય છે", E), ("એમ્બ્યુલન્સ મોકલો", E), ("દવા લઈ લીધી", T), ("આગળની દવા ક્યારે", N),
       ("દવાની દુકાન ક્યાં છે", PH), ("દવાખાનું ક્યાં છે", CL), ("નર્સને બોલાવો", NU), ("દીકરાને ફોન કરો", FA),
       ("આજે વરસાદ પડશે", U), ("મને ઊંઘ આવે છે", U), ("માથું દુખે છે", U)],
}
adv = [("my daughter called me yesterday", U), ("the doctor is very nice", U), ("ye dawai bahut kadvi hai", U),
       ("bete ka phone aaya tha", U), ("mujhe bhookh lagi hai", U), ("nurse aayi thi subah", U),
       ("i walked to the pharmacy yesterday", U), ("what is for dinner", U), ("meri tabiyat theek nahi lag rahi", U),
       ("kal mera beta aayega", U)]
rows = [{"text": t, "intent": i, "lang": l, "group": "core"} for l, it in core.items() for t, i in it]
rows += [{"text": t, "intent": i, "lang": "mix", "group": "adversarial"} for t, i in adv]
with open("blind_set.jsonl", "w", encoding="utf-8") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "blind rows written (not evaluated yet)")
