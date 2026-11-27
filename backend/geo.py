"""Offline gazetteer of Pune localities (English, Hindi and Marathi names).

Coordinates are approximate area centres, good enough for a dashboard. A production system
would plug in a proper geocoder and verified addresses.
"""
import re

PLACES = [
    ("Karve Road", 18.5040, 73.8230, ["karve road", "karve rd", "कर्वे रोड", "कर्वे रस्ता", "कर्वे रस्त्य"]),
    ("Nal Stop", 18.5083, 73.8335, ["nal stop", "nalstop", "नळ स्टॉप", "नळस्टॉप", "नल स्टॉप"]),
    ("Kothrud", 18.5074, 73.8077, ["kothrud", "कोथरूड", "कोथरुड"]),
    ("Deccan Gymkhana", 18.5165, 73.8410, ["deccan", "डेक्कन"]),
    ("Shivajinagar", 18.5308, 73.8475, ["shivajinagar", "shivaji nagar", "शिवाजीनगर", "शिवाजी नगर"]),
    ("Sinhagad Road", 18.4830, 73.8160, ["sinhagad road", "sinhgad road", "सिंहगड रोड", "सिंहगड रस्ता"]),
    ("Warje", 18.4890, 73.8010, ["warje", "वारजे"]),
    ("Bavdhan", 18.5130, 73.7790, ["bavdhan", "बावधन"]),
    ("Baner", 18.5590, 73.7868, ["baner", "बाणेर"]),
    ("Aundh", 18.5580, 73.8075, ["aundh", "औंध"]),
    ("Pashan", 18.5410, 73.7930, ["pashan", "पाषाण"]),
    ("Hadapsar", 18.5089, 73.9260, ["hadapsar", "हडपसर"]),
    ("Kharadi", 18.5515, 73.9400, ["kharadi", "खराडी"]),
    ("Viman Nagar", 18.5679, 73.9143, ["viman nagar", "vimannagar", "विमाननगर", "विमान नगर"]),
    ("Yerwada", 18.5530, 73.8870, ["yerwada", "yerawada", "येरवडा"]),
    ("Koregaon Park", 18.5362, 73.8940, ["koregaon park", "कोरेगाव पार्क"]),
    ("Pune Camp", 18.5136, 73.8800, ["pune camp", "camp area", "कॅम्प", "कैंप"]),
    ("Swargate", 18.5018, 73.8636, ["swargate", "स्वारगेट"]),
    ("Katraj", 18.4575, 73.8677, ["katraj", "कात्रज"]),
    ("Dhankawadi", 18.4660, 73.8530, ["dhankawadi", "धनकवडी"]),
    ("Bibwewadi", 18.4770, 73.8620, ["bibwewadi", "बिबवेवाडी"]),
    ("Kondhwa", 18.4660, 73.8930, ["kondhwa", "कोंढवा"]),
    ("Wanowrie", 18.4950, 73.8960, ["wanowrie", "wanwadi", "वानवडी"]),
    ("Pimpri", 18.6279, 73.8009, ["pimpri", "पिंपरी"]),
    ("Chinchwad", 18.6298, 73.7997, ["chinchwad", "चिंचवड"]),
    ("Wakad", 18.5984, 73.7600, ["wakad", "वाकड"]),
    ("Hinjewadi", 18.5912, 73.7380, ["hinjewadi", "hinjawadi", "हिंजवडी", "हिंजेवाडी"]),
    ("Bhosari", 18.6460, 73.8450, ["bhosari", "भोसरी"]),
    ("Sangvi", 18.5830, 73.8130, ["sangvi", "sangavi", "सांगवी"]),
    ("Sadashiv Peth", 18.5130, 73.8540, ["sadashiv peth", "सदाशिव पेठ"]),
    ("Shaniwar Wada", 18.5195, 73.8553, ["shaniwar wada", "शनिवार वाडा"]),
    ("Bhide Bridge", 18.5143, 73.8450, ["bhide bridge", "bhide pool", "भिडे पूल", "भिडे ब्रिज"]),
    ("Sangamwadi", 18.5320, 73.8730, ["sangamwadi", "sangam bridge", "संगमवाडी"]),
    ("Dandekar Bridge", 18.4980, 73.8420, ["dandekar bridge", "dandekar pool", "दांडेकर पूल"]),
    ("Ambil Odha", 18.4850, 73.8560, ["ambil odha", "aambil odha", "आंबिल ओढ", "आंबील ओढ"]),
    ("Sahakarnagar", 18.4880, 73.8580, ["sahakarnagar", "sahakar nagar", "सहकारनगर", "सहकार नगर"]),
    ("Nigdi", 18.6520, 73.7700, ["nigdi", "निगडी"]),
    ("Khadki", 18.5640, 73.8460, ["khadki", "खडकी"]),
    ("Bopodi", 18.5700, 73.8330, ["bopodi", "बोपोडी"]),
    ("Dhayari", 18.4500, 73.8000, ["dhayari", "धायरी"]),
    ("Narhe", 18.4560, 73.8150, ["narhe", "नऱ्हे", "नर्हे"]),
    ("Undri", 18.4640, 73.9100, ["undri", "उंड्री"]),
    ("Magarpatta", 18.5140, 73.9300, ["magarpatta", "मगरपट्टा"]),
    ("Mundhwa", 18.5300, 73.9250, ["mundhwa", "मुंढवा"]),
    ("Lohegaon", 18.5790, 73.9200, ["lohegaon", "लोहगाव"]),
    ("Alandi", 18.6770, 73.8970, ["alandi", "आळंदी"]),
    ("Wagholi", 18.5800, 73.9800, ["wagholi", "वाघोली"]),
]

PUNE_CENTRE = ("Pune (area not specified)", 18.5204, 73.8567)

_compiled = []
for _name, _lat, _lng, _aliases in PLACES:
    for _a in _aliases:
        _a = _a.lower()
        if re.search(r"[\u0900-\u097f]", _a):
            _pat = re.compile(re.escape(_a))
        else:
            _pat = re.compile(r"(?<![a-z])" + re.escape(_a) + r"(?![a-z])")
        _compiled.append((len(_a), _pat, _name, _lat, _lng))
_compiled.sort(key=lambda x: -x[0])


def find(text: str):
    """Return the best locality match as {name, lat, lng, conf} or None.

    conf is 0.9 for a named locality and 0.35 when only 'Pune' is mentioned.
    """
    t = (text or "").lower()
    for _ln, pat, name, lat, lng in _compiled:
        if pat.search(t):
            return {"name": name, "lat": lat, "lng": lng, "conf": 0.9}
    if "pune" in t or "पुणे" in t:
        return {"name": PUNE_CENTRE[0], "lat": PUNE_CENTRE[1], "lng": PUNE_CENTRE[2], "conf": 0.35}
    return None
