from pathlib import Path
from typing import List, Tuple

from faster_whisper import WhisperModel

from app.config import WHISPER_MODEL_SIZE
from app.utils.logger import get_logger

logger = get_logger(__name__)


class STTModel:
    def __init__(self):
        logger.info(f"Loading Whisper model: {WHISPER_MODEL_SIZE}")
        # Uses CPU with int8 quantization by default – good balance of speed and accuracy
        self.model = WhisperModel(
            WHISPER_MODEL_SIZE,
            device="cpu",
            compute_type="int8"
        )

    def transcribe(self, audio_path: Path) -> Tuple[str, List[dict]]:
        """
        Transcribes the given audio file and returns:
        - full transcript string
        - list of segment dicts: {start, end, text}
        """
        logger.info(f"Transcribing audio: {audio_path}")
        segments, info = self.model.transcribe(str(audio_path))

        texts = []
        segment_list = []

        for seg in segments:
            seg_text = seg.text.strip()
            texts.append(seg_text)
            segment_list.append(
                {
                    "start": float(seg.start),
                    "end": float(seg.end),
                    "text": seg_text,
                }
            )

        full_transcript = " ".join(texts)
        logger.info(f"Transcription done. Length: {len(full_transcript)} chars")
        return full_transcript, segment_list
