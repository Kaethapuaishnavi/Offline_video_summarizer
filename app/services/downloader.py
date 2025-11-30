import uuid
from pathlib import Path

from yt_dlp import YoutubeDL

from app.config import DOWNLOAD_DIR
from app.utils.logger import get_logger

logger = get_logger(__name__)

AUDIO_FORMAT = "mp3"


def download_audio_from_youtube(url: str) -> Path:
    """
    Downloads audio track from a YouTube URL using yt-dlp.
    Returns the path to the downloaded audio file.
    Raises RuntimeError on failure.
    """
    if not url or not isinstance(url, str):
        raise RuntimeError("Invalid URL: URL must be a non-empty string.")

    audio_id = str(uuid.uuid4())
    output_template = str(DOWNLOAD_DIR / f"{audio_id}.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": False,          # keep logs for debugging
        "noplaylist": True,      # force single video, no playlists
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": AUDIO_FORMAT,
                "preferredquality": "192",
            }
        ],
        "extractor_args": {
            "youtube": {
                "player_client": ["default"],  # fallback player client
            }
        },
        "retries": 3,
        "nocheckcertificate": True,
    }

    logger.info(f"Downloading audio for URL: {url}")
    try:
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        logger.error(f"yt-dlp download failed: {e}")
        raise RuntimeError("Audio download failed. Please verify the URL or try again later.")

    audio_path = DOWNLOAD_DIR / f"{audio_id}.{AUDIO_FORMAT}"
    if not audio_path.exists():
        raise RuntimeError("Audio download failed: output file not found.")

    logger.info(f"Downloaded audio to: {audio_path}")
    return audio_path
