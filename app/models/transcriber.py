from pathlib import Path
from typing import List, Dict

from faster_whisper import WhisperModel

from app.config import WHISPER_MODEL_SIZE
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize model once (lazy loading)
_whisper_model = None


def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        logger.info(f"Loading Whisper model: {WHISPER_MODEL_SIZE}")
        _whisper_model = WhisperModel(
            WHISPER_MODEL_SIZE,
            device="cpu",
            compute_type="int8"
        )
    return _whisper_model


def transcribe_audio(audio_path: Path) -> List[Dict]:
    """
    Transcribe audio file using faster-whisper.
    Returns list of segments with text, start, and end times.
    """
    model = get_whisper_model()
    logger.info(f"Transcribing audio: {audio_path}")

    segments, info = model.transcribe(str(audio_path), beam_size=5)

    result = []
    for segment in segments:
        result.append({
            "start": segment.start,
            "end": segment.end,
            "text": segment.text.strip(),
        })

    logger.info(f"Transcription complete: {len(result)} segments")
    return result
