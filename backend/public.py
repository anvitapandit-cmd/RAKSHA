"""Public view: a read-only, anonymised picture of every active report, plus Q&A for citizens.

What the public CAN see: incident type, locality (never an exact address), time, whether a person has
verified it, the report text with phone numbers and e-mails removed, and generic safety advice.

What the public can NOT see: priority scores and their reasons, who reported, the reply that was sent,
false alarms, resolved items, or any control-room action. Nothing in this module changes data.

Everything is described as a citizen report. "No reports" is never presented as "safe".
"""
import json
import re
import time

from . import db, geo, i18n, intel, nlp, replies, sarvam

SHOWN = ("new", "verified")  # statuses visible to the public
GPS_NAME = "Shared GPS location"

HELPLINES = {
    "en": "Emergency numbers (India): 112 national emergency, 100 police, 101 fire, 108 ambulance. "
          "If anyone is in immediate danger, call 112 first.",
    "hi": "आपातकालीन नंबर (भारत): 112 राष्ट्रीय आपातकालीन, 100 पुलिस, 101 दमकल, 108 एम्बुलेंस। "
          "तत्काल खतरे में कोई हो तो पहले 112 पर कॉल करें।",
    "mr": "आपत्कालीन क्रमांक (भारत): 112 राष्ट्रीय आपत्कालीन, 100 पोलीस, 101 अग्निशमन, 108 रुग्णवाहिका. "
          "तात्काळ धोका असल्यास आधी 112 वर कॉल करा.",
}
CAVEAT = ("These are citizen reports and many are not yet verified. Avoid affected areas where you can, "
          "and follow official updates from IMD, NDMA and local authorities.")

_PHONE = re.compile(r"(?<!\d)\+?\d[\d\s().\-]{7,}\d(?!\d)")
_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+")


