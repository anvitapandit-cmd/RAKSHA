"""Control-room assistant. Answers questions about the live reports.

Rule-based intents answer instantly from the data (no hallucination possible). Anything it
cannot match goes to Sarvam-M with the current reports as context, if an API key is set.
The assistant can only read and summarise; it cannot dispatch or change anything.
"""
import json

from . import db, geo, i18n, intel, nlp, sarvam

LV = {"critical": "CRITICAL", "high": "HIGH", "medium": "MEDIUM", "low": "LOW"}


def _has(q, words):
    return any(w in q for w in words)


def _line(r):
    loc = r["location_name"] or "location unknown"
    extra = f", cluster of {r['cluster_size']}" if (r["cluster_size"] or 1) > 1 else ""
    flag = " · incomplete" if r["missing"] else ""
    return f"• #{r['id']} [{LV[r['level']]} {r['score']}] {nlp.LABELS[r['incident']]} — {loc}{extra}{flag}"


async def answer(question: str, lang: str = "auto") -> dict:
    qlang = i18n.norm(lang) or i18n.detect(question)
    q = (question or "").lower()
    rows = intel.live_rows()
    rows.sort(key=lambda r: -r["score"])
    st = intel.stats()

    inc, hits = nlp.detect_incident(q)
    place = geo.find(question)
    place_name = place["name"] if place and place["conf"] >= 0.5 else None

    scope = rows
    scope_desc = []
    if hits:
        scope = [r for r in scope if r["incident"] == inc]
        scope_desc.append(nlp.LABELS[inc].lower())
    if place_name:
        scope = [r for r in scope if r["location_name"] == place_name]
        scope_desc.append(f"in {place_name}")
    scope_txt = " ".join(scope_desc) or "all active"

    text, ids = None, []

    if not rows:
        text = "There are no active reports right now. Load the demo data or submit a report first."
    elif _has(q, ["urgent", "immediate", "review", "priorit", "critical", "most serious", "worst",
                  "तातडी", "गंभीर", "प्राथमिक", "प्राधान्य"]):
        top = [r for r in scope if r["level"] in ("critical", "high")][:6] or scope[:5]
        ids = [r["id"] for r in top]
        text = (f"Reports ({scope_txt}) that need human review first:\n" + "\n".join(_line(r) for r in top)
                if top else f"No critical or high priority reports ({scope_txt}).")
    elif _has(q, ["verify", "verification", "unverified", "pending", "सत्यापित", "पडताळणी"]):
        pend = [r for r in scope if r["status"] == "new"]
        ids = [r["id"] for r in pend[:8]]
        text = (f"{len(pend)} report(s) ({scope_txt}) are awaiting verification:\n"
                + "\n".join(_line(r) for r in pend[:8])) if pend else "Everything in scope has been reviewed."
    elif _has(q, ["resource", "boat", "ambulance", "need", "equipment", "संसाधन", "बोट", "साधन"]):
        counts = {}
        for r in scope:
            for x in r["resources"]:
                counts[x] = counts.get(x, 0) + 1
        if counts:
            lines = [f"• {nlp.RES_NAMES[k]}: needed in {v} report(s)"
                     for k, v in sorted(counts.items(), key=lambda kv: -kv[1])]
            text = f"Resources likely needed ({scope_txt}):\n" + "\n".join(lines)
        else:
            text = f"No specific resource needs detected ({scope_txt})."
    elif _has(q, ["hotspot", "cluster", "where", "which area", "areas", "duplicate", "multiple", "कुठे", "कहाँ", "परिसर"]):
        hs = [h for h in st["hotspots"] if (not hits or h["incident"] == inc)]
        if hs:
            text = "Areas with multiple corroborating reports:\n" + "\n".join(
                f"• {h['location']}: {h['count']} reports of {h['incident_label'].lower()} (highest score {h['max_score']})"
                for h in hs[:6])
            ids = [i for h in hs[:3] for i in h["ids"]]
        else:
            text = "No area has multiple corroborating reports yet."
    elif _has(q, ["how many", "count", "total", "number of", "किती", "कितने"]):
        text = (f"{len(scope)} active report(s) ({scope_txt}). Overall: {st['critical']} critical, "
                f"{st['high']} high, {st['unverified']} unverified, about {st['people']} people reported affected.")
        ids = [r["id"] for r in scope[:8]]
    elif _has(q, ["summar", "overview", "situation", "status", "sitrep", "update", "सारांश", "स्थिती", "परिस्थिती",
                  "स्थिति"]) or hits or place_name:
        if not scope:
            text = f"No active reports match ({scope_txt})."
        else:
            crit = sum(1 for r in scope if r["level"] == "critical")
            unv = sum(1 for r in scope if r["status"] == "new")
            locs = sorted({r["location_name"] for r in scope if r["location_name"]})
            ppl = sum((r["people"] or 0) for r in scope)
            text = (f"{len(scope)} active report(s) ({scope_txt}) across {len(locs)} location(s)"
                    f"{': ' + ', '.join(locs[:6]) if locs else ''}. {crit} critical, {unv} awaiting verification"
                    f"{f', about {ppl} people reported affected' if ppl else ''}.\n"
                    + "\n".join(_line(r) for r in scope[:5]))
            ids = [r["id"] for r in scope[:8]]

    if text is None and sarvam.enabled():
        ctx = [{"id": r["id"], "incident": r["incident"], "location": r["location_name"], "level": r["level"],
                "score": r["score"], "status": r["status"], "people": r["people"], "summary": r["summary"]}
               for r in rows[:30]]
        sys = ("You help an emergency control room read incoming citizen reports. Answer ONLY from the JSON reports "
               "provided. Reports are unverified. You cannot dispatch anyone or make life-critical decisions. If the "
               "data does not answer the question, say so. Be concise. Reply in "
               + {"en": "English", "hi": "Hindi", "mr": "Marathi"}[qlang] + ".")
        try:
            text = await sarvam.chat([
                {"role": "system", "content": sys},
                {"role": "user", "content": f"Reports: {json.dumps(ctx, ensure_ascii=False)}\n\nQuestion: {question}"},
            ])
            qlang_done = True
        except Exception:
            text = None
        else:
            return {"answer": text or "I could not form an answer.", "report_ids": [], "lang": qlang, "source": "llm"}

    if text is None:
        text = ("I can summarise reports, list what needs urgent review, show hotspots and resource needs, or count "
                "reports by area or incident. Try: 'Which reports need immediate review?'")

    # Translate rule-based English answers if the question was in Hindi/Marathi
    if qlang != "en" and sarvam.enabled() and len(text) <= 900:
        try:
            tr = await sarvam.translate(text, "en-IN", sarvam.LANG_CODE[qlang])
            if tr:
                return {"answer": tr, "answer_en": text, "report_ids": ids, "lang": qlang, "source": "rules+translate"}
        except Exception:
            pass
    return {"answer": text, "report_ids": ids, "lang": qlang, "source": "rules"}
