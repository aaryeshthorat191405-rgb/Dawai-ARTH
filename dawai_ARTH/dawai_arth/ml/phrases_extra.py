"""Extra phrases (v2). Adds paraphrase variety for every intent and, most importantly, a much broader
UNKNOWN / 'not an action' class (small talk, weather, time, music, food, sleep, non-chest aches,
statements about people/places in the past or future). Nothing here is copied from the eval/blind sets
(generate_data.py checks and drops exact overlaps)."""

X = {
"EMERGENCY": {
 "en": ["i am breathless", "difficulty in breathing", "my heart is racing and hurting", "i feel like fainting", "i am bleeding a lot",
        "i think i am having a heart attack", "send help immediately", "i collapsed", "please save my life", "i cannot move and i am in pain", "get an ambulance"],
 "hi": ["दम घुट रहा है", "बहुत तेज सीने में दर्द", "मुझे चक्कर आ रहा है गिर जाऊंगा", "खून बहुत बह रहा है", "दिल की धड़कन बहुत तेज है दर्द है", "जल्दी एम्बुलेंस भेजो", "कोई मदद करो",
        "dam ghut raha hai", "seene mein bahut tez dard", "dil mein dard ho raha hai", "khoon beh raha hai", "behosh ho raha hu", "koi madad karo jaldi", "ambulance bhejo jaldi"],
 "mr": ["श्वास कोंडतोय", "छातीत खूप दुखतंय", "चक्कर येतोय पडेन असं वाटतंय", "रक्त खूप जातंय", "लवकर रुग्णवाहिका पाठवा", "कोणी मदत करा",
        "shwas kondtoy", "chhatit khup dukhtay", "rakt khup jatay", "lavkar ambulance pathva", "kuni madat kara"],
 "ta": ["மூச்சு திணறுது", "நெஞ்சு ரொம்ப வலிக்குது", "மயக்கம் வருது விழுந்துடுவேன்", "ரத்தம் அதிகமா போகுது", "சீக்கிரம் ஆம்புலன்ஸ் அனுப்புங்க", "யாராவது உதவி பண்ணுங்க",
        "moochu thinaruthu", "nenju romba valikkudhu", "mayakkam varudhu", "seekkiram ambulance anuppunga", "yaaravadhu udhavi pannunga"],
 "bn": ["দম বন্ধ হয়ে আসছে", "বুকে খুব ব্যথা করছে", "মাথা ঘুরছে পড়ে যাব", "অনেক রক্ত পড়ছে", "তাড়াতাড়ি অ্যাম্বুলেন্স পাঠাও", "কেউ সাহায্য করুন",
        "dom bondho hoye asche", "buke khub betha korche", "matha ghurche pore jabo", "taratari ambulance pathao", "keu sahajyo korun"],
 "te": ["ఊపిరి తీసుకోవడం కష్టంగా ఉంది", "ఛాతీలో చాలా నొప్పి", "తల తిరుగుతోంది పడిపోతాను", "రక్తం చాలా పోతోంది", "త్వరగా అంబులెన్స్ పంపండి", "ఎవరైనా సహాయం చేయండి",
        "oopiri teesukovadam kashtamga undi", "chaatilo chala noppi", "tala tirugutondi", "twaraga ambulance pampandi", "evaraina sahayam cheyandi"],
 "gu": ["દમ ઘૂંટાય છે", "છાતીમાં ખૂબ દુખે છે", "ચક્કર આવે છે પડી જઈશ", "લોહી બહુ નીકળે છે", "જલ્દી એમ્બ્યુલન્સ મોકલો", "કોઈ મદદ કરો",
        "dam ghuntay chhe", "chhatima khub dukhe chhe", "chakkar aave chhe", "jaldi ambulance moklo", "koi madad karo"],
},
"MEDICINE_TAKEN": {
 "en": ["i have had my pills", "medicine is done for now", "i swallowed the tablet with water", "already took it", "i finished my dose", "yes done"],
 "hi": ["मैंने अपनी दवा ले ली", "गोली खा चुका हूँ", "हाँ खा ली", "अभी अभी दवा ली", "maine goli kha li hai", "dawa le chuka hu", "haan khaa li", "abhi abhi dawai li", "tablet le li"],
 "mr": ["मी औषध घेऊन झालं", "गोळी खाल्ली", "हो घेतलं", "aushadh ghetlay", "goli khalli", "ho ghetla"],
 "ta": ["மருந்து சாப்பிட்டு முடிச்சுட்டேன்", "மாத்திரை போட்டாச்சு", "ஆமா சாப்பிட்டேன்", "marundhu saapttu mudichen", "mathirai pottachu", "aama saapten"],
 "bn": ["আমি ওষুধ খেয়ে ফেলেছি", "ট্যাবলেট খাওয়া হয়ে গেছে", "হ্যাঁ খেয়েছি", "oshudh kheye felechi", "tablet khawa hoye geche", "hyan kheyechi"],
 "te": ["నేను మందు వేసేసుకున్నాను", "మాత్ర వేసుకున్నాను", "అవును వేసుకున్నా", "mandu vesesukunnanu", "matra vesukunna", "avunu vesukunna"],
 "gu": ["મેં દવા પી લીધી", "ગોળી ખાઈ લીધી", "હા લઈ લીધી", "me dawa pi lidhi", "goli khai lidhi", "ha lai lidhi"],
},
"MEDICINE_NEXT": {
 "en": ["what is the next tablet", "tell me my medicine timing", "when should i take my medicine again", "which pill is next", "is it time for my medicine"],
 "hi": ["अगली गोली कब लेनी है", "अब कौन सी दवा खानी है", "दवा का टाइम बताओ", "agli goli kab leni hai", "ab kaun si dawa khani hai", "dawa ka timing batao", "dawai ka waqt ho gaya kya"],
 "mr": ["पुढची गोळी कधी घ्यायची", "औषधाची वेळ सांगा", "pudhchi goli kadhi ghyaychi", "aushadhachi vel sanga"],
 "ta": ["அடுத்த மாத்திரை எப்போது போடணும்", "மருந்து நேரம் சொல்லுங்க", "aduttha mathirai eppo podanum", "marundhu neram sollunga"],
 "bn": ["পরের ট্যাবলেট কখন", "ওষুধের সময় বলো", "porer tablet kokhon", "oshudher shomoy bolo"],
 "te": ["తదుపరి మాత్ర ఎప్పుడు వేసుకోవాలి", "మందు సమయం చెప్పండి", "tadupari matra eppudu", "mandu samayam cheppandi"],
 "gu": ["આગળની ગોળી ક્યારે લેવી", "દવાનો સમય કહો", "aagal ni goli kyare levi", "dawa no samay kaho"],
},
"FIND_PHARMACY": {
 "en": ["i want to buy tablets", "any chemist around", "show me nearby medical stores", "take me to a pharmacy", "i am out of medicine where to get it"],
 "hi": ["गोलियां कहाँ मिलेंगी", "आसपास केमिस्ट कहाँ है", "दवा खरीदनी है", "goliyan kahan milengi", "aaspaas chemist kahan hai", "dawa kharidni hai", "medical shop dikhao", "dawai khatam ho gayi kahan se milegi"],
 "mr": ["गोळ्या कुठे मिळतील", "जवळ केमिस्ट कुठे आहे", "goliya kuthe miltil", "jawal chemist kuthe ahe"],
 "ta": ["மாத்திரை எங்க கிடைக்கும்", "பக்கத்தில் மெடிக்கல் எங்க இருக்கு", "mathirai enga kidaikkum", "pakkathil medical enga irukku"],
 "bn": ["ওষুধ কোথায় পাব", "কাছে ফার্মেসি আছে কি", "oshudh kothay pabo", "kachhe pharmacy ache ki"],
 "te": ["మందులు ఎక్కడ దొరుకుతాయి", "దగ్గర్లో మెడికల్ షాప్ ఉందా", "mandulu ekkada dorukutayi", "daggarlo medical shop unda"],
 "gu": ["દવા ક્યાંથી મળશે", "આસપાસ મેડિકલ સ્ટોર છે", "dawa kyanthi malshe", "aaspas medical store chhe"],
},
"FIND_CLINIC": {
 "en": ["take me to a hospital", "is there a doctor nearby", "i need medical consultation", "find a clinic close to me", "doctor appointment"],
 "hi": ["अस्पताल जाना है", "आसपास डॉक्टर है क्या", "डॉक्टर से मिलना है", "aspataal jana hai", "aaspaas doctor hai kya", "doctor se milna hai", "clinic dikhao", "kisi doctor ko dikhana hai"],
 "mr": ["दवाखान्यात जायचं आहे", "जवळ डॉक्टर आहेत का", "davakhanyat jaycha ahe", "jawal doctor ahet ka"],
 "ta": ["மருத்துவமனைக்கு போகணும்", "பக்கத்தில் டாக்டர் இருக்காரா", "maruthuvamanaikku poganum", "pakkathil doctor irukkara"],
 "bn": ["হাসপাতালে যেতে চাই", "কাছে ডাক্তার আছে কি", "haspatale jete chai", "kachhe daktar ache ki"],
 "te": ["ఆసుపత్రికి వెళ్ళాలి", "దగ్గర్లో డాక్టర్ ఉన్నారా", "aspatriki vellali", "daggarlo doctor unnara"],
 "gu": ["હોસ્પિટલ જવું છે", "આસપાસ ડૉક્ટર છે", "hospital javu chhe", "aaspas doctor chhe"],
},
"CALL_NURSE": {
 "en": ["phone the nurse", "i want to talk to the nurse", "nurse needed call her", "connect the nurse"],
 "hi": ["नर्स से बात कराओ", "नर्स को कॉल करो", "nurse se baat karao", "nurse ko call karo", "nurse ko phone milao", "nurse ko bula do"],
 "mr": ["नर्सशी बोलायचं आहे", "नर्सला कॉल करा", "nurse shi bolaycha ahe", "nurse la call kara"],
 "ta": ["நர்சுடன் பேசணும்", "நர்சுக்கு கால் பண்ணுங்க", "nurse oda pesanum", "nurse ku call pannunga"],
 "bn": ["নার্সের সাথে কথা বলতে চাই", "নার্সকে কল করো", "nurser sathe kotha bolbo", "nurse ke call koro"],
 "te": ["నర్సుతో మాట్లాడాలి", "నర్సుకు కాల్ చేయండి", "nursu to matladali", "nursu ku call cheyandi"],
 "gu": ["નર્સ સાથે વાત કરવી છે", "નર્સને કૉલ કરો", "nurse sathe vat karvi chhe", "nurse ne call karo"],
},
"CALL_FAMILY": {
 "en": ["call my family", "i want to talk to my child", "phone home", "ring my son", "call my daughter now"],
 "hi": ["बेटे से बात करवाओ", "बेटी को कॉल करो", "घर पर बात करनी है", "bete se baat karwao", "beti ko call karo", "ghar pe baat karni hai", "beta ko phone milao", "bete ko call lagao"],
 "mr": ["मुलाशी बोलायचं आहे", "मुलीला कॉल करा", "mulashi bolaycha ahe", "mulila call kara"],
 "ta": ["மகனுடன் பேசணும்", "மகளுக்கு கால் பண்ணுங்க", "maganudan pesanum", "magalukku call pannunga"],
 "bn": ["ছেলের সাথে কথা বলব", "মেয়েকে কল করো", "chheler sathe kotha bolbo", "meyeke call koro"],
 "te": ["కొడుకుతో మాట్లాడాలి", "కూతురికి కాల్ చేయండి", "koduku to matladali", "kuthuruki call cheyandi"],
 "gu": ["દીકરા સાથે વાત કરવી છે", "દીકરીને કૉલ કરો", "dikra sathe vat karvi chhe", "dikri ne call karo"],
},
"UNKNOWN": {
 "en": ["what day is it", "what is the time now", "will it rain", "sing me a song", "i am hungry", "i want to sleep", "the food was nice", "good evening", "how are you", "my head hurts",
        "my back is paining", "my leg hurts", "i have a stomach ache", "my eyes are itching", "i feel cold", "turn on the radio", "what is for lunch", "i am bored",
        "the grandchildren are visiting", "i went for a walk", "open the window", "tell me the news", "what is today's date", "is it hot outside", "i am not feeling well", "i feel weak"],
 "hi": ["आज कौन सा दिन है", "अभी क्या समय हुआ", "बारिश होगी क्या", "कोई गाना सुनाओ", "भूख लगी है", "मुझे सोना है", "खाना अच्छा था", "शुभ संध्या", "आप कैसे हैं", "सिर में दर्द है",
        "कमर में दर्द है", "पैर में दर्द है", "पेट में दर्द है", "आंख में खुजली है", "ठंड लग रही है", "रेडियो लगाओ", "खाने में क्या है", "मन नहीं लग रहा", "कमजोरी लग रही है",
        "aaj kaun sa din hai", "abhi kitne baje hain", "baarish hogi kya", "koi gaana sunao", "bhookh lagi hai", "mujhe sona hai", "khana achha tha", "shubh sandhya", "aap kaise hain",
        "sar mein dard hai", "kamar mein dard hai", "pair mein dard hai", "pet mein dard hai", "aankh mein khujli hai", "thand lag rahi hai", "radio lagao", "khane mein kya hai", "man nahi lag raha",
        "kamzori lag rahi hai", "beta kal aayega", "beti ka phone aaya tha", "nurse kal aayi thi", "doctor sahab bahut achhe hain", "mai kal bazaar gaya tha", "pota school gaya hai", "pooja ka samay ho gaya",
        "khabrein sunao", "garmi bahut hai", "chai bana do", "tv chalu karo", "pankha tez karo", "dawai ka rang kaisa hai", "dawai bahut kadvi hai"],
 "mr": ["आज कोणता वार आहे", "आत्ता किती वाजले", "पाऊस येईल का", "एखादं गाणं म्हणा", "भूक लागली आहे", "मला झोपायचं आहे", "जेवण छान होतं", "तुम्ही कसे आहात", "पाठ दुखतेय", "पोट दुखतंय", "थंडी वाजतेय", "रेडिओ लावा", "आज जेवायला काय आहे", "नातवंडं येणार आहेत",
        "aaj konta war ahe", "atta kiti vajle", "paus yeil ka", "ekhada gaan mhana", "bhook lagli ahe", "mala zopaycha ahe", "tumhi kase ahat", "pot dukhtay", "pith dukhtay", "thandi vajtey", "radio lava", "natvandan yenar ahet", "mulga udya yeil"],
 "ta": ["இன்று என்ன நாள்", "இப்போ மணி என்ன", "மழை வருமா", "ஒரு பாட்டு பாடுங்க", "பசிக்குது", "எனக்கு தூங்கணும்", "சாப்பாடு நல்லா இருந்தது", "நீங்க எப்படி இருக்கீங்க", "முதுகு வலிக்குது", "வயிறு வலிக்குது", "குளிருது", "ரேடியோ போடுங்க", "பேரன் பேத்தி வராங்க",
        "indru enna naal", "ippo mani enna", "mazhai varuma", "oru paattu paadunga", "pasikkudhu", "enakku thoongonum", "neenga eppadi irukkeenga", "muthugu valikkudhu", "vayiru valikkudhu", "kulirudhu", "radio podunga", "peran perthi varaanga", "magan nalaiku varuvaan"],
 "bn": ["আজ কি বার", "এখন কটা বাজে", "বৃষ্টি হবে কি", "একটা গান শোনাও", "খিদে পেয়েছে", "আমি ঘুমোব", "খাবার ভালো ছিল", "আপনি কেমন আছেন", "কোমরে ব্যথা", "পেটে ব্যথা", "শীত করছে", "রেডিও চালাও", "নাতিনাতনি আসছে",
        "aaj ki bar", "ekhon koyta baje", "brishti hobe ki", "ekta gaan shonao", "khide peyeche", "ami ghumabo", "apni kemon achhen", "komore betha", "pete betha", "shit korche", "radio chalao", "natinatni aschhe", "chhele kal asbe"],
 "te": ["ఈ రోజు ఏ రోజు", "ఇప్పుడు సమయం ఎంత", "వర్షం వస్తుందా", "ఒక పాట పాడండి", "ఆకలిగా ఉంది", "నాకు నిద్ర పోవాలి", "భోజనం బాగుంది", "మీరు ఎలా ఉన్నారు", "నడుము నొప్పిగా ఉంది", "కడుపు నొప్పిగా ఉంది", "చలిగా ఉంది", "రేడియో పెట్టండి", "మనవళ్ళు వస్తున్నారు",
        "ee roju ye roju", "ippudu samayam entha", "varsham vastunda", "oka paata paadandi", "aakaliga undi", "naaku nidra povali", "meeru ela unnaru", "nadumu noppiga undi", "kadupu noppiga undi", "chaliga undi", "radio pettandi", "manavallu vastunnaru", "koduku repu vastadu"],
 "gu": ["આજે કયો વાર છે", "અત્યારે કેટલા વાગ્યા", "વરસાદ આવશે", "એક ગીત ગાઓ", "ભૂખ લાગી છે", "મારે સૂવું છે", "જમવાનું સરસ હતું", "તમે કેમ છો", "કમરમાં દુખે છે", "પેટમાં દુખે છે", "ઠંડી લાગે છે", "રેડિયો ચાલુ કરો", "પૌત્રો આવવાના છે",
        "aaje kayo var chhe", "atyare ketla vagya", "varsad aavshe", "ek geet gao", "bhookh lagi chhe", "mare suvu chhe", "tame kem chho", "kamar ma dukhe chhe", "pet ma dukhe chhe", "thandi lage chhe", "radio chalu karo", "pautro aavva na chhe", "dikro kal aavshe"],
},
}

