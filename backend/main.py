"""Raksha: Disaster Intelligence & Response Assistant. FastAPI entry point.

Run from the project root:  uvicorn backend.main:app --reload --port 8000
"""
import os
import time
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import assistant, db, i18n, intel, pipeline, public, replies, sarvam, sitrep
from .seed import SEED

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT = os.path.join(ROOT, "frontend")
STATUSES = ("new", "verified", "false_alarm", "resolved")

app = FastAPI(title="Raksha", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def view(rid: int) -> dict:
    r = db.get(rid)
    if not r:
        raise HTTPException(404, "Report not found")
    r = intel.public(r)
    r["followup_question"] = replies.followup_question(r, r.get("lang") or "en")
    return r


@app.get("/api/health")
def health():
    return {"ok": True, "sarvam": sarvam.enabled(), "reports": len(db.all()),
            "models": {"stt": sarvam.STT_MODEL, "tts": sarvam.TTS_MODEL, "translate": sarvam.TRANSLATE_MODEL,
                       "chat": sarvam.CHAT_MODEL}}


@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...), lang: str = Form("auto")):
    if not sarvam.enabled():
        raise HTTPException(400, "Voice needs SARVAM_API_KEY in .env. Type your message instead.")
    data = await audio.read()
    try:
        text, code = await sarvam.stt(data, audio.filename or "audio.wav", audio.content_type or "audio/wav",
                                      sarvam.LANG_CODE.get(i18n.norm(lang), "unknown"))
    except Exception as e:
        raise HTTPException(502, f"Speech recognition failed: {e}")
    return {"transcript": text, "language": i18n.norm(code or "") or i18n.detect(text)}


@app.post("/api/reports")
async def create_report(
    text: str = Form(""),
    lang: str = Form("auto"),
    reporter: str = Form(""),
    lat: Optional[float] = Form(None),
    lng: Optional[float] = Form(None),
    audio: Optional[UploadFile] = File(None),
):
    source, stt_lang = "text", None
    if audio is not None and audio.filename:
        if not sarvam.enabled():
            raise HTTPException(400, "Voice reports need SARVAM_API_KEY in .env. Type your report instead.")
        data = await audio.read()
        try:
            heard, code = await sarvam.stt(data, audio.filename, audio.content_type or "audio/wav",
                                           sarvam.LANG_CODE.get(i18n.norm(lang), "unknown"))
        except Exception as e:
            raise HTTPException(502, f"Speech recognition failed: {e}")
        text = (text + " " + heard).strip()
        source, stt_lang = "voice", code
    if not text.strip():
        raise HTTPException(400, "Please type or record your report.")
    rid = await pipeline.ingest(text=text, lang=lang, source=source, reporter=reporter, lat=lat, lng=lng,
                                stt_lang=stt_lang)
    return view(rid)


class FollowUp(BaseModel):
    text: str
    lang: str = "auto"
    lat: Optional[float] = None
    lng: Optional[float] = None


@app.post("/api/reports/{rid}/followup")
async def followup(rid: int, body: FollowUp):
    if not db.get(rid):
        raise HTTPException(404, "Report not found")
    if not body.text.strip():
        raise HTTPException(400, "Empty answer")
    await pipeline.add_followup(rid, body.text, body.lang, body.lat, body.lng)
    return view(rid)


@app.get("/api/reports")
def list_reports(level: str = "", incident: str = "", status: str = "", include_closed: bool = False):
    out = []
    for r in db.all():
        if not include_closed and r["status"] in intel.INACTIVE and not status:
            continue
        if level and r["level"] != level:
            continue
        if incident and r["incident"] != incident:
            continue
        if status and r["status"] != status:
            continue
        out.append(intel.public(r))
    out.sort(key=lambda r: (-r["score"], -r["created_at"]))
    return out


@app.get("/api/reports/{rid}")
def get_report(rid: int):
    return view(rid)


class StatusBody(BaseModel):
    status: str


@app.patch("/api/reports/{rid}/status")
def set_status(rid: int, body: StatusBody):
    if body.status not in STATUSES:
        raise HTTPException(400, f"Status must be one of {STATUSES}")
    if not db.get(rid):
        raise HTTPException(404, "Report not found")
    db.update(rid, {"status": body.status})
    intel.rescore()
    return view(rid)


@app.get("/api/stats")
def get_stats():
    return intel.stats()


@app.get("/api/sitrep")
def get_sitrep(lang: str = "en"):
    return sitrep.build(i18n.norm(lang) or "en")


class AskBody(BaseModel):
    question: str
    lang: str = "auto"


@app.post("/api/assistant")
async def ask(body: AskBody):
    if not body.question.strip():
        raise HTTPException(400, "Ask something")
    return await assistant.answer(body.question, body.lang)


class TTSBody(BaseModel):
    text: str
    lang: str = "en"


@app.post("/api/tts")
async def speak(body: TTSBody):
    lang = i18n.norm(body.lang) or "en"
    if not sarvam.enabled():
        return {"audio": None, "reason": "no_key"}
    try:
        audio = await sarvam.tts(replies.trim_for_speech(body.text), sarvam.LANG_CODE[lang])
    except Exception as e:
        return {"audio": None, "reason": f"tts_failed: {str(e)[:120]}"}
    return {"audio": audio, "mime": "audio/wav"}


# ---------------- public view (read-only, anonymised) ----------------
@app.get("/api/public")
def public_snapshot():
    return public.snapshot()


class PublicAskBody(BaseModel):
    question: str
    lang: str = "auto"


@app.post("/api/public/ask")
async def public_ask(body: PublicAskBody):
    if not body.question.strip():
        raise HTTPException(400, "Ask something")
    return await public.answer(body.question, body.lang)


@app.post("/api/seed")
async def seed():
    db.clear()
    now = time.time()
    for mins, lang, text in SEED:
        await pipeline.ingest(text=text, lang=lang, source="text", created_at=now - mins * 60, translate=False)
    return {"loaded": len(SEED)}


@app.post("/api/reset")
def reset():
    db.clear()
    return {"ok": True}


app.mount("/static", StaticFiles(directory=FRONT), name="static")
# Serve the UI at the site root last so /api/* routes win. index.html, styles.css and app.js live here.
app.mount("/", StaticFiles(directory=FRONT, html=True), name="site")
