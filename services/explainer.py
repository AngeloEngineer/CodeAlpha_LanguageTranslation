"""
Linguistic Explanation & Register Inspection Service (Module [02]).
Exposes `expliquer(texte_source, traduction, langue_source, langue_cible) -> dict`.
- Mode A (LLM): activated automatically if GEMINI_API_KEY or GROQ_API_KEY is present.
- Mode B (Offline Fallback): deterministic lookup in `data/expressions.json` + register heuristics.
Always falls back seamlessly to Mode B if no API key is configured or if the network call fails.
"""

import json
import logging
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests
import streamlit as st

logger = logging.getLogger(__name__)

CHEMIN_EXPRESSIONS = Path(__file__).resolve().parent.parent / "data" / "expressions.json"
MAX_LLM_CHARS = 500
LLM_TIMEOUT_SECONDS = 6


# --- 1. ABSTRACT LLM PROVIDER (MODE A) ---
class FournisseurLLM(ABC):
    """Abstract interface for plugging in any free-tier LLM provider."""

    @abstractmethod
    def analyser(
        self, texte_source: str, traduction: str, langue_source: str, langue_cible: str
    ) -> Dict[str, str]:
        """Returns a dictionary containing nuance, registre, variante_naturelle, astuce."""


class FournisseurGemini(FournisseurLLM):
    """Google Gemini (gemini-2.5-flash) REST provider with strict JSON output."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def analyser(
        self, texte_source: str, traduction: str, langue_source: str, langue_cible: str
    ) -> Dict[str, str]:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.5-flash:generateContent?key={self.api_key}"
        )
        prompt = (
            "You are a concise linguistic coach. Analyze this translation:\n"
            f"- Source ({langue_source}): {texte_source[:MAX_LLM_CHARS]}\n"
            f"- Target ({langue_cible}): {traduction[:MAX_LLM_CHARS]}\n"
            "Respond ONLY with a strict JSON object containing exactly these 4 keys in English "
            "(1 short sentence per key): nuance, registre, variante_naturelle, astuce."
        )
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        resp = requests.post(url, json=payload, timeout=LLM_TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
        texte_json = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(texte_json)
        return _normaliser_sortie(parsed, mode="MODE A · GEMINI AI")


class FournisseurGroq(FournisseurLLM):
    """Groq (llama-3.3-70b-versatile) OpenAI-compatible REST provider."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key

    def analyser(
        self, texte_source: str, traduction: str, langue_source: str, langue_cible: str
    ) -> Dict[str, str]:
        url = "https://api.groq.com/openai/v1/chat/completions"
        prompt = (
            "Analyze this translation and respond ONLY in strict JSON with the 4 keys "
            "'nuance', 'registre', 'variante_naturelle', 'astuce' (in English, 1 concise sentence per key).\n"
            f"Source ({langue_source}): {texte_source[:MAX_LLM_CHARS]}\n"
            f"Target ({langue_cible}): {traduction[:MAX_LLM_CHARS]}"
        )
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=LLM_TIMEOUT_SECONDS)
        resp.raise_for_status()
        data = resp.json()
        texte_json = data["choices"][0]["message"]["content"]
        parsed = json.loads(texte_json)
        return _normaliser_sortie(parsed, mode="MODE A · GROQ AI")


def _recuperer_cle_api(nom_cle: str) -> Optional[str]:
    """Reads an API key from environment variables or st.secrets."""
    val_env = os.environ.get(nom_cle, "").strip()
    if val_env:
        return val_env
    try:
        if nom_cle in st.secrets:
            val_secret = str(st.secrets[nom_cle]).strip()
            if val_secret:
                return val_secret
    except Exception:
        pass
    return None


def obtenir_fournisseur_llm() -> Optional[FournisseurLLM]:
    """Detects if an API key is configured and returns the corresponding LLM provider."""
    cle_gemini = _recuperer_cle_api("GEMINI_API_KEY")
    if cle_gemini:
        return FournisseurGemini(cle_gemini)

    cle_groq = _recuperer_cle_api("GROQ_API_KEY")
    if cle_groq:
        return FournisseurGroq(cle_groq)

    return None