# ------------------------------------------------------------------ sanitising
def scrub(text: str, limit: int = 300) -> str:
    """Remove phone numbers and e-mail addresses, collapse whitespace, trim."""
    t = _EMAIL.sub("[hidden]", text or "")
    t = _PHONE.sub("[hidden]", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= limit else t[:limit].rstrip() + "…"


def age(ts: float) -> str:
    m = max(0, int((time.time() - (ts or time.time())) // 60))
    if m < 1:
        return "just now"
    if m < 60:
        return f"{m} min ago"
    h = m // 60
    return f"{h} h ago" if h < 24 else f"{h // 24} d ago"


def public_row(r: dict) -> dict:
    gps = r["location_name"] == GPS_NAME
    located = r.get("lat") is not None and (r.get("loc_conf") or 0) >= 0.5
    lat = lng = None
    if located:
        # GPS points are rounded to ~1 km so a reporter's doorstep is never exposed
        lat, lng = (round(r["lat"], 2), round(r["lng"], 2)) if gps else (r["lat"], r["lng"])
    raw = r.get("raw_text") or ""
    eng = r.get("english_text") or ""
    return {
        "id": r["id"],
        "created_at": r["created_at"],
        "incident": r["incident"],
        "incident_label": nlp.LABELS.get(r["incident"], "Unclassified emergency"),
        "area": "Shared location (approximate)" if gps else (r.get("location_name") or ""),
        "lat": lat, "lng": lng,
        "verified": r["status"] == "verified",
        "cluster_id": r.get("cluster_id"),
        "cluster_size": r.get("cluster_size") or 1,
        "lang": r.get("lang") or "en",
        "channel": r.get("source") or "text",
        "text": scrub(raw),
        "english": scrub(eng) if eng and eng.strip().lower() != raw.strip().lower() else "",
        "needs": [nlp.RES_NAMES.get(x, x) for x in (r.get("resources") or [])],
    }


def public_rows() -> list:
    rows = [r for r in db.all() if r["status"] in SHOWN]
    rows.sort(key=lambda r: -(r["created_at"] or 0))
    return [public_row(r) for r in rows]


def _hotspots(rows: list) -> list:
    groups = {}
    for r in rows:
        if r["cluster_size"] > 1 and r["cluster_id"] is not None:
            groups.setdefault(r["cluster_id"], []).append(r)
    out = []
    for cid, members in groups.items():
        areas = [m["area"] for m in members if m["area"]]
        place = max(set(areas), key=areas.count) if areas else "Area not yet known"
        pt = next((m for m in members if m["lat"] is not None), None)
        out.append({"cluster_id": cid, "area": place, "incident": members[0]["incident"],
                    "incident_label": members[0]["incident_label"], "count": len(members),
                    "verified": sum(1 for m in members if m["verified"]),
                    "lat": pt["lat"] if pt else None, "lng": pt["lng"] if pt else None,
                    "ids": [m["id"] for m in members]})
    out.sort(key=lambda h: (-h["count"], h["area"]))
    return out


def snapshot() -> dict:
    rows = public_rows()
    present = {r["incident"] for r in rows} | {"other"}
    return {
        "updated": time.time(),
        "reports": rows,
        "hotspots": _hotspots(rows),
        "stats": {
            "total": len(rows),
            "verified": sum(1 for r in rows if r["verified"]),
            "unverified": sum(1 for r in rows if not r["verified"]),
            "located": sum(1 for r in rows if r["lat"] is not None),
        },
        "safety": {k: replies.TIPS[k] for k in present if k in replies.TIPS},
        "disclaimer": replies.DISCLAIMER,
        "helplines": HELPLINES,
    }


# ------------------------------------------------------------------- Q&A
def _has(q: str, words: list) -> bool:
    return any(w in q for w in words)


HELP_W = ["emergency number", "helpline", "help line", "phone number", "who to call", "whom to call",
          "which number", "call 112", "हेल्पलाइन", "आपातकालीन नंबर", "आपत्कालीन क्रमांक", "कोणाला कॉल", "किसे कॉल",
          "नंबर", "क्रमांक"]
SAFETY_W = ["what should i do", "what do i do", "what to do", "how to stay safe", "stay safe", "safety",
            "precaution", "tips", "advice", "काय करावे", "काय करू", "क्या करें", "क्या करूँ", "क्या करूं", "सुरक्षा",
            "खबरदारी", "सावधान"]
VERIFY_W = ["verified", "confirmed", "is it true", "is this true", "fake", "genuine", "सत्यापित", "पडताळ",
            "खरे आहे", "सच है"]
AREAS_W = ["which areas", "what areas", "affected areas", "most affected", "hotspot", "where is", "where are",
           "कुठे", "कहाँ", "कहां", "कोणते परिसर", "कौन से इलाके", "परिसर", "इलाके"]
OVERVIEW_W = ["what is happening", "what's happening", "whats happening", "situation", "overview", "summary",
              "summarise", "summarize", "update", "news", "status", "सारांश", "परिस्थिती", "परिस्थिति", "स्थिति",
              "स्थिती", "काय चालू", "क्या हो रहा"]


def _line(r: dict) -> str:
    tag = "verified" if r["verified"] else "not yet verified"
    return f"• {r['incident_label']} — {r['area'] or 'location not yet known'} ({age(r['created_at'])}, {tag})"


def _area_counts(rows: list, n: int = 4) -> str:
    counts = {}
    for r in rows:
        if r["area"]:
            counts[r["area"]] = counts.get(r["area"], 0) + 1
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return ", ".join(f"{a} ({c})" for a, c in top)


def _status_answer(rows: list, inc: str, hit: bool, pname: str, place: dict) -> tuple:
    label = nlp.LABELS[inc].lower() if hit else ""
    scope = [r for r in rows if (not hit or r["incident"] == inc) and (not pname or r["area"] == pname)]
    ids = [r["id"] for r in scope]
    what = f" about {label}" if hit else ""
    where = f" in {pname}" if pname else ""
    if scope:
        ver = sum(1 for r in scope if r["verified"])
        n = len(scope)
        lines = [f"{n} active citizen report{'s' if n != 1 else ''}{what}{where}: {ver} verified by a person, "
                 f"{n - ver} not yet verified. Most recent: {age(scope[0]['created_at'])}."]
        lines += [_line(r) for r in scope[:4]]
        if not pname and len({r['area'] for r in scope if r['area']}) > 1:
            lines.append("Areas mentioned: " + _area_counts(scope) + ".")
        lines.append(CAVEAT)
        return "\n".join(lines), ids
    # nothing found: never say "safe"
    msg = f"No active citizen reports{what}{where} have been received yet. That does not mean it is safe."
    if pname and place:
        near = []
        for r in rows:
            if r["lat"] is None or r["area"] == pname:
                continue
            d = intel.haversine(place["lat"], place["lng"], r["lat"], r["lng"])
            if d <= 3.0:
                near.append((d, r))
        if near:
            near.sort(key=lambda x: x[0])
            d, r = near[0]
            nearby = [x for _, x in near if x["area"] == r["area"]]
            msg += (f" Nearest reported area: {r['area']}, about {d:.1f} km away, {len(nearby)} report"
                    f"{'s' if len(nearby) != 1 else ''} ({r['incident_label'].lower()}).")
            ids = [x["id"] for x in nearby]
    return msg + " " + CAVEAT, ids


def _overview_answer(rows: list) -> tuple:
    n = len(rows)
    ver = sum(1 for r in rows if r["verified"])
    types = {}
    for r in rows:
        types[r["incident_label"]] = types.get(r["incident_label"], 0) + 1
    t = ", ".join(f"{k.lower()} ({v})" for k, v in sorted(types.items(), key=lambda kv: -kv[1])[:4])
    areas = _area_counts(rows)
    msg = (f"{n} active citizen report{'s' if n != 1 else ''}: {t}. {ver} verified by a person, {n - ver} not yet "
           f"verified." + (f" Most reports come from: {areas}." if areas else "") + " " + CAVEAT)
    return msg, []  # no pin highlighting for a city-wide overview


def _areas_answer(rows: list, inc: str, hit: bool) -> tuple:
    scope = [r for r in rows if not hit or r["incident"] == inc]
    hs = [h for h in _hotspots(scope)]
    if hs:
        msg = "Areas with several reports of the same kind:\n" + "\n".join(
            f"• {h['area']}: {h['count']} reports of {h['incident_label'].lower()} ({h['verified']} verified)"
            for h in hs[:6]) + "\n" + CAVEAT
        return msg, [i for h in hs[:4] for i in h["ids"]]
    if scope:
        msg = "Areas with reports: " + _area_counts(scope, 8) + ". No area has several similar reports yet. " + CAVEAT
        return msg, [r["id"] for r in scope]
    return "No active reports right now. That does not mean everywhere is safe. " + CAVEAT, []


def _verify_answer(rows: list) -> tuple:
    ver = sum(1 for r in rows if r["verified"])
    return (f"{ver} of {len(rows)} active reports {'has' if ver == 1 else 'have'} been verified by a person in "
            f"the control room. A report "
            f"is marked verified only after someone has checked it. Not yet verified does not mean false, but "
            f"treat it with caution. {CAVEAT}", [r["id"] for r in rows if r["verified"]])


async def _llm(question: str, rows: list, qlang: str):
    ctx = [{"id": r["id"], "incident": r["incident_label"], "area": r["area"], "when": age(r["created_at"]),
            "verified": r["verified"], "text": r["english"] or r["text"][:160]} for r in rows[:30]]
    sys = ("You answer questions from members of the public about citizen reports received by a city "
           "emergency-reporting tool. Use ONLY the JSON reports provided. Reports are unverified unless "
           "verified is true. Never say an area is safe, never give evacuation or medical orders, and never "
           "claim to dispatch help. For anyone in danger, tell them to call 112. If the data does not answer "
           "the question, say so. Be brief. Reply in "
           + {"en": "English", "hi": "Hindi", "mr": "Marathi"}[qlang] + ".")
    return await sarvam.chat([
        {"role": "system", "content": sys},
        {"role": "user", "content": f"Reports: {json.dumps(ctx, ensure_ascii=False)}\n\nQuestion: {question}"},
    ], max_tokens=600)


async def answer(question: str, lang: str = "auto") -> dict:
    question = (question or "").strip()[:500]
    qlang = i18n.norm(lang) or i18n.detect(question)
    q = question.lower()
    rows = public_rows()
    inc, hits = nlp.detect_incident(q)
    hit = hits > 0
    place = geo.find(question)
    place = place if place and place["conf"] >= 0.5 else None
    pname = place["name"] if place else None

    text, ids, localized = None, [], False

    if _has(q, HELP_W):
        text, localized = HELPLINES[qlang], True
    elif _has(q, SAFETY_W):
        kind = inc if hit else None
        if not kind and rows:
            kinds = [r["incident"] for r in rows]
            kind = max(set(kinds), key=kinds.count)
        kind = kind if kind in replies.TIPS else "other"
        tips = replies.TIPS[kind][qlang]
        head = replies.LABEL[qlang].get(kind, replies.LABEL[qlang]["other"])
        text = f"{head}: {tips} {replies.DISCLAIMER[qlang]} {HELPLINES[qlang]}"
        localized = True
    elif pname or hit:
        if _has(q, AREAS_W) and not pname:
            text, ids = _areas_answer(rows, inc, hit)
        else:
            text, ids = _status_answer(rows, inc, hit, pname, place)
    elif _has(q, VERIFY_W):
        text, ids = _verify_answer(rows)
    elif _has(q, AREAS_W):
        text, ids = _areas_answer(rows, inc, hit)
    elif _has(q, OVERVIEW_W):
        text, ids = _overview_answer(rows) if rows else (
            "No active citizen reports right now. That does not mean everywhere is safe. " + CAVEAT, [])

    if text is None and sarvam.enabled():
        try:
            out = await _llm(question, rows, qlang)
            if out:
                return {"answer": out, "report_ids": [], "lang": qlang, "source": "llm"}
        except Exception:
            pass

    if text is None:
        text = ("You can ask what is happening in your area (for example “Is there flooding near Kothrud?”), "
                "which areas are affected, what to do in an emergency, or which numbers to call.")

    if localized:
        return {"answer": text, "report_ids": ids, "lang": qlang, "source": "rules"}

    if qlang != "en" and sarvam.enabled() and len(text) <= 900:
        try:
            tr = await sarvam.translate(text, "en-IN", sarvam.LANG_CODE[qlang])
            if tr:
                return {"answer": tr, "answer_en": text, "report_ids": ids, "lang": qlang,
                        "source": "rules+translate"}
        except Exception:
            pass
    return {"answer": text, "report_ids": ids, "lang": "en", "source": "rules"}