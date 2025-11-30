from pathlib import Path
from typing import Optional, List, Tuple

from app.models.stt import STTModel
from app.models.summarizer import SummarizationModel
from app.models.diarization import diarize_speakers
from app.services.downloader import download_audio_from_youtube
from app.services.chunking import chunk_text_by_words
from app.utils.logger import get_logger
from app.schemas import SpeakerSegment

logger = get_logger(__name__)


class SummarizationPipeline:
    def __init__(self):
        self.stt_model = STTModel()
        self.summarizer = SummarizationModel()

    def _align_diarization_and_text(
        self,
        diar_segments: List[dict],
        stt_segments: List[dict],
    ) -> List[SpeakerSegment]:
        """
        Very naive mapping: assign STT segments to the diarization segment
        that overlaps the most in time.
        """
        result: List[SpeakerSegment] = []

        for stt_seg in stt_segments:
            s_start = stt_seg["start"]
            s_end = stt_seg["end"]
            s_text = stt_seg["text"]

            best_speaker = "UNKNOWN"
            best_overlap = 0.0

            for diar_seg in diar_segments:
                d_start = diar_seg["start"]
                d_end = diar_seg["end"]

                overlap = max(0.0, min(s_end, d_end) - max(s_start, d_start))
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_speaker = diar_seg["speaker"]

            result.append(
                SpeakerSegment(
                    speaker=best_speaker,
                    start=s_start,
                    end=s_end,
                    text=s_text,
                )
            )

        return result

    def run(
        self,
        youtube_url: str,
        enable_diarization: bool = False,
    ) -> Tuple[str, str, int, Optional[List[SpeakerSegment]]]:
        """
        Main pipeline:
        1. Download audio
        2. Transcribe
        3. (Optional) Diarize
        4. Chunk transcript
        5. Summarize
        """
        audio_path: Path = download_audio_from_youtube(youtube_url)

        transcript, stt_segments = self.stt_model.transcribe(audio_path)

        diarized_segments: Optional[List[SpeakerSegment]] = None
        if enable_diarization:
            diar_raw = diarize_speakers(audio_path)
            if diar_raw is not None:
                diarized_segments = self._align_diarization_and_text(
                    diar_segments=diar_raw,
                    stt_segments=stt_segments,
                )

        chunks = chunk_text_by_words(transcript, max_words=800)
        summary = self.summarizer.summarize_long_text(chunks)

        return summary, transcript, len(chunks), diarized_segments
