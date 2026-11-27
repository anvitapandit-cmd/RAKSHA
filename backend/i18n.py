"""Tiny language helpers: script-based language detection for English / Hindi / Marathi."""

LANGS = ("en", "hi", "mr")

_MR = [" आहे", " आहेत", " नाही", " झाले", " झाली", " आम्ही", " मला", " तुम्ही", " आला", " आली",
       "पडले", "शिरले", "अडकले", " हवी", " हवे", "साचले", "वाचवा", " मदत हवी"]
_HI = [" है", " हैं", " नहीं", " में", " को ", " हम", " मैं", " रहा", " रही", " गया", " गई", " चाहिए",
       " कृपया", " पर "]


def detect(text: str) -> str:
    """Return 'en', 'hi' or 'mr'. Devanagari text is split into Hindi/Marathi by common function words."""
    text = text or ""
    dev = sum(1 for c in text if "\u0900" <= c <= "\u097f")
    if dev < max(3, int(len(text) * 0.2)):
        return "en"
    padded = " " + text + " "
    mr = sum(padded.count(w) for w in _MR)
    hi = sum(padded.count(w) for w in _HI)
    return "mr" if mr > hi else "hi"


def norm(lang: str) -> str:
    lang = (lang or "").lower()[:2]
    return lang if lang in LANGS else ""
