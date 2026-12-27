import os
import time
import edge_tts
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

app = FastAPI(title="Snoop Recap Studio - Microsoft Edge TTS API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

_VOICES_CACHE = {"ts": 0.0, "data": []}
CACHE_TTL_SEC = 3600


class TTSRequest(BaseModel):
    text: str
    voice: str = "my-MM-ThihaNeural"
    rate: str = "+0%"
    pitch: str = "+0Hz"


@app.get("/")
async def health():
    return {
        "status": "ok",
        "service": "Snoop Recap Studio Edge TTS Backend",
        "endpoints": ["/api/voices", "/api/tts"],
    }


@app.get("/api/voices")
async def list_voices():
    now = time.time()
    if _VOICES_CACHE["data"] and (now - _VOICES_CACHE["ts"]) < CACHE_TTL_SEC:
        return {"voices": _VOICES_CACHE["data"], "count": len(_VOICES_CACHE["data"])}

    try:
        raw = await edge_tts.list_voices()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to load Microsoft voices: {e}")

    voices = []
    for v in raw:
        short = v.get("ShortName", "")
        locale = v.get("Locale", "")
        gender = v.get("Gender", "")
        friendly = v.get("FriendlyName", short)
        voices.append({
            "name": short,
            "locale": locale,
            "gender": gender,
            "friendlyName": friendly,
        })

    # Pin Burmese Thiha & Nilar right at the top, then sort by locale & name
    def sort_key(item):
        n = item["name"]
        if n == "my-MM-ThihaNeural":
            return (0, n)
        if n == "my-MM-NilarNeural":
            return (1, n)
        if item["locale"].startswith("my-"):
            return (2, n)
        if "Multilingual" in n:
            return (3, n)
        return (4, item["locale"], n)

    voices.sort(key=sort_key)
    _VOICES_CACHE["data"] = voices
    _VOICES_CACHE["ts"] = now
    return {"voices": voices, "count": len(voices)}


@app.post("/api/tts")
async def synthesize_tts(req: TTSRequest):
    text = (req.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is required.")
    voice = (req.voice or "my-MM-ThihaNeural").strip()
    rate = (req.rate or "+0%").strip()
    pitch = (req.pitch or "+0Hz").strip()

    try:
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
        audio_bytes = bytearray()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes.extend(chunk["data"])
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Edge TTS synthesis failed: {e}")

    if not audio_bytes:
        raise HTTPException(status_code=502, detail="No audio returned from Edge TTS.")

    return Response(content=bytes(audio_bytes), media_type="audio/mpeg")
