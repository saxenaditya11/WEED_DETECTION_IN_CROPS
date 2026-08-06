"""
Weed Detection — simple video app.
Upload or pick a sample video; get back the same video with red boxes on weeds.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from detector import WeedDetector, OUTPUT_DIR

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
SAMPLES_DIR = BASE_DIR / "weeds_test" / "videotest"

app = FastAPI(title="Weed Detection", version="2.0")
detector = WeedDetector()


@app.get("/api/videos")
def list_videos():
    """Sample test videos shipped with the project."""
    samples = []
    if SAMPLES_DIR.exists():
        for path in sorted(SAMPLES_DIR.iterdir()):
            if path.suffix.lower() in {".mov", ".mp4", ".avi", ".mkv"}:
                samples.append({
                    "id": path.stem,
                    "name": path.name,
                    "url": f"/samples/{path.name}",
                })
    return {"samples": samples}


@app.post("/api/process")
async def process_video(
    sample: str | None = Form(None),
    video: UploadFile | None = File(None),
    conf: float = Form(0.25),
):
    """Process a sample video or an uploaded file."""
    tmp_path = None
    try:
        if sample:
            src = SAMPLES_DIR / sample
            if not src.exists():
                matches = list(SAMPLES_DIR.glob(f"{sample}.*"))
                src = matches[0] if matches else src
            if not src.exists():
                return JSONResponse(status_code=404, content={"error": f"Sample not found: {sample}"})
            video_path = str(src)
        elif video and video.filename:
            suffix = Path(video.filename).suffix or ".mp4"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                shutil.copyfileobj(video.file, tmp)
                tmp_path = tmp.name
            video_path = tmp_path
        else:
            return JSONResponse(status_code=400, content={"error": "Pick a sample video or upload a file."})

        result = detector.process_video(video_path, conf=conf)
        return result
    except Exception as exc:
        return JSONResponse(status_code=400, content={"error": str(exc)})
    finally:
        if tmp_path:
            Path(tmp_path).unlink(missing_ok=True)


# Sample videos for the dropdown
if SAMPLES_DIR.exists():
    app.mount("/samples", StaticFiles(directory=str(SAMPLES_DIR)), name="samples")

# Processed output videos
app.mount("/output", StaticFiles(directory=str(OUTPUT_DIR)), name="output")

# Frontend
app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
