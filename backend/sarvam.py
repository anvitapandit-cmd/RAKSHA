"""Thin async client for the Sarvam AI APIs used by Raksha.

Speech-to-text (Saarika), translation (Mayura), text-to-speech (Bulbul) and chat (Sarvam-M).
Model names are configurable through environment variables because Sarvam updates them.
Every function raises on failure; callers decide how to degrade gracefully.
"""
import os
import re

import httpx
from dotenv import load_dotenv

load_dotenv()

KEY = os.getenv("SARVAM_API_KEY", "").strip()
BASE = "https://api.sarvam.ai"
STT_MODEL = os.getenv("SARVAM_STT_MODEL", "saarika:v2.5")
TTS_MODEL = os.getenv("SARVAM_TTS_MODEL", "bulbul:v2")
TTS_SPEAKER = os.getenv("SARVAM_TTS_SPEAKER", "anushka")
TRANSLATE_MODEL = os.getenv("SARVAM_TRANSLATE_MODEL", "mayura:v1")
CHAT_MODEL = os.getenv("SARVAM_CHAT_MODEL", "sarvam-m")

LANG_CODE = {"en": "en-IN", "hi": "hi-IN", "mr": "mr-IN"}


def enabled() -> bool:
    return bool(KEY)


def _headers() -> dict:
    return {"api-subscription-key": KEY}


async def stt(audio: bytes, filename: str = "report.wav", content_type: str = "audio/wav",
              language_code: str = "unknown"):
    """Speech to text. Returns (transcript, language_code)."""
    async with httpx.AsyncClient(timeout=90) as c:
        r = await c.post(
            f"{BASE}/speech-to-text",
            headers=_headers(),
            files={"file": (filename, audio, content_type)},
            data={"model": STT_MODEL, "language_code": language_code},
        )
    r.raise_for_status()
    j = r.json()
    return (j.get("transcript") or "").strip(), j.get("language_code")


async def translate(text: str, source: str, target: str) -> str:
    """Translate text. source/target are codes like 'mr-IN', 'en-IN' (source may be 'auto')."""
    payload = {
        "input": text[:900],
        "source_language_code": source,
        "target_language_code": target,
        "model": TRANSLATE_MODEL,
        "mode": "formal",
    }
    async with httpx.AsyncClient(timeout=45) as c:
        r = await c.post(f"{BASE}/translate", headers={**_headers(), "Content-Type": "application/json"}, json=payload)
    r.raise_for_status()
    return (r.json().get("translated_text") or "").strip()


async def tts(text: str, language_code: str = "en-IN") -> str:
    """Text to speech. Returns base64-encoded WAV audio."""
    payload = {
        "text": text[:480],
        "target_language_code": language_code,
        "speaker": TTS_SPEAKER,
        "model": TTS_MODEL,
        "pace": 1.0,
    }
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(f"{BASE}/text-to-speech", headers={**_headers(), "Content-Type": "application/json"}, json=payload)
    r.raise_for_status()
    audios = r.json().get("audios") or []
    if not audios:
        raise RuntimeError("Sarvam TTS returned no audio")
    return audios[0]


async def chat(messages: list, temperature: float = 0.2, max_tokens: int = 500) -> str:
    """Chat completion with Sarvam-M. Strips any <think> block from the output."""
    payload = {"model": CHAT_MODEL, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    headers = {**_headers(), "Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(f"{BASE}/v1/chat/completions", headers=headers, json=payload)
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"] or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    return text.strip()
