from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Dict

class SummarizeRequest(BaseModel):
    youtube_url: HttpUrl
    enable_diarization: bool = False

class SpeakerSegment(BaseModel):
    speaker: str
    start: float
    end: float
    text: str

class SummarizeResponse(BaseModel):
    summary: str
    transcript: str
    chunks_used: int
    diarized_segments: Optional[List[SpeakerSegment]] = None
    meta: Dict[str, str]
