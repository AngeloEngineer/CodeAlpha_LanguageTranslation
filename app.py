"""
Streamlit Entry Point — Language Translation & Linguistic System (Task 01 | CodeAlpha).
Neo-Brutalist Technical Blueprint Edition:
- 100% English UI for universal usability
- Zero emojis: pure geometric line-art SVG icons and monospace module badges ([01], [02], [03])
- End-user Word (.docx) and PDF (.pdf) Study Sheet export/import in Module [03]
"""

import streamlit as st
from config import (
    APP_TITLE,
    AUTHOR_SUBTITLE,
    CODES_ISO_COURTS,
    LANGUES,
    MAX_INPUT_CHARS,
)
from services.audio import generer_audio_mp3
from services.explainer import expliquer
from services.notebook import (
    ErreurCarnet,
    ajouter_au_carnet,
    exporter_carnet_docx,
    importer_document_carnet,
    supprimer_du_carnet,
)
from services.translator import ErreurTraduction, traduire_texte
from ui.avatar import afficher_avatar
from ui.components import (
    afficher_carte_explication,
    afficher_carte_flashcard,
    afficher_carte_resultat,
    afficher_entete_architecture,
)
from ui.theme import injecter_theme_css

# --- 1. PAGE CONFIGURATION & BLUEPRINT THEME ---
st.set_page_config(page_title=APP_TITLE, layout="centered")
injecter_theme_css()

# --- 2. SESSION STATE INITIALIZATION ---
noms_langues = list(LANGUES.keys())

defaults = {
    "langue_source": noms_langues[0],  # English
    "langue_cible": noms_langues[1],   # French
    "texte_source": "",
    "dernier_texte_traduit_src": "",
    "dernier_resultat": None,
    "dernier_audio": None,
    "erreur_audio": None,
    "derniere_explication": None,
    "avatar_etat": "accueil",
    "avatar_message": None,
    "carnet": [],
    "flashcard_index": 0,
    "flashcard_revelee": False,
    "flashcard_audio": None,
}
for cle, valeur_defaut in defaults.items():
    if cle not in st.session_state:
        st.session_state[cle] = valeur_defaut


def inverser_langues() -> None:
    """Callback executed before widget rendering to swap source and target languages."""
    (
        st.session_state.langue_source,
        st.session_state.langue_cible,
    ) = (
        st.session_state.langue_cible,
        st.session_state.langue_source,
    )
    if st.session_state.dernier_resultat:
        st.session_state.texte_source = st.session_state.dernier_resultat
        st.session_state.dernier_resultat = None
        st.session_state.dernier_audio = None
        st.session_state.erreur_audio = None
        st.session_state.derniere_explication = None
        st.session_state.avatar_etat = "accueil"
        st.session_state.avatar_message = (
            "Source and target languages swapped. Click Run Translation to execute in reverse."
        )


def formater_langue(nom: str) -> str:
    """Formats language selector labels with clean monospace ISO tags instead of emoji flags."""
    code_iso = CODES_ISO_COURTS.get(nom, "ISO")
    return f"[{code_iso}] {nom}"


# --- 3. ARCHITECTURAL HEADER & COMPANION STATUS BAR ---
afficher_entete_architecture(AUTHOR_SUBTITLE)

afficher_avatar(
    etat=st.session_state.avatar_etat,
    message=st.session_state.avatar_message,
)

# --- 4. MODULE NAVIGATION TABS ---
nb_carnet = len(st.session_state.carnet)
onglet_traduire, onglet_comprendre, onglet_carnet = st.tabs(
    [
        "[01] TRANSLATE PIPELINE",
        "[02] LINGUISTIC & REGISTER",
        f"[03] STUDY NOTEBOOK ({nb_carnet})",
    ]
)

