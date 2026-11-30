"""Independent, hand-written evaluation set (NOT produced by generate_data.py templates).
Wording differs from the training phrases on purpose, to measure generalisation.
group=core        -> headline accuracy
group=adversarial -> things that should NOT trigger actions (false-positive check)
"""
import json

E, T, N, PH, CL, NU, FA, U = ("EMERGENCY", "MEDICINE_TAKEN", "MEDICINE_NEXT", "FIND_PHARMACY",
                              "FIND_CLINIC", "CALL_NURSE", "CALL_FAMILY", "UNKNOWN")
core = {
"en": [
 ("please send an ambulance quickly", E), ("my chest is hurting a lot", E), ("i fell and i cannot get up", E), ("somebody help me please", E),
 ("i already had my tablet", T), ("just finished taking the medicine", T), ("yes i have taken it", T),
 ("when do i have to take the next pill", N), ("which tablet is due now", N),
 ("where can i buy my medicines", PH), ("is there a medical shop close by", PH),
 ("i would like to meet a doctor", CL), ("show me hospitals around here", CL),
 ("ring the nurse for me", NU), ("get me the nurse on the phone", NU),
 ("phone my son", FA), ("i want to speak to my daughter", FA),
 ("how is the weather today", U), ("what is the date today", U), ("my knee is paining a bit", U), ("tell me a story", U)],
"hi": [
 ("mujhe bahut ghabrahat ho rahi hai ambulance bulao", E), ("सीने में बहुत तेज दर्द हो रहा है", E), ("arre koi bachao mujhe", E), ("मैं चक्कर खाकर गिर पड़ा", E),
 ("maine dawai kha li hai", T), ("दवा खा ली मैंने", T), ("goli le li abhi", T),
 ("ab kaun si goli khani hai", N), ("अगली दवाई कितने बजे है", N),
 ("dawai kahan se milegi paas mein", PH), ("नज़दीक मेडिकल की दुकान बताओ", PH),
 ("mujhe doctor sahab ko dikhana hai", CL), ("सबसे पास अस्पताल कहाँ है", CL),
 ("nurse didi ko phone lagao", NU), ("नर्स को बुला दो", NU),
 ("mere bete se baat karao", FA), ("बेटी को फोन मिलाओ", FA),
 ("aaj kya din hai", U), ("आज खाने में क्या बनाऊं", U), ("mere ghutne mein dard hai", U), ("bhajan chala do", U)],
"mr": [
 ("मला खूप धाप लागली आहे रुग्णवाहिका बोलवा", E), ("अरे कोणीतरी वाचवा", E), ("mala chhatit khup dukhtay", E),
 ("मी गोळी घेतली आहे", T), ("aushadh ghetle me", T),
 ("पुढचे औषध कधी घ्यायचे", N), ("ata konti goli ghyaychi", N),
 ("इथे जवळ औषधाचे दुकान आहे का", PH), ("medical store kuthe ahe jawal", PH),
 ("मला डॉक्टरांना भेटायचे आहे", CL), ("jawalcha hospital sang", CL),
 ("नर्सला बोलवा", NU), ("nurse la phone laav", NU),
 ("माझ्या मुलाला फोन लावा", FA), ("mulila call kara", FA),
 ("आज हवामान कसे आहे", U), ("गाणे लावा", U), ("majha pay dukhtoy", U)],
"ta": [
 ("எனக்கு நெஞ்சு வலி அதிகமா இருக்கு ஆம்புலன்ஸ் கூப்பிடுங்க", E), ("யாராவது காப்பாத்துங்க", E), ("mootchu vida mudiyala udhavi", E),
 ("நான் மாத்திரை போட்டுக்கிட்டேன்", T), ("marundhu saapten", T),
 ("அடுத்த மாத்திரை எப்போ சாப்பிடணும்", N), ("ippo endha mathirai saapdanum", N),
 ("பக்கத்துல மருந்து கடை எங்க இருக்கு", PH), ("medical shop arugula enga", PH),
 ("டாக்டரை பாக்கணும்", CL), ("arugil aspathiri enga irukku", CL),
 ("நர்ஸ்க்கு போன் பண்ணுங்க", NU), ("nurse ah kooptunga", NU),
 ("என் மகனுக்கு போன் போடுங்க", FA), ("ponnuku phone pannunga", FA),
 ("இன்னைக்கு வானிலை எப்படி", U), ("பாட்டு போடு", U), ("enakku kaal valikkudhu", U)],
"bn": [
 ("আমার বুকে খুব ব্যথা অ্যাম্বুলেন্স ডাকো", E), ("কেউ আমাকে বাঁচান", E), ("ami pore gechi sahajyo korun", E),
 ("আমি ওষুধ খেয়ে নিয়েছি", T), ("tablet kheye nilam", T),
 ("পরের ওষুধ কখন খেতে হবে", N), ("ekhon kon tablet khabo", N),
 ("কাছাকাছি ওষুধের দোকান কোথায়", PH), ("pharmacy ta kothay bolo", PH),
 ("আমাকে ডাক্তার দেখাতে হবে", CL), ("kachher hospital kothay", CL),
 ("নার্সকে ফোন করে দাও", NU), ("nurse ke dak", NU),
 ("আমার ছেলেকে ফোন করো", FA), ("meyeke phone lagao", FA),
 ("আজকের আবহাওয়া কেমন", U), ("গান চালাও", U), ("amar hatu betha korche", U)],
"te": [
 ("నాకు ఛాతీలో చాలా నొప్పిగా ఉంది అంబులెన్స్ పిలవండి", E), ("ఎవరైనా కాపాడండి", E), ("nenu kindha padipoyanu sahayam", E),
 ("నేను మందు వేసుకున్నాను", T), ("tablet vesukunna", T),
 ("తరువాత మందు ఎప్పుడు వేసుకోవాలి", N), ("ippudu ye matra veskovali", N),
 ("దగ్గరలో మందుల దుకాణం ఎక్కడ ఉంది", PH), ("medical shop ekkada undi", PH),
 ("నేను డాక్టర్‌ని కలవాలి", CL), ("daggara hospital ekkada", CL),
 ("నర్సుకి ఫోన్ చేయండి", NU), ("nurse ni pilavandi", NU),
 ("నా కొడుకుకి ఫోన్ చేయి", FA), ("kuthuru ki call cheyandi", FA),
 ("ఈరోజు వాతావరణం ఎలా ఉంది", U), ("పాట పెట్టు", U), ("naaku kaalu noppi ga undi", U)],
"gu": [
 ("મને છાતીમાં બહુ દુખાવો થાય છે એમ્બ્યુલન્સ બોલાવો", E), ("કોઈ મને બચાવો", E), ("hu padi gayo madad karo", E),
 ("મેં દવા લઈ લીધી છે", T), ("goli kha lidhi", T),
 ("હવે પછીની દવા ક્યારે લેવાની છે", N), ("have kai goli levani che", N),
 ("નજીકમાં દવાની દુકાન ક્યાં છે", PH), ("medical store kyan che najik", PH),
 ("મારે ડૉક્ટરને મળવું છે", CL), ("najik ni hospital kyan che", CL),
 ("નર્સને ફોન લગાવો", NU), ("nurse ne bolavo", NU),
 ("મારા દીકરાને ફોન કરો", FA), ("dikri ne call lagavo", FA),
 ("આજે હવામાન કેવું છે", U), ("ગીત વગાડો", U), ("mane gothan ma dukhavo che", U)],
}
adversarial = [
 ("my son is coming tomorrow", U), ("the nurse was very kind today", U), ("i am not feeling well", U),
 ("mujhe sar dard hai", U), ("main kal medical store gaya tha", U), ("doctor ne kaha tha dawai subah leni hai", U),
 ("call me when the food is ready", U), ("thank you", U), ("you", U), ("mera pota aaya hai", U),
 ("aaj bahut garmi hai", U), ("kal subah doctor ke paas jaunga", U), ("what time is it", U), ("good night", U),
]

rows = [{"text": t, "intent": i, "lang": l, "group": "core"} for l, items in core.items() for t, i in items]
rows += [{"text": t, "intent": i, "lang": "mix", "group": "adversarial"} for t, i in adversarial]
with open("eval_set.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(len(rows), "rows written:", sum(r["group"] == "core" for r in rows), "core,", len(adversarial), "adversarial")
