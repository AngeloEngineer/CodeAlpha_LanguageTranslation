"""Pixel-Art Companion Avatar Display & Technical Status Bar (English UI, zero emojis)."""

import base64
import html
import random
from pathlib import Path
from typing import Dict, List, Optional
import streamlit as st
from config import AVATAR_DIR, AVATAR_SPRITES
from tools.generate_sprites import generer_tous_les_sprites

ETATS_LABELS_EN: Dict[str, str] = {
    "accueil": "READY · STANDBY",
    "reflexion": "PROCESSING · UTF-8",
    "parle": "AUDIO · SYNTHESIS",
    "content": "DELIVERED · VERIFIED",
    "perplexe": "VALIDATION · REQUIRED",
    "erreur": "SERVICE · INTERRUPTED",
}

MESSAGES_PAR_ETAT: Dict[str, List[str]] = {
    "accueil": [
        "System ready. Enter source text or an idiomatic expression to run the translation pipeline.",
        "Select source and target languages below, then execute translation to inspect register and nuances.",
    ],
    "reflexion": [
        "Segmenting UTF-8 payload into <= 450-byte sentence chunks and querying translation engine...",
        "Executing translation pipeline and linguistic register analysis...",
    ],
    "parle": [
        "Translation and MP3 speech synthesis ready. Open Module [02] to inspect linguistic nuances.",
        "Audio stream generated in memory. You can also archive this entry in Module [03] for review.",
    ],
    "content": [
        "Translation completed. Inspect register details in Module [02] or save to your Notebook.",
        "Output verified. Add this phrase to Module [03] to include it in your DOCX study sheet and flashcards.",
    ],
    "perplexe": [
        "Input validation notice: please provide non-empty text and select two distinct languages.",
        "Cannot execute pipeline when source and target languages are identical or input is blank.",
    ],
    "erreur": [
        "Translation API quota or network timeout reached. Please retry in a few moments.",
        "Upstream translation endpoint temporarily unavailable. Session state remains intact.",
    ],
}


def _charger_sprite_base64(etat: str) -> str:
    """Loads the PNG sprite for `etat` (regenerating sprites if missing)."""
    chemin: Path = AVATAR_SPRITES.get(etat, AVATAR_SPRITES["accueil"])
    if not chemin.exists():
        generer_tous_les_sprites(AVATAR_DIR)
    if not chemin.exists():
        return ""
    data = chemin.read_bytes()
    return base64.b64encode(data).decode("ascii")


def obtenir_message_defaut(etat: str) -> str:
    """Returns a concise English status message matching the current companion state."""
    variantes = MESSAGES_PAR_ETAT.get(etat, MESSAGES_PAR_ETAT["accueil"])
    return random.choice(variantes)


def afficher_avatar(etat: str = "accueil", message: Optional[str] = None) -> None:
    """Renders the pixel-art companion inside a Neo-Brutalist technical status bar."""
    etat_valide = etat if etat in AVATAR_SPRITES else "accueil"
    label_statut = ETATS_LABELS_EN.get(etat_valide, "READY · STANDBY")
    texte_bulle = message if message else obtenir_message_defaut(etat_valide)
    b64_img = _charger_sprite_base64(etat_valide)

    pill_class = "bp-pill-mint" if etat_valide in ("content", "parle") else (
        "bp-pill-amber" if etat_valide in ("perplexe", "erreur", "reflexion") else "bp-pill-blue"
    )

    balise_img = (
        f'<img class="avatar-sprite" src="data:image/png;base64,{b64_img}" '
        f'alt="Companion {html.escape(etat_valide)}" />'
        if b64_img
        else '<div class="avatar-sprite">[SYS]</div>'
    )

    st.markdown(
        f"""
        <div class="avatar-container">
            {balise_img}
            <div class="avatar-bubble" style="flex: 1;">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.35rem;">
                    <span class="module-index-badge">KOBO [AGENT]</span>
                    <span class="{pill_class}">{html.escape(label_statut)}</span>
                </div>
                <div>{html.escape(texte_bulle)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