# =====================================================================
# MODULE [01] : TRANSLATE PIPELINE
# =====================================================================
with onglet_traduire:
    col_src, col_swap, col_tgt = st.columns([5, 1.3, 5])

    with col_src:
        st.selectbox(
            "Source Language",
            options=noms_langues,
            key="langue_source",
            format_func=formater_langue,
        )

    with col_swap:
        st.write("")
        st.button(
            "SWAP",
            on_click=inverser_langues,
            help="Swap source and target languages",
            use_container_width=True,
        )

    with col_tgt:
        st.selectbox(
            "Target Language",
            options=noms_langues,
            key="langue_cible",
            format_func=formater_langue,
        )

    with st.form("form_traduction", clear_on_submit=False):
        texte_saisi = st.text_area(
            "Source Text Payload",
            key="texte_source",
            height=145,
            max_chars=MAX_INPUT_CHARS,
            placeholder="Enter text or an idiom (e.g. 'Break a leg', 'On the same page', 'Il pleut des cordes')... Press Ctrl+Enter to submit.",
        )
        soumis = st.form_submit_button(
            "RUN TRANSLATION ->", type="primary", use_container_width=True
        )

    nb_caracteres = len(texte_saisi.strip())
    nb_octets = len(texte_saisi.strip().encode("utf-8"))
    st.caption(
        f"Payload metrics: {nb_caracteres} / {MAX_INPUT_CHARS} characters ({nb_octets} UTF-8 bytes | Chunk limit: <= 450 bytes)"
    )

    if soumis:
        src_nom = st.session_state.langue_source
        tgt_nom = st.session_state.langue_cible
        code_source = LANGUES[src_nom]
        code_cible = LANGUES[tgt_nom]

        if not texte_saisi.strip() or code_source == code_cible:
            st.session_state.avatar_etat = "perplexe"
            st.session_state.avatar_message = None

        with st.spinner("Executing UTF-8 chunked translation pipeline..."):
            try:
                traduction = traduire_texte(texte_saisi, code_source, code_cible)
                st.session_state.dernier_texte_traduit_src = texte_saisi.strip()
                st.session_state.dernier_resultat = traduction

                explication = expliquer(texte_saisi, traduction, src_nom, tgt_nom)
                st.session_state.derniere_explication = explication

                with st.spinner("Synthesizing MP3 audio stream in memory..."):
                    audio_bytes, err_audio = generer_audio_mp3(traduction, code_cible)
                    st.session_state.dernier_audio = audio_bytes
                    st.session_state.erreur_audio = err_audio

                if audio_bytes:
                    st.session_state.avatar_etat = "parle"
                    st.session_state.avatar_message = (
                        f"{explication['nuance']} (Register: {explication['registre']})"
                    )
                else:
                    st.session_state.avatar_etat = "content"
                    st.session_state.avatar_message = explication["astuce"]

                st.rerun()

            except ErreurTraduction as err_metier:
                st.session_state.dernier_resultat = None
                st.session_state.dernier_audio = None
                if "identical" in str(err_metier).lower() or "enter some text" in str(err_metier).lower():
                    st.session_state.avatar_etat = "perplexe"
                else:
                    st.session_state.avatar_etat = "erreur"
                st.session_state.avatar_message = str(err_metier)
                st.warning(str(err_metier))

    # Persistent output display
    if st.session_state.dernier_resultat:
        afficher_carte_resultat(
            st.session_state.dernier_resultat,
            st.session_state.langue_source,
            st.session_state.langue_cible,
        )

        if st.session_state.dernier_audio:
            st.audio(st.session_state.dernier_audio, format="audio/mp3")
        elif st.session_state.erreur_audio:
            st.caption(st.session_state.erreur_audio)

        col_save, col_note = st.columns([1.3, 2])
        with col_note:
            note_perso = st.text_input(
                "Context Note (optional)",
                key="note_carnet_input",
                placeholder="Optional study note (e.g. Formal interview phrasing)...",
                label_visibility="collapsed",
            )
        with col_save:
            if st.button("SAVE TO NOTEBOOK +", use_container_width=True):
                st.session_state.carnet = ajouter_au_carnet(
                    st.session_state.carnet,
                    st.session_state.dernier_texte_traduit_src or st.session_state.texte_source,
                    st.session_state.dernier_resultat,
                    st.session_state.langue_source,
                    st.session_state.langue_cible,
                    note=note_perso,
                )
                st.session_state.avatar_etat = "content"
                st.session_state.avatar_message = (
                    "Entry archived in Module [03]. Open the Study Notebook tab to review flashcards or export a Word study sheet."
                )
                st.rerun()

# =====================================================================
# MODULE [02] : LINGUISTIC & REGISTER INSPECTION
# =====================================================================
with onglet_comprendre:
    if st.session_state.dernier_resultat and st.session_state.derniere_explication:
        afficher_carte_explication(st.session_state.derniere_explication)
    else:
        st.info(
            "Execute a translation in Module [01] first to inspect semantic nuances, "
            "formality register (T-V distinction, polite markers), and idiomatic equivalents."
        )
        st.caption(
            "Sample idioms recognized offline by Mode B: "
            "'Break a leg', 'Raining cats and dogs', 'On the same page', 'Rule of thumb', "
            "'Cut corners', 'Il pleut des cordes', 'Coûter les yeux de la tête'..."
        )

