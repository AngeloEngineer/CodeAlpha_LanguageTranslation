"""Global configuration and constants for the Language Translation System (English UI)."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

APP_TITLE = "Language Translation System | CodeAlpha"
AUTHOR_NAME = "Spidey - Data & AI Builder"
AUTHOR_SUBTITLE = "Engineered by Spidey — Data & AI Builder | CodeAlpha AI Internship (Task 01)"

# Technical limits
MAX_INPUT_CHARS = 2000
MAX_CHUNK_BYTES = 450  # MyMemory API enforces a hard 500 UTF-8 bytes limit per request

# Language mapping: Display Name (English UI) -> MyMemory regional ISO code
LANGUES = {
    "English": "en-US",
    "French": "fr-FR",
    "Spanish": "es-ES",
    "German": "de-DE",
    "Italian": "it-IT",
    "Russian": "ru-RU",
    "Arabic": "ar-SA",
    "Hindi": "hi-IN",
    "Chinese": "zh-CN",
    "Japanese": "ja-JP",
}

# Monospace ISO tags (replacing flag emojis for a clean engineering aesthetic)
CODES_ISO_COURTS = {
    "English": "EN-US",
    "French": "FR-FR",
    "Spanish": "ES-ES",
    "German": "DE-DE",
    "Italian": "IT-IT",
    "Russian": "RU-RU",
    "Arabic": "AR-SA",
    "Hindi": "HI-IN",
    "Chinese": "ZH-CN",
    "Japanese": "JA-JP",
}

# Companion sprite paths (easily replaceable with custom PNGs without touching code)
AVATAR_DIR = BASE_DIR / "assets" / "avatar"
AVATAR_SPRITES = {
    "accueil": AVATAR_DIR / "accueil.png",
    "reflexion": AVATAR_DIR / "reflexion.png",
    "parle": AVATAR_DIR / "parle.png",
    "content": AVATAR_DIR / "content.png",
    "perplexe": AVATAR_DIR / "perplexe.png",
    "erreur": AVATAR_DIR / "erreur.png",
}
