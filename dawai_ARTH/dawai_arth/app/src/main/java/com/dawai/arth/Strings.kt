package com.dawai.arth

import java.util.Locale

/** Spoken responses per language. %s placeholders are filled by the caller. */
object Strings {
    val languages = linkedMapOf(
        "hi" to "हिन्दी", "en" to "English", "mr" to "मराठी", "ta" to "தமிழ்",
        "bn" to "বাংলা", "te" to "తెలుగు", "gu" to "ગુજરાતી"
    )

    fun locale(lang: String): Locale = when (lang) {
        "en" -> Locale("en", "IN")
        else -> Locale(lang, "IN")
    }

    private val m: Map<String, Map<String, String>> = mapOf(
        "en" to mapOf(
            "mic" to "Tap and speak", "listening" to "Listening…", "hello" to "Namaste %s. Tell me what you need.",
            "taken" to "Very good. %s marked as taken.", "nothing" to "No medicine is pending. Well done.",
            "next" to "Your next medicine is %s at %s.", "none" to "You have no medicines saved.",
            "pharm" to "Opening nearby pharmacies.", "clinic" to "Opening nearby clinics and hospitals.",
            "nurse" to "Calling the nurse.", "family" to "Calling your family.",
            "nonum" to "No phone number is saved. Please ask your family to set it up.",
            "sos" to "Calling emergency number now. I am also telling your family. Stay calm, help is coming.",
            "unknown" to "Sorry, I did not understand. You can say: I took my medicine, call nurse, or help.",
            "remind" to "Time for your medicine %s. Did you take it?", "sos_btn" to "SOS", "setup" to "Family setup"
        ),
        "hi" to mapOf(
            "mic" to "दबाइए और बोलिए", "listening" to "सुन रहा हूँ…", "hello" to "नमस्ते %s। बताइए, क्या चाहिए?",
            "taken" to "बहुत अच्छा। %s ले ली गई।", "nothing" to "कोई दवाई बाकी नहीं है। शाबाश।",
            "next" to "आपकी अगली दवाई %s है, समय %s।", "none" to "कोई दवाई सेव नहीं है।",
            "pharm" to "पास की दवाई की दुकानें खोल रहा हूँ।", "clinic" to "पास के क्लिनिक और अस्पताल खोल रहा हूँ।",
            "nurse" to "नर्स को फोन लगा रहा हूँ।", "family" to "घर पर फोन लगा रहा हूँ।",
            "nonum" to "कोई नंबर सेव नहीं है। कृपया परिवार से सेट करवाइए।",
            "sos" to "अभी आपातकालीन नंबर पर फोन कर रहा हूँ। परिवार को भी बता रहा हूँ। घबराइए मत, मदद आ रही है।",
            "unknown" to "माफ कीजिए, समझ नहीं आया। आप कह सकते हैं: दवाई ले ली, नर्स बुलाओ, या बचाओ।",
            "remind" to "%s दवाई का समय हो गया। क्या आपने ले ली?", "sos_btn" to "SOS", "setup" to "परिवार सेटअप"
        ),
        "mr" to mapOf(
            "mic" to "दाबा आणि बोला", "listening" to "ऐकतोय…", "hello" to "नमस्कार %s. सांगा, काय हवे?",
            "taken" to "छान. %s घेतले असे नोंदवले.", "nothing" to "कोणतेही औषध बाकी नाही. शाब्बास.",
            "next" to "तुमचे पुढचे औषध %s, वेळ %s.", "none" to "कोणतेही औषध सेव्ह नाही.",
            "pharm" to "जवळची औषधांची दुकाने उघडतोय.", "clinic" to "जवळचे दवाखाने उघडतोय.",
            "nurse" to "नर्सला फोन करतोय.", "family" to "घरी फोन करतोय.",
            "nonum" to "नंबर सेव्ह नाही. कृपया कुटुंबाकडून सेट करून घ्या.",
            "sos" to "आत्ता आपत्कालीन नंबरवर फोन करतोय. कुटुंबालाही सांगतोय. घाबरू नका, मदत येत आहे.",
            "unknown" to "माफ करा, समजले नाही. तुम्ही म्हणू शकता: औषध घेतले, नर्सला बोलवा, किंवा वाचवा.",
            "remind" to "%s औषधाची वेळ झाली. तुम्ही घेतले का?", "sos_btn" to "SOS", "setup" to "कुटुंब सेटअप"
        ),
        "ta" to mapOf(
            "mic" to "அழுத்திப் பேசுங்கள்", "listening" to "கேட்கிறேன்…", "hello" to "வணக்கம் %s. என்ன வேண்டும் சொல்லுங்கள்.",
            "taken" to "மிகவும் நல்லது. %s எடுத்ததாக பதிவு செய்தேன்.", "nothing" to "எந்த மருந்தும் மீதம் இல்லை. நல்லது.",
            "next" to "உங்கள் அடுத்த மருந்து %s, நேரம் %s.", "none" to "மருந்துகள் எதுவும் சேமிக்கப்படவில்லை.",
            "pharm" to "அருகிலுள்ள மருந்து கடைகளை திறக்கிறேன்.", "clinic" to "அருகிலுள்ள மருத்துவமனைகளை திறக்கிறேன்.",
            "nurse" to "நர்சை அழைக்கிறேன்.", "family" to "குடும்பத்தை அழைக்கிறேன்.",
            "nonum" to "எண் சேமிக்கப்படவில்லை. குடும்பத்தினரிடம் அமைக்கச் சொல்லுங்கள்.",
            "sos" to "இப்போது அவசர எண்ணை அழைக்கிறேன். குடும்பத்திற்கும் தெரிவிக்கிறேன். பயப்பட வேண்டாம், உதவி வருகிறது.",
            "unknown" to "மன்னிக்கவும், புரியவில்லை. மருந்து சாப்பிட்டேன், நர்சை அழைக்கவும், அல்லது உதவி என்று சொல்லலாம்.",
            "remind" to "%s மருந்து நேரம். எடுத்துக்கொண்டீர்களா?", "sos_btn" to "SOS", "setup" to "குடும்ப அமைப்பு"
        ),
        "bn" to mapOf(
            "mic" to "চাপুন আর বলুন", "listening" to "শুনছি…", "hello" to "নমস্কার %s। বলুন, কী দরকার?",
            "taken" to "খুব ভালো। %s খাওয়া হয়েছে লিখে রাখলাম।", "nothing" to "কোনো ওষুধ বাকি নেই। শাবাশ।",
            "next" to "আপনার পরের ওষুধ %s, সময় %s।", "none" to "কোনো ওষুধ সেভ করা নেই।",
            "pharm" to "কাছের ওষুধের দোকান খুলছি।", "clinic" to "কাছের ক্লিনিক ও হাসপাতাল খুলছি।",
            "nurse" to "নার্সকে ফোন করছি।", "family" to "বাড়িতে ফোন করছি।",
            "nonum" to "নম্বর সেভ করা নেই। পরিবারকে দিয়ে সেট করিয়ে নিন।",
            "sos" to "এখনই জরুরি নম্বরে ফোন করছি। পরিবারকেও জানাচ্ছি। ভয় পাবেন না, সাহায্য আসছে।",
            "unknown" to "দুঃখিত, বুঝতে পারিনি। বলতে পারেন: ওষুধ খেয়েছি, নার্সকে ডাকো, বা বাঁচাও।",
            "remind" to "%s ওষুধের সময় হয়েছে। খেয়েছেন?", "sos_btn" to "SOS", "setup" to "পরিবার সেটআপ"
        ),
        "te" to mapOf(
            "mic" to "నొక్కి మాట్లాడండి", "listening" to "వింటున్నాను…", "hello" to "నమస్కారం %s. ఏం కావాలో చెప్పండి.",
            "taken" to "చాలా బాగుంది. %s వేసుకున్నట్లు నమోదు చేశాను.", "nothing" to "ఏ మందూ మిగిలి లేదు. భేష్.",
            "next" to "మీ తదుపరి మందు %s, సమయం %s.", "none" to "మందులు ఏవీ సేవ్ చేయలేదు.",
            "pharm" to "దగ్గరలోని మందుల షాపులు తెరుస్తున్నాను.", "clinic" to "దగ్గరలోని ఆసుపత్రులు తెరుస్తున్నాను.",
            "nurse" to "నర్సుకు ఫోన్ చేస్తున్నాను.", "family" to "ఇంటికి ఫోన్ చేస్తున్నాను.",
            "nonum" to "నంబర్ సేవ్ చేయలేదు. కుటుంబ సభ్యులతో సెట్ చేయించండి.",
            "sos" to "ఇప్పుడే అత్యవసర నంబర్‌కు ఫోన్ చేస్తున్నాను. కుటుంబానికి కూడా చెబుతున్నాను. భయపడకండి, సహాయం వస్తోంది.",
            "unknown" to "క్షమించండి, అర్థం కాలేదు. మందు వేసుకున్నాను, నర్సును పిలవండి, లేదా కాపాడండి అని చెప్పవచ్చు.",
            "remind" to "%s మందు సమయం అయింది. వేసుకున్నారా?", "sos_btn" to "SOS", "setup" to "కుటుంబ సెటప్"
        ),
        "gu" to mapOf(
            "mic" to "દબાવો અને બોલો", "listening" to "સાંભળું છું…", "hello" to "નમસ્તે %s. કહો, શું જોઈએ?",
            "taken" to "બહુ સરસ. %s લીધી એવી નોંધ કરી.", "nothing" to "કોઈ દવા બાકી નથી. શાબાશ.",
            "next" to "તમારી આગલી દવા %s, સમય %s.", "none" to "કોઈ દવા સેવ નથી.",
            "pharm" to "નજીકની દવાની દુકાનો ખોલું છું.", "clinic" to "નજીકના દવાખાના ખોલું છું.",
            "nurse" to "નર્સને ફોન કરું છું.", "family" to "ઘરે ફોન કરું છું.",
            "nonum" to "નંબર સેવ નથી. કૃપા કરીને પરિવાર પાસે સેટ કરાવો.",
            "sos" to "હમણાં જ ઇમરજન્સી નંબર પર ફોન કરું છું. પરિવારને પણ જણાવું છું. ગભરાશો નહીં, મદદ આવી રહી છે.",
            "unknown" to "માફ કરજો, સમજાયું નહીં. તમે કહી શકો: દવા લીધી, નર્સને બોલાવો, અથવા બચાવો.",
            "remind" to "%s દવાનો સમય થયો. તમે લીધી?", "sos_btn" to "SOS", "setup" to "પરિવાર સેટઅપ"
        )
    )

