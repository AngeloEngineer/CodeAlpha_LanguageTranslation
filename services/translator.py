"""Translation service with UTF-8 byte chunking, quota warning detection, failover, and caching."""

import logging
import re
from typing import List
import streamlit as st
from deep_translator import GoogleTranslator, MyMemoryTranslator
from config import MAX_CHUNK_BYTES, MAX_INPUT_CHARS

logger = logging.getLogger(__name__)


class ErreurTraduction(Exception):
    """Domain exception raised with a clean, user-facing English message."""


def _taille_utf8(texte: str) -> int:
    """Returns the exact UTF-8 byte length of a string."""
    return len(texte.encode("utf-8"))


def _code_court_google(code_mymemory: str) -> str:
    """Converts MyMemory regional code (e.g. 'fr-FR') to GoogleTranslator code ('fr', or 'zh-CN')."""
    if code_mymemory == "zh-CN":
        return "zh-CN"
    return code_mymemory.split("-")[0]


def _decouper_mot_long(mot: str, max_bytes: int) -> List[str]:
    """Splits a continuous token without spaces (e.g., Chinese/Japanese) within `max_bytes` UTF-8 bytes."""
    morceaux: List[str] = []
    tampon = ""
    for char in mot:
        if _taille_utf8(tampon + char) <= max_bytes:
            tampon += char
        else:
            if tampon:
                morceaux.append(tampon)
            tampon = char
    if tampon:
        morceaux.append(tampon)
    return morceaux


def decouper_texte_utf8(texte: str, max_bytes: int = MAX_CHUNK_BYTES) -> List[str]:
    """
    Splits a text into chunks of at most `max_bytes` UTF-8 bytes.
    Prioritizes sentence boundaries, then word boundaries, then character boundaries.
    """
    texte_propre = texte.strip()
    if not texte_propre:
        return []

    if _taille_utf8(texte_propre) <= max_bytes:
        return [texte_propre]

    phrases = re.split(r"(?<=[.!?。！？\n])\s+", texte_propre)

    morceaux: List[str] = []
    courant = ""

    for phrase in phrases:
        phrase = phrase.strip()
        if not phrase:
            continue

        candidat = f"{courant} {phrase}".strip() if courant else phrase
        if _taille_utf8(candidat) <= max_bytes:
            courant = candidat
            continue

        if courant:
            morceaux.append(courant)
            courant = ""

        if _taille_utf8(phrase) <= max_bytes:
            courant = phrase
            continue

        mots = phrase.split(" ")
        for mot in mots:
            if not mot:
                continue
            candidat_mot = f"{courant} {mot}".strip() if courant else mot
            if _taille_utf8(candidat_mot) <= max_bytes:
                courant = candidat_mot
            else:
                if courant:
                    morceaux.append(courant)
                    courant = ""
                if _taille_utf8(mot) <= max_bytes:
                    courant = mot
                else:
                    sous_morceaux = _decouper_mot_long(mot, max_bytes)
                    morceaux.extend(sous_morceaux[:-1])
                    courant = sous_morceaux[-1]

    if courant:
        morceaux.append(courant)

    return morceaux


def verifier_reponse_quota(reponse: str) -> None:
    """Checks that a MyMemory response is not a disguised daily quota exhaustion notice."""
    if not reponse:
        raise ErreurTraduction("The translation service returned an empty response.")

    reponse_maj = reponse.upper()
    marqueurs_quota = (
        "MYMEMORY WARNING",
        "QUOTA EXCEEDED",
        "YOU USED ALL AVAILABLE FREE TRANSLATIONS",
        "NEXT AVAILABLE IN",
    )
    if any(marqueur in reponse_maj for marqueur in marqueurs_quota):
        logger.warning("MyMemory quota reached: %s", reponse)
        raise ErreurTraduction(
            "The free daily translation quota has been temporarily reached. Please try again shortly."
        )


def _traduire_morceau_avec_repli(
    morceau: str,
    code_source: str,
    code_cible: str,
    traducteur_mymemory: MyMemoryTranslator,
) -> str:
    """
    Attempts translation with MyMemory primary engine; if MyMemory fails or hits shared-IP quota
    (common on Streamlit Cloud), automatically fails over to GoogleTranslator.
    """
    try:
        traduit = traducteur_mymemory.translate(morceau)
        verifier_reponse_quota(traduit)
        return traduit.strip()
    except Exception as exc_primary:
        logger.warning(
            "MyMemory primary engine failed (%s), failing over to GoogleTranslator...",
            exc_primary,
        )
        try:
            src_court = _code_court_google(code_source)
            tgt_court = _code_court_google(code_cible)
            traducteur_secours = GoogleTranslator(source=src_court, target=tgt_court)
            traduit_secours = traducteur_secours.translate(morceau)
            if not traduit_secours:
                raise ErreurTraduction("Empty response from fallback translation engine.")
            return traduit_secours.strip()
        except Exception as exc_fallback:
            logger.error("Both MyMemory and GoogleTranslator failed: %s", exc_fallback)
            if "MYMEMORY WARNING" in str(exc_primary).upper() or "QUOTA" in str(exc_primary).upper():
                raise ErreurTraduction(
                    "The free daily translation quota has been temporarily reached. Please try again shortly."
                ) from exc_primary
            raise ErreurTraduction(
                "Unable to reach the translation service. Please check your internet connection."
            ) from exc_fallback


def _traduire_sans_cache(texte: str, code_source: str, code_cible: str) -> str:
    """Executes chunked translation with automatic failover (unit-testable without Streamlit cache)."""
    texte_propre = texte.strip()
    if not texte_propre:
        raise ErreurTraduction("Please enter some text to translate.")

    if len(texte_propre) > MAX_INPUT_CHARS:
        raise ErreurTraduction(
            f"Input text exceeds the maximum limit of {MAX_INPUT_CHARS} characters."
        )

    if code_source == code_cible:
        raise ErreurTraduction(
            "Source and target languages are identical. Please select two different languages."
        )

    morceaux = decouper_texte_utf8(texte_propre, max_bytes=MAX_CHUNK_BYTES)
    traducteur_mymemory = MyMemoryTranslator(source=code_source, target=code_cible)
    resultats: List[str] = []

    for morceau in morceaux:
        traduit = _traduire_morceau_avec_repli(
            morceau, code_source, code_cible, traducteur_mymemory
        )
        resultats.append(traduit)

    return " ".join(resultats)


@st.cache_data(show_spinner=False, ttl=3600)
def traduire_texte(texte: str, code_source: str, code_cible: str) -> str:
    """Cached entry point for Streamlit (cache key: texte + code_source + code_cible)."""
    return _traduire_sans_cache(texte, code_source, code_cible)