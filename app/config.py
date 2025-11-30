import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()


BASE_DIR = Path(__file__).resolve().parent.parent

# Paths
DOWNLOAD_DIR = BASE_DIR / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

MODELS_DIR = BASE_DIR / "models"
MODELS_DIR.mkdir(exist_ok=True)

# STT Model (Whisper via faster-whisper)
WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "small")  # tiny, base, small, medium, large

# Summarization Model (DistilBART)
SUMMARIZATION_MODEL_NAME = os.getenv(
    "SUMMARIZATION_MODEL_NAME",
    "sshleifer/distilbart-cnn-12-6"
)

# Diarization (pyannote) – optional
PYANNOTE_MODEL = os.getenv(
    "PYANNOTE_MODEL",
    "pyannote/speaker-diarization-3.1"  # Updated to newer stable version
)

HF_AUTH_TOKEN = os.getenv("HF_AUTH_TOKEN", None)  # needed to download pyannote model
