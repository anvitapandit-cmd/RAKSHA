"""Rule-based extraction: incident type, location, people, severity score, resources, gaps.

Deliberately transparent: every point added to the priority score comes with a human-readable
reason, so the dashboard can explain *why* a report was flagged. Works offline in English,
Hindi and Marathi (keywords in all three scripts). No model call is needed, which keeps the
demo fast and deterministic. Sarvam translation, when available, adds an English copy that is
scanned too.
"""
import re

from . import geo

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

LABELS = {
    "flood": "Flood / waterlogging",
    "fire": "Fire",
    "landslide": "Landslide / mudslide",
    "collapse": "Building / wall collapse",
    "medical": "Medical emergency",
    "electrical": "Electrical hazard",
    "tree_road": "Fallen tree / road blocked",
    "earthquake": "Earthquake",
    "other": "Unclassified emergency",
}

RES_NAMES = {
    "boats": "Rescue boats",
    "rescue": "Rescue team",
    "medical": "Ambulance / medical",
    "fire": "Fire brigade",
    "shelter": "Shelter",
    "food": "Food & drinking water",
    "power": "Power cut-off",
    "road": "Road clearing",
    "police": "Police / traffic",
}

# incident -> (base score, keywords in en/hi/mr)
INCIDENTS = {
    "flood": (30, [
        "flood", "flooding", "flooded", "water log", "waterlog", "water level", "water entering",
        "water is entering", "water has entered", "water entered", "submerg", "overflow", "inundat",
        "rising water", "water is rising", "water is coming", "water coming", "water into", "पाणी वाढ",
        "पानी बढ़", "पानी आ रहा", "पूर आ", "पूरस", "पुराच", "पूराच", "पुरात", "बाढ़", "बाढ", "जलभराव",
        "पाणी शिर", "पाणी साच", "पाणी भर", "पाणी घुस", "पानी भर", "पानी घुस", "डूब", "पाण्यात",
        "नदीला", "ओढ्याला", "नदीकाठ"]),
    "fire": (45, [
        "fire", "blaze", "burning", "smoke", "flames", "आग लग", "आग लाग", "आगीत", "आगी", "धूर",
        "धुआं", "धुआँ", "जळत", "जल रहा", "जल रही", "फायर ब्रिगेड", "अग्निशमन", "दमकल"]),
    "landslide": (45, [
        "landslide", "mudslide", "mud slide", "land slide", "rockfall", "rock fall", "भूस्खलन",
        "दरड", "मिट्टी धंस", "ढासळ"]),
    "collapse": (50, [
        "collapse", "caved in", "cave-in", "rubble", "debris", "wall fell", "building fell",
        "roof fell", "slab fell", "दीवार गिर", "इमारत गिर", "इमारत कोसळ", "भिंत कोसळ", "इमारत की दीवार",
        "मलबे", "मलबा", "ढह", "कोसळ"]),
    "medical": (35, [
        "ambulance", "injured", "injury", "unconscious", "bleeding", "heart attack", "not breathing",
        "medical", "hospital", "seizure", "faint", "घायल", "जखमी", "बेशुद्ध", "बेहोश", "रुग्णवाहिका",
        "एम्बुलेंस", "एंबुलेंस", "अस्पताल", "दवाखान", "दिल का दौरा"]),
    "electrical": (35, [
        "electric wire", "live wire", "live electric", "electrocut", "electric shock", "got a shock",
        "power line", "short circuit", "high tension", "करंट", "विजेची तार", "बिजली का तार",
        "बिजली की तार", "शॉक"]),
    "tree_road": (15, [
        "fallen tree", "tree fell", "tree has fallen", "tree down", "tree collapsed", "road blocked",
        "road is blocked", "blocked road", "roadblock", "झाड", "रस्ता बंद", "रास्ता बंद", "सड़क बंद",
        "पेड़ गिर", "पेड़ टूट"]),
    "earthquake": (40, ["earthquake", "tremor", "quake", "भूकंप", "भूकम्प"]),
}

