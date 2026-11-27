"""Ingestion pipeline: text/voice -> language -> (translation) -> extraction -> storage -> rescoring."""
import time

from . import db, i18n, intel, nlp, replies, sarvam


async def build_row(text: str, lang: str = "auto", source: str = "text", reporter: str = "",
                    lat=None, lng=None, created_at=None, translate: bool = True, stt_lang=None) -> dict:
    detected = i18n.norm(lang) or i18n.norm(stt_lang or "") or i18n.detect(text)

    english = ""
    if translate and detected != "en" and sarvam.enabled():
        try:
            english = await sarvam.translate(text, sarvam.LANG_CODE[detected], "en-IN")
        except Exception:
            english = ""

    a = nlp.analyze(text, english, gps=(lat, lng) if lat is not None and lng is not None else None)
    row = {
        **a,
        "created_at": created_at or time.time(),
        "source": source,
        "lang": detected,
        "reporter": reporter or "",
        "raw_text": text.strip(),
        "english_text": english,
        "status": "new",
    }
    row["reply_text"] = replies.build_reply(row, detected)
    row["reply_lang"] = detected
    return row


async def ingest(**kw) -> int:
    row = await build_row(**kw)
    rid = db.insert(row)
    intel.rescore()
    return rid


async def add_followup(rid: int, extra: str, lang: str = "auto", lat=None, lng=None) -> int:
    old = db.get(rid)
    merged = (old["raw_text"] + "\n" + extra.strip()).strip()
    had_gps = old["location_name"] == "Shared GPS location"
    use_lat = lat if lat is not None else (old["lat"] if had_gps else None)
    use_lng = lng if lng is not None else (old["lng"] if had_gps else None)
    row = await build_row(
        merged, lang=lang if i18n.norm(lang) else old["lang"], source=old["source"], reporter=old["reporter"],
        lat=use_lat, lng=use_lng, created_at=old["created_at"])
    row["status"] = old["status"]
    db.update(rid, row)
    intel.rescore()
    return rid