    /** v2 keys: emergency confirmation, voice problems, typed-input box. */
    private val x: Map<String, Map<String, String>> = mapOf(
        "en" to mapOf(
            "confirm_sos" to "Do you need an ambulance? Say yes or no.",
            "ok_cancel" to "Okay. I am here if you need me.",
            "didnt_hear" to "I could not hear you. Tap the mic and speak a little louder.",
            "voice_down" to "Voice is not working right now. Please type in the box below.",
            "type_box" to "Or type here…"
        ),
        "hi" to mapOf(
            "confirm_sos" to "क्या आपको एम्बुलेंस चाहिए? हाँ या ना बोलिए।",
            "ok_cancel" to "ठीक है। ज़रूरत हो तो बताइए।",
            "didnt_hear" to "मुझे सुनाई नहीं दिया। माइक दबाइए और थोड़ा ज़ोर से बोलिए।",
            "voice_down" to "अभी आवाज़ काम नहीं कर रही। कृपया नीचे डिब्बे में लिखिए।",
            "type_box" to "या यहाँ लिखिए…"
        ),
        "mr" to mapOf(
            "confirm_sos" to "तुम्हाला रुग्णवाहिका हवी आहे का? हो किंवा नाही म्हणा.",
            "ok_cancel" to "ठीक आहे. गरज असेल तर सांगा.",
            "didnt_hear" to "मला ऐकू आले नाही. माइक दाबा आणि थोडे मोठ्याने बोला.",
            "voice_down" to "आत्ता आवाज चालत नाही. कृपया खालच्या खोक्यात लिहा.",
            "type_box" to "किंवा इथे लिहा…"
        ),
        "ta" to mapOf(
            "confirm_sos" to "உங்களுக்கு ஆம்புலன்ஸ் வேண்டுமா? ஆம் அல்லது இல்லை என்று சொல்லுங்கள்.",
            "ok_cancel" to "சரி. தேவையென்றால் சொல்லுங்கள்.",
            "didnt_hear" to "எனக்குக் கேட்கவில்லை. மைக்கை அழுத்தி சற்று சத்தமாகப் பேசுங்கள்.",
            "voice_down" to "இப்போது குரல் வேலை செய்யவில்லை. கீழே உள்ள பெட்டியில் தட்டச்சு செய்யுங்கள்.",
            "type_box" to "அல்லது இங்கே தட்டச்சு செய்யுங்கள்…"
        ),
        "bn" to mapOf(
            "confirm_sos" to "আপনার কি অ্যাম্বুলেন্স দরকার? হ্যাঁ বা না বলুন।",
            "ok_cancel" to "ঠিক আছে। দরকার হলে বলুন।",
            "didnt_hear" to "আমি শুনতে পাইনি। মাইক চাপুন এবং একটু জোরে বলুন।",
            "voice_down" to "এখন ভয়েস কাজ করছে না। অনুগ্রহ করে নিচের বাক্সে লিখুন।",
            "type_box" to "অথবা এখানে লিখুন…"
        ),
        "te" to mapOf(
            "confirm_sos" to "మీకు అంబులెన్స్ కావాలా? అవును లేదా కాదు అని చెప్పండి.",
            "ok_cancel" to "సరే. అవసరమైతే చెప్పండి.",
            "didnt_hear" to "నాకు వినిపించలేదు. మైక్ నొక్కి కొంచెం గట్టిగా మాట్లాడండి.",
            "voice_down" to "ఇప్పుడు వాయిస్ పని చేయడం లేదు. దయచేసి క్రింద పెట్టెలో టైప్ చేయండి.",
            "type_box" to "లేదా ఇక్కడ టైప్ చేయండి…"
        ),
        "gu" to mapOf(
            "confirm_sos" to "શું તમને એમ્બ્યુલન્સ જોઈએ છે? હા કે ના બોલો.",
            "ok_cancel" to "ઠીક છે. જરૂર હોય તો કહેજો.",
            "didnt_hear" to "મને સંભળાયું નહીં. માઇક દબાવો અને થોડું મોટેથી બોલો.",
            "voice_down" to "હમણાં અવાજ કામ કરતો નથી. કૃપા કરીને નીચેના બોક્સમાં લખો.",
            "type_box" to "અથવા અહીં લખો…"
        )
    )

    fun t(lang: String, key: String, vararg args: Any): String {
        val s = m[lang]?.get(key) ?: x[lang]?.get(key) ?: m["en"]!![key] ?: x["en"]!![key] ?: key
        return if (args.isEmpty()) s else String.format(s, *args)
    }
}