# (flag, points, reason, keywords)
CUES = [
    ("trapped", 25, "People reported trapped", [
        "trapped", "stuck", "stranded", "marooned", "can't get out", "cannot get out", "buried",
        "अडकल", "फंस", "फस गए", "फसे", "दबे", "दबला", "दबल"]),
    ("life", 25, "Possible threat to life", [
        "drown", "dying", "dead", "died", "death", "unconscious", "not breathing", "मृत", "मर गया",
        "मर गई", "बेशुद्ध", "बेहोश", "बुडत", "बुडाल", "डूब रहा", "डूब रहे", "डूब रही"]),
    ("injury", 12, "Injuries reported", [
        "injur", "bleeding", "hurt", "got a shock", "electric shock", "जखमी", "घायल", "चोट"]),
    ("vulnerable", 12, "Children, elderly or other vulnerable people mentioned", [
        "child", "children", "kids", "baby", "infant", "elderly", "old man", "old woman", "pregnant",
        "disabled", "लहान", "मुले", "मुलं", "बच्चे", "बच्चों", "वृद्ध", "म्हातार", "ज्येष्ठ", "गर्भवती"]),
    ("urgent", 8, "Urgent request for help", [
        "urgent", "immediately", "asap", "help", "please send", "emergency", "quickly", "तातडी",
        "मदत", "मदद", "बचाओ", "वाचवा", "जल्दी", "फौरन", "आपातकाल"]),
    ("severe", 10, "Situation described as severe or worsening", [
        "severe", "heavy", "massive", "serious", "rapidly", "rising", "increasing", "huge",
        "thick smoke", "spreading", "live wire", "live electric", "high tension", "गंभीर", "भयंकर",
        "खूप", "बहुत", "वाढत", "बढ़", "फैल"]),
    ("houses", 8, "Hazard reaching homes or buildings", [
        "entering", "entered", "into houses", "inside house", "ground floor", "तळमजल", "घरात",
        "घरांमध्ये", "घर में", "घरों में", "घुस", "शिरल"]),
    ("minor", -20, "Described as minor", [
        "minor", "small amount", "slight", "not serious", "no problem", "थोडे", "थोडं", "किरकोळ",
        "हलका", "कोई दिक्कत नहीं", "अडचण नाही"]),
]

NUM_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "एक": 1, "दो": 2, "दोन": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5, "पाच": 5, "छह": 6,
    "सहा": 6, "सात": 7, "आठ": 8, "नौ": 9, "नऊ": 9, "दस": 10, "दहा": 10,
}
PEOPLE_WORDS = ["people", "persons", "person", "members", "families", "family", "residents", "जण", "लोग",
                "लोक", "व्यक्ती", "व्यक्ति", "माणसे", "कुटुंब", "परिवार"]
_num_alt = "|".join(sorted((re.escape(w) for w in NUM_WORDS), key=len, reverse=True))
_ppl_alt = "|".join(sorted((re.escape(w) for w in PEOPLE_WORDS), key=len, reverse=True))
PEOPLE_RE = re.compile(r"(?<![\w\u0900-\u097f])(\d{1,4}|" + _num_alt + r")\s*\+?\s*(?:" + _ppl_alt + r")", re.I)

RES_RULES = {
    "boats": (["boat", "boats", "dinghy", "नाव", "बोट"], []),
    "rescue": (["rescue", "ndrf", "बचाव"], ["collapse", "landslide"]),
    "medical": (["ambulance", "injured", "unconscious", "bleeding", "एम्बुलेंस", "एंबुलेंस", "रुग्णवाहिका",
                 "जखमी", "घायल"], ["medical"]),
    "fire": (["fire brigade", "फायर ब्रिगेड", "अग्निशमन", "दमकल"], ["fire"]),
    "shelter": (["shelter", "evacuat", "homeless", "निवारा", "आसरा", "बेघर"], []),
    "food": (["food", "drinking water", "खाना", "जेवण", "अन्न", "पीने का पानी", "पिण्याचे पाणी"], []),
    "power": (["power cut", "switch off power", "बिजली बंद", "वीज बंद"], ["electrical"]),
    "road": ([], ["tree_road", "landslide"]),
    "police": (["traffic", "police", "पोलीस", "पुलिस", "वाहतूक", "यातायात", "जाम"], ["tree_road"]),
}


