"""Text-to-Speech synthesis service (gTTS) with isolated failure handling (English UI, zero emojis)."""

import io
import logging
from typing import Optional, Tuple
from gtts import gTTS

logger = logging.getLogger(__name__)


def extraire_code_audio(code_cible: str) -> str:
    """
    Converts MyMemory regional ISO codes (e.g. 'en-US') to gTTS 2-letter codes ('en').
    Preserves 'zh-CN' for Simplified Chinese.
    """
    if code_cible == "zh-CN":
        return "zh-CN"
    return code_cible.split("-")[0]


def generer_audio_mp3(texte: str, code_cible: str) -> Tuple[Optional[bytes], Optional[str]]:
    """
    Generates MP3 audio in RAM (`io.BytesIO`) from the translated text.
    Returns a tuple `(mp3_bytes, error_notice)`.
    Never crashes the translation pipeline if gTTS is unreachable.
    """
    texte_propre = texte.strip()
    if not texte_propre:
        return None, "No text available for speech synthesis."

    code_audio = extraire_code_audio(code_cible)

    try:
        tts = gTTS(text=texte_propre, lang=code_audio, slow=False)
        tampon_memoire = io.BytesIO()
        tts.write_to_fp(tampon_memoire)
        tampon_memoire.seek(0)
        return tampon_memoire.getvalue(), None
    except Exception as exc:
        logger.warning("gTTS audio generation failed (%s): %s", code_audio, exc)
        return (
            None,
            "Audio preview is temporarily unavailable, but the text translation above is complete.",
        )
