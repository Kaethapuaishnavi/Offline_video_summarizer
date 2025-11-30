from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from pydantic import BaseModel, HttpUrl
from typing import Optional, List

from app.services.downloader import download_audio_from_youtube
from app.models.transcriber import transcribe_audio
from app.models.summarizer import summarize_text
from app.models.diarization import diarize_speakers
from app.utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(title="Offline YouTube Video Summarizer")

templates = Jinja2Templates(directory="app/templates")


class SummarizeRequest(BaseModel):
    youtube_url: HttpUrl
    enable_diarization: bool = False


class TranscriptSegment(BaseModel):
    speaker: str
    start: float
    end: float
    text: str


class SummarizeResponse(BaseModel):
    summary: str
    transcript: str
    transcript_with_speakers: Optional[List[TranscriptSegment]] = None


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serve the main HTML page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize_video(request: SummarizeRequest):
    """
    Main endpoint: download, transcribe, optionally diarize, and summarize
    """
    try:
        logger.info(f"Received request for URL: {request.youtube_url}")

        # 1. Download audio
        audio_path = download_audio_from_youtube(str(request.youtube_url))

        # 2. Transcribe
        transcript_segments = transcribe_audio(audio_path)
        full_transcript = " ".join([seg["text"] for seg in transcript_segments])

        # 3. Optional diarization
        transcript_with_speakers = None
        if request.enable_diarization:
            speaker_segments = diarize_speakers(audio_path)
            if speaker_segments:
                # Align transcript segments with speaker segments
                transcript_with_speakers = align_transcript_with_speakers(
                    transcript_segments, speaker_segments
                )

        # 4. Summarize
        summary = summarize_text(full_transcript)

        # Cleanup (optional)
        # audio_path.unlink()

        return SummarizeResponse(
            summary=summary,
            transcript=full_transcript,
            transcript_with_speakers=transcript_with_speakers,
        )

    except Exception as e:
        logger.exception("Error processing request")
        raise HTTPException(status_code=500, detail=str(e))


def align_transcript_with_speakers(transcript_segments, speaker_segments):
    """
    Align Whisper transcript segments with pyannote speaker segments
    using overlap-based matching
    """
    result = []
    for t_seg in transcript_segments:
        t_start = t_seg["start"]
        t_end = t_seg["end"]
        best_speaker = "UNKNOWN"
        max_overlap = 0.0

        for s_seg in speaker_segments:
            s_start = s_seg["start"]
            s_end = s_seg["end"]
            overlap_start = max(t_start, s_start)
            overlap_end = min(t_end, s_end)
            overlap = max(0.0, overlap_end - overlap_start)

            if overlap > max_overlap:
                max_overlap = overlap
                best_speaker = s_seg["speaker"]

        result.append(
            TranscriptSegment(
                speaker=best_speaker,
                start=t_start,
                end=t_end,
                text=t_seg["text"],
            )
        )

    return result


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}