def level_for(score: int) -> str:
    if score >= 75:
        return "critical"
    if score >= 55:
        return "high"
    if score >= 35:
        return "medium"
    return "low"


def detect_incident(text: str):
    """Return (incident_key, keyword_hits). ('other', 0) if nothing matches."""
    t = (text or "").lower()
    best = ("other", 0, -1.0)
    for key, (base, kws) in INCIDENTS.items():
        hits = sum(1 for k in kws if k in t)
        if hits:
            val = hits * 10 + base / 10
            if val > best[2]:
                best = (key, hits, val)
    return best[0], best[1]


def extract_people(t: str):
    best = None
    for m in PEOPLE_RE.finditer(t):
        tok = m.group(1).lower()
        n = int(tok) if tok.isdigit() else NUM_WORDS.get(tok)
        if n and n < 5000 and (best is None or n > best):
            best = n
    return best


def analyze(raw: str, english: str = "", gps=None) -> dict:
    """Analyse one report. gps is an optional (lat, lng) tuple from the reporter's device."""
    text = ((raw or "") + " \n " + (english or "")).translate(DEV_DIGITS)
    t = text.lower()

    inc, _ = detect_incident(t)
    base = INCIDENTS[inc][0] if inc in INCIDENTS else 10
    score = base
    reasons = [f"Base {base}: {LABELS[inc]}"]

    flags = {}
    for flag, pts, reason, kws in CUES:
        if any(k in t for k in kws):
            flags[flag] = True
            score += pts
            reasons.append(f"{pts:+d} {reason}")

    people = extract_people(t)
    if people:
        pts = min(15, 2 * people)
        score += pts
        reasons.append(f"+{pts} {people} people reported affected")

    score = max(5, min(95, score))

    # resources
    res = []
    for rid, (kws, incs) in RES_RULES.items():
        if any(k in t for k in kws) or inc in incs:
            res.append(rid)
    extra = set()
    if inc == "flood" and flags.get("trapped"):
        extra.update(["boats", "rescue"])
    if flags.get("trapped") and inc != "flood":
        extra.add("rescue")
    if flags.get("injury") or flags.get("life"):
        extra.add("medical")
    if inc == "flood" and flags.get("houses"):
        extra.add("shelter")
    for e in extra:
        if e not in res:
            res.append(e)
    order = list(RES_NAMES)
    res.sort(key=order.index)

    # location
    loc = geo.find(text)
    if loc:
        name, lat, lng, conf = loc["name"], loc["lat"], loc["lng"], loc["conf"]
    elif gps and gps[0] is not None and gps[1] is not None:
        name, lat, lng, conf = "Shared GPS location", float(gps[0]), float(gps[1]), 0.8
    else:
        name, lat, lng, conf = "", None, None, 0.0

    missing = []
    if conf < 0.5:
        missing.append("location")
    if inc == "other":
        missing.append("incident")
    if people is None and score >= 55:
        missing.append("people")

    parts = [LABELS[inc]]
    if name:
        parts.append(name)
    if people:
        parts.append(f"{people} people")
    summary = " — ".join(parts)

    return {
        "incident": inc,
        "location_name": name,
        "lat": lat,
        "lng": lng,
        "loc_conf": conf,
        "base_score": score,
        "score": score,
        "level": level_for(score),
        "people": people,
        "resources": res,
        "reasons": reasons,
        "missing": missing,
        "summary": summary,
    }
