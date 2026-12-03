import logging
import re
from typing import List
import requests
import streamlit as st
from deep_translator import MyMemoryTranslator
from config import MAX_CHUNK_BYTES, MAX_INPUT_CHARS

logger = logging.getLogger(__name__)

# Standard browser User-Agent prevents Cloudflare 429 blocks on Streamlit Cloud datacenter IPs
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
}


class ErreurTraduction(Exception):
    """Domain exception raised with a clean, user-facing English message."""


def _taille_utf8(texte: str) -> int:
    """Returns the exact UTF-8 byte length of a string."""
    return len(texte.encode("utf-8"))


def _code_court(code_mymemory: str) -> str:
    """Converts regional ISO code (e.g. 'fr-FR') to short code ('fr', or 'zh-CN')."""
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
    """Splits text into chunks of at most `max_bytes` UTF-8 bytes."""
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


def _traduire_via_gtx_json(morceau: str, src_court: str, tgt_court: str) -> str:
    """
    Calls the high-availability JSON GTX endpoint (used by browser extensions),
    which is not blocked like the HTML `/m` scraper used by deep-translator.
    """
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": src_court,
        "tl": tgt_court,
        "dt": "t",
        "q": morceau,
    }
    resp = requests.get(url, params=params, headers=BROWSER_HEADERS, timeout=8)
    resp.raise_for_status()
    data = resp.json()
    segments = [seg[0] for seg in data[0] if seg and seg[0]]
    resultat = "".join(segments).strip()
    if not resultat:
        raise RuntimeError("Empty GTX response")
    return resultat


def _traduire_via_mymemory_rest(morceau: str, code_source: str, code_cible: str) -> str:
    """
    Calls MyMemory REST API with a browser User-Agent header (avoiding python-requests 429 blocks).
    """
    url = "https://api.mymemory.translated.net/get"
    params = {
        "q": morceau,
        "langpair": f"{code_source}|{code_cible}",
    }
    resp = requests.get(url, params=params, headers=BROWSER_HEADERS, timeout=8)
    resp.raise_for_status()
    texte = resp.json().get("responseData", {}).get("translatedText", "")
    verifier_reponse_quota(texte)
    return texte.strip()


def _traduire_morceau_avec_repli(
    morceau: str,
    code_source: str,
    code_cible: str,
    traducteur_mymemory: MyMemoryTranslator,
) -> str:
    """
    Multi-tier resilient pipeline:
    1. MyMemoryTranslator (primary engine & unit test mock target)
    2. MyMemory REST API with browser User-Agent (bypasses Cloudflare python-requests block)
    3. Google GTX JSON API (bypasses translate.google.com/m 429 block on Streamlit Cloud)
    """
    # Tier 1: MyMemoryTranslator
    try:
        traduit = traducteur_mymemory.translate(morceau)
        verifier_reponse_quota(traduit)
        return traduit.strip()
    except Exception as exc1:
        logger.warning("Tier 1 (MyMemoryTranslator) failed: %s", exc1)
        if "MYMEMORY WARNING" in str(exc1).upper() or "QUOTA EXCEEDED" in str(exc1).upper():
            raise ErreurTraduction(
                "The free daily translation quota has been temporarily reached. Please try again shortly."
            ) from exc1

    # Tier 2: MyMemory REST with browser User-Agent
    try:
        return _traduire_via_mymemory_rest(morceau, code_source, code_cible)
    except Exception as exc2:
        logger.warning("Tier 2 (MyMemory REST with Browser UA) failed: %s", exc2)

    # Tier 3: Google GTX JSON API (`translate.googleapis.com`)
    try:
        src_court = _code_court(code_source)
        tgt_court = _code_court(code_cible)
        return _traduire_via_gtx_json(morceau, src_court, tgt_court)
    except Exception as exc3:
        logger.error("Tier 3 (GTX JSON API) also failed: %s", exc3)
        raise ErreurTraduction(
            "Unable to reach the translation service. Please check your internet connection."
        ) from exc3


def _traduire_sans_cache(texte: str, code_source: str, code_cible: str) -> str:
    """Executes chunked translation with multi-tier failover."""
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