# --- 2. MODE B: OFFLINE DETERMINISTIC ENGINE (IDIOM DICTIONARY + REGISTER RULES) ---
def charger_expressions_locales() -> List[Dict[str, str]]:
    """Loads the local idiomatic expressions dataset from data/expressions.json."""
    if not CHEMIN_EXPRESSIONS.exists():
        return []
    try:
        return json.loads(CHEMIN_EXPRESSIONS.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.warning("Unable to read expressions.json: %s", exc)
        return []


def _analyser_mode_b(
    texte_source: str, traduction: str, langue_source: str, langue_cible: str
) -> Dict[str, str]:
    """
    Mode B (Offline, no API key):
    1. Matches against 43+ curated idioms in `data/expressions.json`.
    2. Applies register detection heuristics (formal/informal markers and target-language etiquette).
    Never claims to be AI-generated.
    """
    source_min = texte_source.lower()
    trad_min = traduction.lower()

    for item in charger_expressions_locales():
        motif = item.get("pattern", "").lower()
        if motif and (motif in source_min or motif in trad_min):
            return {
                "nuance": item["nuance"],
                "registre": item["registre"],
                "variante_naturelle": item["variante_naturelle"],
                "astuce": item["astuce"],
                "mode": "MODE B · LOCAL IDIOM ENGINE (NO API KEY)",
            }

    mots_formels = (
        "monsieur", "madame", "cordialement", "veuillez", "vous ",
        "sir", "madam", "sincerely", "please", "kindly", "regards",
    )
    mots_familiers = (
        "salut", "coucou", "tu ", "t'es", "hey", "gonna", "wanna", "cool", "buddy",
    )

    if any(m in source_min for m in mots_formels):
        registre = "Formal / Polite (courtesy markers or formal address detected)."
        astuce_registre = (
            f"In {langue_cible}, preserve full verb forms and avoid contractions to maintain professional courtesy."
        )
    elif any(m in source_min for m in mots_familiers):
        registre = "Informal / Conversational (direct greetings or casual phrasing detected)."
        astuce_registre = (
            f"Natural for spoken {langue_cible}, but replace with a neutral construction in official correspondence."
        )
    else:
        registre = "Neutral / Standard (suitable for both written and spoken contexts)."
        astuce_registre = (
            "When translating between English ('you') and languages with T-V distinction (tu/vous, tú/usted), "
            "modal verbs (could/would) carry the politeness nuance."
        )

    conseils_langues = {
        "Japanese": "In Japanese, the polite -masu / desu register is the safest default when addressing colleagues or clients.",
        "Chinese": "In Mandarin, use 您 (nín) instead of 你 (nǐ) when addressing professors, interviewers, or senior stakeholders.",
        "Arabic": "Output uses Modern Standard Arabic (Fusha), understood across all Arabic-speaking regions in formal contexts.",
        "German": "In German, capitalized 'Sie' denotes formal address, whereas 'du' is reserved for peers and close contacts.",
        "Spanish": "In Spanish, 'tú' is standard in daily interaction, while 'usted' signals formal respect.",
        "Russian": "In Russian, 'Вы' (Vy) marks formal polite address, whereas 'ты' (ty) is informal.",
        "French": "In French, 'vous' is required in professional settings, while 'tu' is used among peers and friends.",
    }
    astuce_finale = conseils_langues.get(langue_cible, astuce_registre)

    return {
        "nuance": (
            f"Direct semantic transfer from {langue_source} to {langue_cible} "
            f"({len(texte_source.split())} tokens analyzed via local linguistic templates)."
        ),
        "registre": registre,
        "variante_naturelle": traduction,
        "astuce": astuce_finale,
        "mode": "MODE B · LOCAL REGISTER RULES (NO API KEY)",
    }


def _normaliser_sortie(donnees: Dict[str, Any], mode: str) -> Dict[str, str]:
    """Ensures all 4 required keys are present in the returned dictionary."""
    return {
        "nuance": str(donnees.get("nuance", "Standard semantic mapping.")).strip(),
        "registre": str(donnees.get("registre", "Neutral / Standard.")).strip(),
        "variante_naturelle": str(donnees.get("variante_naturelle", "")).strip(),
        "astuce": str(donnees.get("astuce", "")).strip(),
        "mode": mode,
    }


def expliquer(
    texte_source: str, traduction: str, langue_source: str, langue_cible: str
) -> Dict[str, str]:
    """
    Main entry point for Module [02].
    Attempts Mode A if an LLM key is configured; otherwise falls back immediately to Mode B.
    """
    texte_propre = texte_source.strip()
    trad_propre = traduction.strip()
    if not texte_propre or not trad_propre:
        return {
            "nuance": "Run a translation in Module [01] first to inspect its semantic breakdown.",
            "registre": "Awaiting input payload.",
            "variante_naturelle": "—",
            "astuce": "Try translating an idiom such as 'Break a leg' or 'Il pleut des cordes'.",
            "mode": "MODE B · STANDBY",
        }

    fournisseur = obtenir_fournisseur_llm()
    if fournisseur is not None:
        try:
            return fournisseur.analyser(texte_propre, trad_propre, langue_source, langue_cible)
        except Exception as exc:
            logger.warning("LLM call (Mode A) failed, falling back automatically to Mode B: %s", exc)

    return _analyser_mode_b(texte_propre, trad_propre, langue_source, langue_cible)