# Templates that teach "mentioning a word is not asking for the action".
STATEMENT_NEG = {
 "en": [("my {p} {w}", {"p": ["son", "daughter", "nurse", "doctor", "neighbour", "grandson"],
                        "w": ["came yesterday", "is coming tomorrow", "was very kind", "is very nice", "called me last week", "visited this morning"]})],
 "hi": [("mera {p} {w}", {"p": ["beta", "beti", "pota", "padosi", "doctor", "nurse"],
                          "w": ["kal aaya tha", "kal aayega", "bahut achha hai", "subah aaya tha", "pichhle hafte mila tha", "school gaya hai"]})],
}
BODY_NEG = {
 "hi": ["sar", "pair", "ghutne", "kamar", "pet", "haath", "aankh", "kaan", "daant", "gardan"],
 "en": ["head", "knee", "leg", "back", "stomach", "hand", "eye", "ear", "tooth", "neck"],
}

# Body-ache negatives for ALL languages (non-chest aches are not emergencies; the LLM/nurse path handles them).
# (body words, pain phrase) per language, native script + romanized.
ACHE = {
 "hi": (["सिर", "पैर", "कमर", "पेट", "घुटने", "हाथ", "गर्दन"], "{b} में दर्द है"),
 "mr": (["डोके", "पाय", "पाठ", "पोट", "गुडघा", "हात"], "{b} दुखतंय"),
 "ta": (["தலை", "கால்", "முதுகு", "வயிறு", "முட்டி", "கை"], "{b} வலிக்குது"),
 "bn": (["মাথা", "পা", "পিঠ", "পেট", "হাঁটু", "হাত"], "{b} ব্যথা করছে"),
 "te": (["తల", "కాలు", "వీపు", "కడుపు", "మోకాలు", "చేయి"], "{b} నొప్పిగా ఉంది"),
 "gu": (["માથું", "પગ", "પીઠ", "પેટ", "ઘૂંટણ", "હાથ"], "{b} દુખે છે"),
}
ACHE_ROMAN = {
 "mr": (["doke", "pay", "pith", "pot", "gudgha", "haat"], "{b} dukhtay"),
 "ta": (["thalai", "kaal", "muthugu", "vayiru", "muttu", "kai"], "{b} valikkudhu"),
 "bn": (["matha", "pa", "pith", "pet", "hatu", "hat"], "{b} betha korche"),
 "te": (["tala", "kaalu", "veepu", "kadupu", "mokalu", "cheyi"], "{b} noppiga undi"),
 "gu": (["mathu", "pag", "pith", "pet", "ghuntan", "haath"], "{b} dukhe chhe"),
}
# Ordinary-day chat in every language: sleepy / tired / weather / hungry.
CHAT = {
 "hi": ["नींद आ रही है", "थकान लग रही है", "आज गर्मी है", "भूख लगी है"],
 "mr": ["झोप येतेय", "थकवा वाटतोय", "आज उकाडा आहे", "भूक लागलीय"],
 "ta": ["தூக்கம் வருது", "களைப்பா இருக்கு", "இன்னைக்கு வெயில் அதிகம்", "பசிக்குது"],
 "bn": ["ঘুম পাচ্ছে", "ক্লান্ত লাগছে", "আজ খুব গরম", "খিদে পেয়েছে"],
 "te": ["నిద్ర వస్తోంది", "అలసటగా ఉంది", "ఈరోజు ఎండగా ఉంది", "ఆకలిగా ఉంది"],
 "gu": ["ઊંઘ આવે છે", "થાક લાગે છે", "આજે ગરમી છે", "ભૂખ લાગી છે"],
}
# More emergency recall: breathing / fall / ambulance in short, natural forms.
EMG_MORE = {
 "en": ["i have fallen down", "i fell in the bathroom", "i cannot breathe properly", "trouble breathing please help", "ambulance needed now", "i am choking"],
 "hi": ["मैं गिर गया हूँ उठ नहीं पा रहा", "साँस लेने में तकलीफ है", "सांस फूल रही है", "एम्बुलेंस चाहिए", "ambulance chahiye", "saans phool rahi hai", "main gir gaya uth nahi pa raha", "saans lene mein takleef hai"],
 "mr": ["श्वास घेताना त्रास होतोय", "मी पडलो आहे उठता येत नाही", "रुग्णवाहिका हवी", "ambulance havi", "mi padlo ahe uthta yet nahi"],
 "ta": ["மூச்சு விடுவதில் சிரமம்", "நான் விழுந்துட்டேன் எழுந்திருக்க முடியலை", "ஆம்புலன்ஸ் தேவை", "ambulance venum", "naan vizhunthuten ezhunthirukka mudiyala"],
 "bn": ["শ্বাস নিতে অসুবিধা হচ্ছে", "আমি পড়ে গেছি উঠতে পারছি না", "অ্যাম্বুলেন্স চাই", "ambulance chai", "ami pore gechi uthte parchi na"],
 "te": ["ఊపిరి ఆడడం లేదు", "నేను పడిపోయాను లేవలేకపోతున్నాను", "అంబులెన్స్ కావాలి", "ambulance kavali", "nenu padipoyanu levalekapotunnanu"],
 "gu": ["શ્વાસ લેવામાં મુશ્કેલી છે", "હું પડી ગયો છું ઊભો થવાતું નથી", "એમ્બ્યુલન્સ જોઈએ", "ambulance joie", "hu padi gayo chhu uthvatu nathi"],
}
