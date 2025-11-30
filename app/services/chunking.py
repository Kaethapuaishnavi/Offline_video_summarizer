from typing import List


def chunk_text_by_words(text: str, max_words: int = 800) -> List[str]:
    """
    Simple word-based chunking to keep within model limits.
    DistilBART can handle ~1024 tokens; 800 words is a safe approximation.
    """
    words = text.split()
    chunks = []

    for i in range(0, len(words), max_words):
        chunk = " ".join(words[i:i + max_words])
        chunks.append(chunk)

    return chunks
