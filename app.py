import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import yt_dlp

app = FastAPI()

class ReqBody(BaseModel):
    url: str
    format: str = "mp4"
    quality: str = "720"

@app.get("/")
def home():
    return {"status": "RIXMI YT API Running"}

@app.post("/api/dl")
def download_info(body: ReqBody):
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    if os.path.exists("cookies.txt"):
        ydl_opts["cookiefile"] = "cookies.txt"

    if body.format == "mp3":
        ydl_opts["format"] = "bestaudio/best"
    else:
        q = int(body.quality) if body.quality.isdigit() else 720
        ydl_opts["format"] = f"best[ext=mp4][height<={q}]/best[ext=mp4]/best"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(body.url, download=False)
            direct_url = info.get("url")
            if not direct_url and info.get("entries"):
                direct_url = info["entries"][0].get("url")
            if not direct_url:
                raise HTTPException(status_code=502, detail="Stream tidak ditemukan")
            return {"url": direct_url, "title": info.get("title", "video")}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
