"""What callers say and what the agent answers, in five language varieties.

Written by one person. Have native speakers review it before real use.
"""

INTENTS = {
    "emergency": ["fire", "ambulance", "accident", "heart attack", "live wire", "gas leak", "आग", "एंबुलेंस", "एम्बुलेंस", "दुर्घटना", "aag lag", "aag lagi",
                  "தீ விபத்து", "ஆம்புலன்ஸ்", "விபத்து", "আগুন", "অ্যাম্বুলেন্স", "দুর্ঘটনা"],
    "human": ["human", "real person", "talk to someone", "officer", "operator", "अधिकारी", "इंसान", "किसी से बात", "adhikari", "insaan", "kisi se baat",
              "அதிகாரி", "மனிதரிடம்", "অফিসার", "মানুষের সাথে"],
    "status": ["status", "ticket", "track", "स्थिति", "स्टेटस", "टिकट", "kya hua", "நிலை", "டிக்கெட்", "অবস্থা", "স্ট্যাটাস", "টিকিট"],
    "scheme": ["scheme", "pension", "benefit", "eligible", "योजना", "पेंशन", "पात्र", "yojana", "திட்டம்", "ஓய்வூதியம்", "பென்ஷன்", "প্রকল্প", "পেনশন", "ভাতা"],
    "complaint": ["complaint", "complain", "report a problem", "not working", "शिकायत", "shikayat", "புகார்", "অভিযোগ"],
    "cancel": ["cancel", "never mind", "forget it", "रद्द", "रहने दो", "rehne do", "ரத்து", "বাতিল"],
    "repeat": ["repeat", "say again", "pardon", "फिर से", "दोबारा", "phir se", "dobara", "மீண்டும்", "আবার বলুন"],
}
CATEGORIES = {
    "water": ["water", "tap", "pipe", "पानी", "नल", "paani", "pani", "தண்ணீர்", "குடிநீர்", "জল", "পানি"],
    "power": ["power", "electricity", "transformer", "बिजली", "bijli", "மின்சாரம்", "কারেন্ট", "বিদ্যুৎ"],
    "road": ["road", "pothole", "सड़क", "गड्ढा", "sadak", "gaddha", "சாலை", "রাস্তা"],
    "garbage": ["garbage", "trash", "waste", "कचरा", "kachra", "குப்பை", "আবর্জনা", "ময়লা"],
}
YES = ["yes", "yeah", "correct", "right", "ok", "हाँ", "हां", "जी", "सही", "haan", "sahi", "theek hai", "ஆம்", "ஆமா", "சரி", "হ্যাঁ", "ঠিক"]
NO = ["no", "wrong", "नहीं", "गलत", "nahi", "nahin", "galat", "இல்லை", "தவறு", "না", "ভুল"]

NAMES = {
    "water": {"en": "water", "hi": "पानी", "hi-Latn": "paani", "ta": "தண்ணீர்", "bn": "জল"},
    "power": {"en": "electricity", "hi": "बिजली", "hi-Latn": "bijli", "ta": "மின்சாரம்", "bn": "বিদ্যুৎ"},
    "road": {"en": "road", "hi": "सड़क", "hi-Latn": "sadak", "ta": "சாலை", "bn": "রাস্তা"},
    "garbage": {"en": "garbage", "hi": "कचरा", "hi-Latn": "kachra", "ta": "குப்பை", "bn": "আবর্জনা"},
    "open": {"en": "open", "hi": "खुली", "hi-Latn": "khuli", "ta": "திறந்த நிலை", "bn": "খোলা"},
}

