"""Situation report (SITREP) generator in English, Hindi and Marathi.

Built from templates over the live data so it is instant, consistent and never invents facts.
"""
import time

from . import intel, nlp
from .replies import LABEL

L = {
    "en": {
        "title": "Situation Report (SITREP)",
        "headline": "{n} active reports, of which {c} critical and {h} high priority.",
        "none": "No active reports at this time.",
        "unver": "{u} report(s) are still unverified and need human review.",
        "hot": "Hotspots (multiple reports in one area)",
        "hot_line": "{loc}: {cnt} reports of {inc}",
        "res": "Resources likely needed",
        "prio": "Top priorities for human review",
        "inc": "Incidents by type",
        "ppl": "About {p} people reported affected.",
        "disc": "Generated automatically from unverified citizen reports. Not an official record. Verify before acting.",
        "unknown": "location unknown",
    },
    "hi": {
        "title": "स्थिति रिपोर्ट (SITREP)",
        "headline": "{n} सक्रिय रिपोर्ट, जिनमें {c} अत्यंत गंभीर और {h} उच्च प्राथमिकता वाली हैं।",
        "none": "इस समय कोई सक्रिय रिपोर्ट नहीं है।",
        "unver": "{u} रिपोर्ट अभी असत्यापित हैं और उन्हें मानवीय समीक्षा की ज़रूरत है।",
        "hot": "हॉटस्पॉट (एक इलाके से कई रिपोर्ट)",
        "hot_line": "{loc}: {inc} की {cnt} रिपोर्ट",
        "res": "संभावित आवश्यक संसाधन",
        "prio": "मानवीय समीक्षा के लिए शीर्ष प्राथमिकताएँ",
        "inc": "घटनाएँ (प्रकार के अनुसार)",
        "ppl": "लगभग {p} लोग प्रभावित बताए गए हैं।",
        "disc": "यह असत्यापित नागरिक रिपोर्टों से स्वचालित रूप से बनी है। यह आधिकारिक रिकॉर्ड नहीं है। कार्रवाई से पहले सत्यापित करें।",
        "unknown": "स्थान अज्ञात",
    },
    "mr": {
        "title": "परिस्थिती अहवाल (SITREP)",
        "headline": "{n} सक्रिय अहवाल, त्यापैकी {c} अतिगंभीर आणि {h} उच्च प्राधान्याचे.",
        "none": "सध्या कोणताही सक्रिय अहवाल नाही.",
        "unver": "{u} अहवाल अजून असत्यापित आहेत आणि त्यांना मानवी तपासणीची गरज आहे.",
        "hot": "हॉटस्पॉट (एकाच परिसरातून अनेक अहवाल)",
        "hot_line": "{loc}: {inc} चे {cnt} अहवाल",
        "res": "संभाव्य आवश्यक संसाधने",
        "prio": "मानवी तपासणीसाठी प्राधान्याचे अहवाल",
        "inc": "घटना (प्रकारानुसार)",
        "ppl": "सुमारे {p} लोक बाधित असल्याचे कळवले आहे.",
        "disc": "हा अहवाल असत्यापित नागरिक अहवालांवरून आपोआप तयार केला आहे. तो अधिकृत नोंद नाही. कृतीपूर्वी पडताळणी करा.",
        "unknown": "ठिकाण अज्ञात",
    },
}
LEVEL = {
    "en": {"critical": "Critical", "high": "High", "medium": "Medium", "low": "Low"},
    "hi": {"critical": "अत्यंत गंभीर", "high": "उच्च", "medium": "मध्यम", "low": "निम्न"},
    "mr": {"critical": "अतिगंभीर", "high": "उच्च", "medium": "मध्यम", "low": "कमी"},
}
RES = {
    "en": nlp.RES_NAMES,
    "hi": {"boats": "बचाव नौकाएँ", "rescue": "बचाव दल", "medical": "एम्बुलेंस / चिकित्सा", "fire": "दमकल",
           "shelter": "आश्रय", "food": "भोजन और पानी", "power": "बिजली बंद करना", "road": "सड़क साफ़ करना",
           "police": "पुलिस / यातायात"},
    "mr": {"boats": "बचाव बोटी", "rescue": "बचाव पथक", "medical": "रुग्णवाहिका / वैद्यकीय", "fire": "अग्निशमन दल",
           "shelter": "निवारा", "food": "अन्न आणि पाणी", "power": "वीजपुरवठा खंडित करणे", "road": "रस्ता मोकळा करणे",
           "police": "पोलीस / वाहतूक"},
}


def build(lang: str = "en") -> dict:
    lang = lang if lang in L else "en"
    t = L[lang]
    rows = intel.live_rows()
    rows.sort(key=lambda r: -r["score"])
    st = intel.stats()
    now = time.strftime("%d %b %Y, %I:%M %p")

    if not rows:
        text = f"{t['title']}\n{now}\n\n{t['none']}\n\n{t['disc']}"
        return {"title": t["title"], "generated": now, "headline": t["none"], "empty": True,
                "sections": [], "text": text, "speech": t["none"], "disclaimer": t["disc"], "lang": lang}

    headline = t["headline"].format(n=st["active"], c=st["critical"], h=st["high"])
    sections = []

    inc_items = [f"{LABEL[lang].get(i['id'], i['label'])}: {i['count']}" for i in st["by_incident"]]
    sections.append({"heading": t["inc"], "items": inc_items})

    if st["hotspots"]:
        sections.append({"heading": t["hot"], "items": [
            t["hot_line"].format(loc=h["location"], cnt=h["count"], inc=LABEL[lang].get(h["incident"], h["incident"]))
            for h in st["hotspots"][:5]]})

    if st["resources"]:
        sections.append({"heading": t["res"], "items": [
            f"{RES[lang].get(r['id'], r['name'])}: {r['count']}" for r in st["resources"]]})

    prio = []
    for r in rows[:6]:
        loc = r["location_name"] or t["unknown"]
        prio.append(f"#{r['id']} [{LEVEL[lang][r['level']]} · {r['score']}] "
                    f"{LABEL[lang].get(r['incident'], r['incident'])} — {loc}")
    sections.append({"heading": t["prio"], "items": prio})

    notes = [t["unver"].format(u=st["unverified"])] if st["unverified"] else []
    if st["people"]:
        notes.append(t["ppl"].format(p=st["people"]))

    lines = [t["title"], now, "", headline, ""]
    for s in sections:
        lines.append(s["heading"].upper() if lang == "en" else s["heading"])
        lines.extend(f"  - {i}" for i in s["items"])
        lines.append("")
    lines.extend(notes)
    lines.extend(["", t["disc"]])

    top = rows[0]
    speech = headline + " " + (t["hot_line"].format(
        loc=st["hotspots"][0]["location"], cnt=st["hotspots"][0]["count"],
        inc=LABEL[lang].get(st["hotspots"][0]["incident"], "")) + "." if st["hotspots"] else "")
    speech += " " + (t["unver"].format(u=st["unverified"]) if st["unverified"] else "")

    return {"title": t["title"], "generated": now, "headline": headline, "empty": False,
            "sections": sections, "notes": notes, "text": "\n".join(lines), "speech": speech.strip(),
            "disclaimer": t["disc"], "lang": lang, "top_id": top["id"]}
