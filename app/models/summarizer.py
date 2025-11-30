from typing import List

from transformers import pipeline

from app.config import SUMMARIZATION_MODEL_NAME
from app.utils.logger import get_logger

logger = get_logger(__name__)

# Initialize model once (lazy loading)
_summarizer = None


def get_summarizer():
    global _summarizer
    if _summarizer is None:
        logger.info(f"Loading summarization model: {SUMMARIZATION_MODEL_NAME}")
        _summarizer = pipeline(
            "summarization",
            model=SUMMARIZATION_MODEL_NAME,
            device=-1,  # CPU
        )
    return _summarizer


def summarize_text(text: str, max_chunk_words: int = 800) -> str:
    """
    Summarize long text by chunking and generating a meta-summary.
    """
    summarizer = get_summarizer()

    words = text.split()
    if len(words) <= max_chunk_words:
        # Short enough, summarize directly
        result = summarizer(text, max_length=150, min_length=50, do_sample=False)
        return result[0]["summary_text"]

    # Split into chunks
    chunks = []
    for i in range(0, len(words), max_chunk_words):
        chunk = " ".join(words[i:i + max_chunk_words])
        chunks.append(chunk)

    logger.info(f"Summarizing {len(chunks)} chunks")

    # Summarize each chunk
    chunk_summaries = []
    for idx, chunk in enumerate(chunks):
        logger.info(f"Summarizing chunk {idx + 1}/{len(chunks)}")
        summary = summarizer(chunk, max_length=150, min_length=50, do_sample=False)
        chunk_summaries.append(summary[0]["summary_text"])

    # Create meta-summary
    combined = " ".join(chunk_summaries)
    if len(combined.split()) > max_chunk_words:
        # Need another round
        final_summary = summarizer(combined, max_length=200, min_length=100, do_sample=False)
        return final_summary[0]["summary_text"]
    else:
        return combined
