"""Multilingual citizen replies: acknowledgement, standard safety advice, follow-up questions.

Safety advice is deliberately generic public-safety guidance (never situation-specific orders)
and every reply says it is automated and not an official instruction.
"""
import re

PHRASE_EN = {
    "flood": "flooding", "fire": "a fire", "landslide": "a landslide", "collapse": "a collapse",
    "medical": "a medical emergency", "electrical": "an electrical hazard",
    "tree_road": "a fallen tree or blocked road", "earthquake": "an earthquake", "other": "an emergency",
}
LABEL = {
    "en": {"flood": "Flood", "fire": "Fire", "landslide": "Landslide", "collapse": "Collapse",
           "medical": "Medical emergency", "electrical": "Electrical hazard",
           "tree_road": "Fallen tree / road blocked", "earthquake": "Earthquake", "other": "Unclassified"},
    "hi": {"flood": "बाढ़ / जलभराव", "fire": "आग", "landslide": "भूस्खलन", "collapse": "इमारत/दीवार ढहना",
           "medical": "चिकित्सा आपात स्थिति", "electrical": "बिजली का खतरा",
           "tree_road": "पेड़ गिरना / सड़क बंद", "earthquake": "भूकंप", "other": "अवर्गीकृत"},
    "mr": {"flood": "पूर / पाणी साचणे", "fire": "आग", "landslide": "दरड / भूस्खलन",
           "collapse": "इमारत/भिंत कोसळणे", "medical": "वैद्यकीय आपत्ती", "electrical": "विजेचा धोका",
           "tree_road": "झाड पडणे / रस्ता बंद", "earthquake": "भूकंप", "other": "अवर्गीकृत"},
}

ACK = {
    "en": "We received your report about {inc}{loc}. It has been passed to the control room for review by a person.",
    "hi": "हमें {inc} के बारे में आपकी रिपोर्ट{loc} मिल गई है। इसे समीक्षा के लिए कंट्रोल रूम को भेज दिया गया है।",
    "mr": "{inc} बद्दलचा तुमचा अहवाल{loc} आम्हाला मिळाला आहे. तो तपासणीसाठी नियंत्रण कक्षाकडे पाठवला आहे.",
}
LOC = {"en": " near {n}", "hi": " ({n} के पास)", "mr": " ({n} जवळ)"}

TIPS = {
    "flood": {
        "en": "Move to a higher floor, switch off the mains power, and do not walk or drive through flowing water.",
        "hi": "ऊपरी मंज़िल पर जाएँ, मेन बिजली बंद करें और बहते पानी में न चलें और न गाड़ी चलाएँ।",
        "mr": "वरच्या मजल्यावर जा, मुख्य वीजपुरवठा बंद करा आणि वाहत्या पाण्यातून चालू किंवा गाडी चालवू नका."},
    "fire": {
        "en": "Leave the building immediately, stay low under smoke, do not use lifts, and call 101.",
        "hi": "तुरंत इमारत से बाहर निकलें, धुएँ में झुककर चलें, लिफ्ट का उपयोग न करें और 101 पर कॉल करें।",
        "mr": "ताबडतोब इमारतीबाहेर पडा, धुरात खाली वाकून चाला, लिफ्ट वापरू नका आणि 101 वर कॉल करा."},
    "landslide": {
        "en": "Move away from the slope and the debris path, and keep off the affected road.",
        "hi": "ढलान और मलबे के रास्ते से दूर हट जाएँ और प्रभावित सड़क पर न जाएँ।",
        "mr": "उतार आणि राडारोड्याच्या मार्गापासून दूर जा आणि बाधित रस्त्यावर जाऊ नका."},
    "collapse": {
        "en": "Stay away from the damaged structure, do not enter it, and do not move seriously injured people unless there is immediate danger.",
        "hi": "क्षतिग्रस्त संरचना से दूर रहें, उसके अंदर न जाएँ और गंभीर घायलों को तब तक न हिलाएँ जब तक तत्काल खतरा न हो।",
        "mr": "नुकसान झालेल्या बांधकामापासून दूर रहा, आत जाऊ नका आणि तात्काळ धोका नसल्यास गंभीर जखमींना हलवू नका."},
    "medical": {
        "en": "Keep the person still and warm, give no food or drink if they are unconscious, and call 108 for an ambulance.",
        "hi": "व्यक्ति को शांत और गर्म रखें, बेहोश हो तो खाना-पानी न दें और एम्बुलेंस के लिए 108 पर कॉल करें।",
        "mr": "व्यक्तीला स्थिर आणि उबदार ठेवा, बेशुद्ध असल्यास खाऊ-पिऊ घालू नका आणि रुग्णवाहिकेसाठी 108 वर कॉल करा."},
    "electrical": {
        "en": "Stay well away from fallen wires and any water near them, do not touch anyone in contact with a live wire, and call 112.",
        "hi": "गिरे हुए तारों और उनके पास के पानी से दूर रहें, बिजली के संपर्क में आए व्यक्ति को न छुएँ और 112 पर कॉल करें।",
        "mr": "पडलेल्या तारांपासून आणि जवळच्या पाण्यापासून दूर रहा, विजेच्या संपर्कात आलेल्या व्यक्तीला स्पर्श करू नका आणि 112 वर कॉल करा."},
    "tree_road": {
        "en": "Avoid the blocked road and keep clear of the fallen tree and any wires near it.",
        "hi": "बंद सड़क से बचें और गिरे पेड़ तथा उसके पास के तारों से दूर रहें।",
        "mr": "बंद रस्ता टाळा आणि पडलेल्या झाडापासून व जवळच्या तारांपासून दूर रहा."},
    "earthquake": {
        "en": "Drop, cover and hold on; stay away from windows and move to open ground once the shaking stops.",
        "hi": "झुकें, ढकें और पकड़ें; खिड़कियों से दूर रहें और झटके रुकने पर खुले मैदान में जाएँ।",
        "mr": "खाली बसा, डोके झाका आणि धरून ठेवा; खिडक्यांपासून दूर रहा आणि हादरे थांबल्यावर मोकळ्या जागी जा."},
    "other": {
        "en": "Move to a safe place and call 112 if anyone is in immediate danger.",
        "hi": "सुरक्षित स्थान पर जाएँ और किसी के तत्काल खतरे में होने पर 112 पर कॉल करें।",
        "mr": "सुरक्षित ठिकाणी जा आणि कोणी तात्काळ धोक्यात असल्यास 112 वर कॉल करा."},
}

