
import os, uuid, shutil, subprocess
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from faster_whisper import WhisperModel

ROOT = Path(__file__).parent
UPLOADS = ROOT / "uploads"
OUTPUTS = ROOT / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

app = FastAPI(title="AI SRT Maker")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
model = None

def get_model():
    global model
    if model is None:
        model = WhisperModel(os.getenv("WHISPER_MODEL", "small"), device="cpu", compute_type="int8")
    return model

def stamp(seconds):
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...), language: str = "bn"):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".mp3", ".wav", ".m4a", ".mp4", ".webm", ".ogg", ".mpeg", ".mpga"}:
        raise HTTPException(400, "MP3, WAV, M4A বা MP4 ফাইল দিন।")
    job = uuid.uuid4().hex
    src = UPLOADS / f"{job}{suffix}"
    with src.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        segments, info = get_model().transcribe(str(src), language=None if language == "auto" else language,
                                                word_timestamps=True, vad_filter=True)
        result = []
        for seg in segments:
            words = getattr(seg, "words", None) or []
            if words:
                # ছোট ছোট বাক্যাংশে ভাগ করে টাইমিং আরও কাছাকাছি রাখা
                chunk = []
                for w in words:
                    chunk.append(w)
                    if len(chunk) >= 7 or w.word.strip().endswith((".", "?", "!", "।", ",")):
                        result.append((chunk[0].start, chunk[-1].end, "".join(x.word for x in chunk).strip()))
                        chunk = []
                if chunk:
                    result.append((chunk[0].start, chunk[-1].end, "".join(x.word for x in chunk).strip()))
            else:
                result.append((seg.start, seg.end, seg.text.strip()))
        srt = "\n\n".join(
            f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}" for i, (a,b,t) in enumerate(result, 1) if t
        )
        out = OUTPUTS / f"{job}.srt"
        out.write_text(srt, encoding="utf-8")
        return {"job_id": job, "language": getattr(info, "language", language), "segments": [
            {"start": stamp(a), "end": stamp(b), "text": t} for a,b,t in result if t
        ], "download": f"/download/{job}"}
    except Exception as e:
        raise HTTPException(500, f"ট্রান্সক্রিপশন করা যায়নি: {e}")
    finally:
        try: src.unlink()
        except: pass

@app.get("/download/{job}")
def download(job: str):
    path = OUTPUTS / f"{job}.srt"
    if not path.exists():
        raise HTTPException(404, "SRT ফাইল পাওয়া যায়নি।")
    return FileResponse(path, media_type="application/x-subrip", filename="subtitles.srt")
