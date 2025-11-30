from pathlib import Path
from typing import List, Optional

import os
import soundfile as sf

from app.utils.logger import get_logger

logger = get_logger(__name__)

def diarize_speakers(audio_path: Path) -> Optional[List[dict]]:
    """
    Heuristic diarization (no external models):
    - Splits the audio duration into fixed-size slices (default: 8s)
    - Alternates speakers between SPEAKER_00 and SPEAKER_01
    Returns list of segments:
      [{"speaker": "SPEAKER_00", "start": 0.0, "end": 8.0}, ...]
    """
    # Read audio duration
    try:
        info = sf.info(str(audio_path))
        sr = info.samplerate or 0
        duration = (info.frames / sr) if sr else 0.0
    except Exception as e:
        logger.warning(f"Could not read audio info: {e}")
        return None

    if duration <= 0:
        logger.warning("Audio duration unknown or zero; skipping diarization.")
        return None

    # Segment length (seconds), configurable via env
    try:
        seg_len = float(os.getenv("HEURISTIC_SEGMENT_SECONDS", "8"))
    except Exception:
        seg_len = 8.0
    if seg_len <= 0:
        seg_len = 8.0

    segments: List[dict] = []
    t = 0.0
    idx = 0
    while t < duration:
        end = min(t + seg_len, duration)
        speaker = "SPEAKER_00" if idx % 2 == 0 else "SPEAKER_01"
        segments.append({"speaker": speaker, "start": float(t), "end": float(end)})
        idx += 1
        t = end

    logger.info(f"Heuristic diarization produced {len(segments)} segments.")
    return segments