# =====================================================================
# MODULE [03] : STUDY NOTEBOOK & FLASHCARDS (WORD .DOCX / PDF)
# =====================================================================
with onglet_carnet:
    st.caption(
        "Session storage notice: your active notebook lives in current browser memory. "
        "Download a formatted Word (.docx) Study Sheet below to keep your vocabulary or import an existing Word (.docx) / PDF (.pdf) sheet."
    )

    col_exp, col_imp = st.columns(2)
    with col_exp:
        octets_docx = exporter_carnet_docx(st.session_state.carnet)
        st.download_button(
            label="EXPORT STUDY SHEET (.DOCX)",
            data=octets_docx,
            file_name="translation_study_sheet.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
            disabled=(len(st.session_state.carnet) == 0),
        )

    with col_imp:
        fichier_importe = st.file_uploader(
            "Import a Study Sheet (.docx or .pdf)",
            type=["docx", "pdf"],
            label_visibility="collapsed",
        )
        if fichier_importe is not None:
            try:
                carnet_charge = importer_document_carnet(
                    fichier_importe.name, fichier_importe.getvalue()
                )
                st.session_state.carnet = carnet_charge
                st.session_state.flashcard_index = 0
                st.session_state.flashcard_revelee = False
                st.success(f"Imported {len(carnet_charge)} vocabulary entry(ies) from {fichier_importe.name}.")
            except ErreurCarnet as err_c:
                st.warning(f"Import notice: {err_c}")

    if not st.session_state.carnet:
        st.info("Your Study Notebook is currently empty. Translate a phrase in Module [01] and click 'SAVE TO NOTEBOOK +'.")
    else:
        total_cartes = len(st.session_state.carnet)
        idx_courant = st.session_state.flashcard_index % total_cartes
        carte_courante = st.session_state.carnet[idx_courant]

        afficher_carte_flashcard(
            carte_courante,
            revelee=st.session_state.flashcard_revelee,
            index_humain=idx_courant + 1,
            total=total_cartes,
        )

        c_rev, c_aud, c_ok, c_revoir = st.columns(4)
        with c_rev:
            if st.button("REVEAL / HIDE", use_container_width=True):
                st.session_state.flashcard_revelee = not st.session_state.flashcard_revelee
                st.rerun()
        with c_aud:
            if st.button("PLAY AUDIO", use_container_width=True):
                code_cible_fc = LANGUES.get(carte_courante["langue_cible"], "en-US")
                audio_fc, err_fc = generer_audio_mp3(carte_courante["traduction"], code_cible_fc)
                st.session_state.flashcard_audio = audio_fc
                if err_fc:
                    st.warning(err_fc)
        with c_ok:
            if st.button("MASTERED", use_container_width=True):
                carte_courante["statut"] = "acquis"
                st.session_state.flashcard_index = (idx_courant + 1) % total_cartes
                st.session_state.flashcard_revelee = False
                st.session_state.flashcard_audio = None
                st.rerun()
        with c_revoir:
            if st.button("NEEDS REVIEW", use_container_width=True):
                carte_courante["statut"] = "a_revoir"
                st.session_state.flashcard_index = (idx_courant + 1) % total_cartes
                st.session_state.flashcard_revelee = False
                st.session_state.flashcard_audio = None
                st.rerun()

        if st.session_state.flashcard_audio:
            st.audio(st.session_state.flashcard_audio, format="audio/mp3")

        st.markdown("#### ARCHIVED ENTRIES")
        for i, entree in enumerate(st.session_state.carnet, start=1):
            badge_statut = "MASTERED" if entree.get("statut") == "acquis" else "TO REVIEW"
            col_item, col_del = st.columns([5, 1])
            with col_item:
                st.markdown(
                    f"`[{i:02d}]` **{entree['texte_source']}** &rarr; *{entree['traduction']}* "
                    f"`{entree['langue_source']} -> {entree['langue_cible']}` · `{badge_statut}`"
                )
                if entree.get("note"):
                    st.caption(f"Note: {entree['note']} ({entree['date']})")
            with col_del:
                if st.button("REMOVE", key=f"del_{entree['id']}", use_container_width=True):
                    st.session_state.carnet = supprimer_du_carnet(
                        st.session_state.carnet, entree["id"]
                    )
                    st.session_state.flashcard_index = 0
                    st.rerun()