DISCLAIMER = {
    "en": "This is automated advice, not an official instruction.",
    "hi": "यह स्वचालित सलाह है, आधिकारिक निर्देश नहीं।",
    "mr": "हा स्वयंचलित सल्ला आहे, अधिकृत सूचना नाही.",
}

QUESTIONS = {
    "location": {
        "en": "Which area or landmark are you near?",
        "hi": "आप किस इलाके या लैंडमार्क के पास हैं?",
        "mr": "तुम्ही कोणत्या परिसरात किंवा खुणेजवळ आहात?"},
    "incident": {
        "en": "What exactly is happening: flood, fire, injury, or something else?",
        "hi": "ठीक-ठीक क्या हो रहा है: बाढ़, आग, चोट या कुछ और?",
        "mr": "नक्की काय होत आहे: पूर, आग, दुखापत की आणखी काही?"},
    "people": {
        "en": "How many people are affected or in danger?",
        "hi": "कितने लोग प्रभावित या खतरे में हैं?",
        "mr": "किती लोक बाधित किंवा धोक्यात आहेत?"},
}


def followup_question(row: dict, lang: str):
    lang = lang if lang in ("en", "hi", "mr") else "en"
    for key in ("location", "incident", "people"):
        if key in (row.get("missing") or []):
            return QUESTIONS[key][lang]
    return None


def build_reply(row: dict, lang: str) -> str:
    lang = lang if lang in ("en", "hi", "mr") else "en"
    inc = row.get("incident", "other")
    name = row.get("location_name") or ""
    show_loc = bool(name) and (row.get("loc_conf") or 0) >= 0.5
    loc = LOC[lang].format(n=name) if show_loc else ""
    inc_text = PHRASE_EN.get(inc, "an emergency") if lang == "en" else LABEL[lang].get(inc, LABEL[lang]["other"])
    parts = [ACK[lang].format(inc=inc_text, loc=loc), TIPS.get(inc, TIPS["other"])[lang]]
    q = followup_question(row, lang)
    if q:
        parts.append(q)
    parts.append(DISCLAIMER[lang])
    return " ".join(parts)


def trim_for_speech(text: str, limit: int = 480) -> str:
    """Cut at a sentence boundary under the TTS length limit."""
    if len(text) <= limit:
        return text
    cut = text[:limit]
    idx = max(cut.rfind("."), cut.rfind("।"), cut.rfind("?"))
    return cut[: idx + 1] if idx > 80 else cut
