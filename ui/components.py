"""Reusable UI Cards (Translation Output, Linguistic Breakdown, Flashcards) — Zero emojis, pure SVG."""

import html
from typing import Any, Dict
import streamlit as st
from ui.theme import obtenir_icone_svg


def afficher_entete_architecture(auteur_subtitle: str) -> None:
    """Renders the top architectural banner inspired by the user's reference screenshot."""
    st.markdown(
        f"""
        <div style="margin-bottom: 1rem;">
            <div class="section-eyebrow">
                <span class="module-index-badge">[01]</span>
                <span class="module-eyebrow-text">APPLIED AI ENGINEERING &amp; NLP PIPELINE</span>
            </div>
            <div style="font-size: 2rem; font-weight: 800; letter-spacing: -0.03em; color: #111827; line-height: 1.15;">
                LANGUAGE TRANSLATION &amp; LINGUISTIC SYSTEM
            </div>
            <div style="font-size: 0.92rem; color: #475569; margin-top: 0.3rem;">
                {html.escape(auteur_subtitle)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def afficher_carte_resultat(traduction: str, langue_source: str, langue_cible: str) -> None:
    """Renders the translation output card with a framed SVG icon, status pill, and copy block."""
    src_safe = html.escape(langue_source.upper())
    tgt_safe = html.escape(langue_cible.upper())
    svg_globe = obtenir_icone_svg("globe")

    st.markdown(
        f"""
        <div class="bp-card-active">
            <div class="bp-card-header">
                <span class="bp-index-text">[OUT · 01] TRANSLATION PAYLOAD</span>
                <span class="bp-pill-blue">DELIVERED · {src_safe} TO {tgt_safe}</span>
            </div>
            <div class="bp-icon-box">{svg_globe}</div>
            <div style="font-weight: 700; font-size: 1rem; color: #111827; margin-bottom: 0.25rem;">
                Verified Target Output
            </div>
            <div style="font-size: 0.84rem; color: #475569;">
                Use the top-right copy button inside the code frame below to copy the translated text to your clipboard.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.code(traduction, language=None)


def afficher_carte_explication(explication: Dict[str, str]) -> None:
    """Renders the 4 linguistic dimensions in Module [02] using clean SVG iconography."""
    mode_safe = html.escape(explication.get("mode", "Mode B (Local Linguistic Engine)"))
    nuance_safe = html.escape(explication.get("nuance", ""))
    registre_safe = html.escape(explication.get("registre", ""))
    variante_safe = html.escape(explication.get("variante_naturelle", ""))
    astuce_safe = html.escape(explication.get("astuce", ""))
    svg_code = obtenir_icone_svg("code")

    st.markdown(
        f"""
        <div class="bp-card">
            <div class="bp-card-header">
                <span class="bp-index-text">[02] LINGUISTIC &amp; REGISTER INSPECTION</span>
                <span class="bp-pill-mint">{mode_safe}</span>
            </div>
            <div class="bp-icon-box">{svg_code}</div>
            <div class="bp-spec-row">
                <span class="bp-spec-label">[A] Semantic Nuance &amp; Context</span>
                <span class="bp-spec-value">{nuance_safe}</span>
            </div>
            <div class="bp-spec-row">
                <span class="bp-spec-label">[B] Register &amp; Politeness Level (Formal / Informal)</span>
                <span class="bp-spec-value">{registre_safe}</span>
            </div>
            <div class="bp-spec-row">
                <span class="bp-spec-label">[C] Natural Native Phrasing</span>
                <span class="bp-spec-value" style="font-weight: 600;">{variante_safe}</span>
            </div>
            <div class="bp-spec-row">
                <span class="bp-spec-label">[D] Pragmatic Usage Note</span>
                <span class="bp-spec-value">{astuce_safe}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def afficher_carte_flashcard(entree: Dict[str, Any], revelee: bool, index_humain: int, total: int) -> None:
    """Renders a Neo-Brutalist Flashcard for active recall in Module [03]."""
    src_lang = html.escape(entree.get("langue_source", ""))
    tgt_lang = html.escape(entree.get("langue_cible", ""))
    texte_src = html.escape(entree.get("texte_source", ""))
    texte_trad = html.escape(entree.get("traduction", ""))
    note = html.escape(entree.get("note", ""))
    statut = entree.get("statut", "a_revoir")
    svg_layers = obtenir_icone_svg("layers")

    pill_html = (
        '<span class="bp-pill-mint">MASTERED</span>'
        if statut == "acquis"
        else '<span class="bp-pill-amber">TO REVIEW</span>'
    )

    bloc_verso = ""
    if revelee:
        note_html = (
            f'<div style="margin-top:0.45rem; font-size:0.84rem; color:#475569;">Note: {note}</div>'
            if note
            else ""
        )
        bloc_verso = f"""
        <div style="border-top: 2px solid #111827; margin-top: 0.85rem; padding-top: 0.75rem;">
            <div class="bp-spec-label">TARGET TRANSLATION ({tgt_lang.upper()})</div>
            <div style="font-size: 1.15rem; color: #0F52CC; font-weight: 700; margin-top: 0.25rem;">
                {texte_trad}
            </div>
            {note_html}
        </div>
        """

    st.markdown(
        f"""
        <div class="bp-card">
            <div class="bp-card-header">
                <span class="bp-index-text">[CARD {index_humain:02d}/{total:02d}] {src_lang.upper()} &rarr; {tgt_lang.upper()}</span>
                {pill_html}
            </div>
            <div class="bp-icon-box">{svg_layers}</div>
            <div class="bp-spec-label">SOURCE PROMPT ({src_lang.upper()})</div>
            <div style="font-size: 1.15rem; color: #111827; font-weight: 700; margin-top: 0.2rem;">
                "{texte_src}"
            </div>
            {bloc_verso}
        </div>
        """,
        unsafe_allow_html=True,
    )