REPLIES = {
    "welcome": {
        "en": "Hello. I can register a complaint, check a ticket, or check a pension scheme. What do you need?",
        "hi": "नमस्ते। मैं शिकायत दर्ज कर सकती हूँ, टिकट की स्थिति बता सकती हूँ या पेंशन योजना जाँच सकती हूँ। आपको क्या चाहिए?",
        "hi-Latn": "Namaste. Main shikayat darj kar sakti hoon, ticket ka status bata sakti hoon ya pension yojana check kar sakti hoon. Aapko kya chahiye?",
        "ta": "வணக்கம். புகார் பதிவு, டிக்கெட் நிலை, ஓய்வூதியத் திட்டம் ஆகியவற்றில் உதவ முடியும். என்ன வேண்டும்?",
        "bn": "নমস্কার। আমি অভিযোগ নিতে, টিকিটের অবস্থা জানাতে বা পেনশন প্রকল্প দেখতে পারি। আপনার কী দরকার?"},
    "ask_category": {
        "en": "What is the problem: water, electricity, road or garbage?", "hi": "समस्या क्या है: पानी, बिजली, सड़क या कचरा?",
        "hi-Latn": "Problem kya hai: paani, bijli, sadak ya kachra?", "ta": "என்ன பிரச்சினை: தண்ணீர், மின்சாரம், சாலை அல்லது குப்பை?",
        "bn": "সমস্যা কী: জল, বিদ্যুৎ, রাস্তা না আবর্জনা?"},
    "ask_area": {
        "en": "Which ward number is it in?", "hi": "यह किस वार्ड नंबर में है?", "hi-Latn": "Yeh kis ward number mein hai?",
        "ta": "எந்த வார்டு எண்?", "bn": "কত নম্বর ওয়ার্ডে?"},
    "confirm": {
        "en": "A {category} complaint for ward {area}. Shall I register it?", "hi": "वार्ड {area} में {category} की शिकायत। दर्ज कर दूँ?",
        "hi-Latn": "Ward {area} mein {category} ki shikayat. Darj kar doon?", "ta": "வார்டு {area}, {category} புகார். பதிவு செய்யட்டுமா?",
        "bn": "ওয়ার্ড {area}, {category} নিয়ে অভিযোগ। নথিভুক্ত করব?"},
    "registered": {
        "en": "Done. Your ticket number is {ticket}.", "hi": "हो गया। आपका टिकट नंबर {ticket} है।", "hi-Latn": "Ho gaya. Aapka ticket number {ticket} hai.",
        "ta": "முடிந்தது. உங்கள் டிக்கெட் எண் {ticket}.", "bn": "হয়ে গেছে। আপনার টিকিট নম্বর {ticket}।"},
    "ask_ticket": {
        "en": "What is your ticket number?", "hi": "आपका टिकट नंबर क्या है?", "hi-Latn": "Aapka ticket number kya hai?",
        "ta": "உங்கள் டிக்கெட் எண் என்ன?", "bn": "আপনার টিকিট নম্বর কত?"},
    "status": {
        "en": "Ticket {ticket}, {category}, ward {area}: {state}.", "hi": "टिकट {ticket}, {category}, वार्ड {area}: {state}।",
        "hi-Latn": "Ticket {ticket}, {category}, ward {area}: {state}.", "ta": "டிக்கெட் {ticket}, {category}, வார்டு {area}: {state}.",
        "bn": "টিকিট {ticket}, {category}, ওয়ার্ড {area}: {state}।"},
    "no_ticket": {
        "en": "I cannot find ticket {ticket}. Please say the number again.", "hi": "टिकट {ticket} नहीं मिला। नंबर फिर से बताइए।",
        "hi-Latn": "Ticket {ticket} nahi mila. Number phir se bataiye.", "ta": "டிக்கெட் {ticket} கிடைக்கவில்லை. எண்ணை மீண்டும் சொல்லுங்கள்.",
        "bn": "টিকিট {ticket} পাওয়া যায়নি। নম্বরটি আবার বলুন।"},
    "ask_age": {
        "en": "How old is the applicant?", "hi": "आवेदक की उम्र कितनी है?", "hi-Latn": "Applicant ki umar kitni hai?",
        "ta": "விண்ணப்பதாரரின் வயது என்ன?", "bn": "আবেদনকারীর বয়স কত?"},
    "ask_income": {
        "en": "What is the family's yearly income in rupees?", "hi": "परिवार की सालाना आय कितने रुपये है?",
        "hi-Latn": "Parivaar ki saalana income kitne rupaye hai?", "ta": "குடும்பத்தின் ஆண்டு வருமானம் எத்தனை ரூபாய்?",
        "bn": "পরিবারের বছরে আয় কত টাকা?"},
    "eligible": {
        "en": "You may qualify under the demo rules. An officer makes the final decision.", "hi": "डेमो नियमों के अनुसार आप पात्र हो सकते हैं। अंतिम निर्णय अधिकारी लेंगे।",
        "hi-Latn": "Demo niyam ke hisaab se aap eligible ho sakte hain. Final faisla officer karenge.",
        "ta": "மாதிரி விதிகளின்படி நீங்கள் தகுதி பெறலாம். இறுதி முடிவை அதிகாரி எடுப்பார்.", "bn": "নমুনা নিয়মে আপনি যোগ্য হতে পারেন। চূড়ান্ত সিদ্ধান্ত অফিসার নেবেন।"},
    "not_eligible": {
        "en": "The demo rules do not seem to fit. You can still ask an officer to check.", "hi": "डेमो नियम मेल नहीं खाते। आप फिर भी अधिकारी से जाँच करा सकते हैं।",
        "hi-Latn": "Demo niyam match nahi karte. Aap phir bhi officer se check kara sakte hain.",
        "ta": "மாதிரி விதிகள் பொருந்தவில்லை. அதிகாரியிடம் சரிபார்க்கலாம்.", "bn": "নমুনা নিয়মের সাথে মিলছে না। তবু অফিসারকে দেখাতে পারেন।"},
    "handoff": {
        "en": "I am connecting you to a person and passing on what you told me.", "hi": "मैं आपको अधिकारी से जोड़ रही हूँ और आपकी बात उन्हें बता रही हूँ।",
        "hi-Latn": "Main aapko adhikari se jod rahi hoon aur aapki baat unhe bata rahi hoon.",
        "ta": "உங்களை அதிகாரியுடன் இணைக்கிறேன். நீங்கள் சொன்னதை அவருக்குத் தெரிவிக்கிறேன்.", "bn": "আমি আপনাকে একজন অফিসারের সাথে যুক্ত করছি এবং আপনার কথা জানাচ্ছি।"},
    "emergency": {
        "en": "If anyone is in danger, call 112 now. I am also alerting a person.", "hi": "अगर कोई खतरे में है तो अभी 112 पर कॉल करें। मैं अधिकारी को भी बता रही हूँ।",
        "hi-Latn": "Agar koi khatre mein hai to abhi 112 par call karein. Main adhikari ko bhi bata rahi hoon.",
        "ta": "யாராவது ஆபத்தில் இருந்தால் உடனே 112 ஐ அழைக்கவும். அதிகாரிக்கும் தெரிவிக்கிறேன்.", "bn": "কেউ বিপদে থাকলে এখনই 112 নম্বরে ফোন করুন। আমি অফিসারকেও জানাচ্ছি।"},
    "cancelled": {
        "en": "Cancelled. Is there anything else?", "hi": "रद्द कर दिया। और कुछ?", "hi-Latn": "Cancel kar diya. Aur kuch?",
        "ta": "ரத்து செய்யப்பட்டது. வேறு ஏதாவது?", "bn": "বাতিল করা হয়েছে। আর কিছু?"},
    "sorry": {
        "en": "Sorry, I did not follow.", "hi": "माफ़ कीजिए, मैं समझी नहीं।", "hi-Latn": "Maaf kijiye, main samjhi nahi.",
        "ta": "மன்னிக்கவும், புரியவில்லை.", "bn": "দুঃখিত, বুঝতে পারিনি।"},
}
