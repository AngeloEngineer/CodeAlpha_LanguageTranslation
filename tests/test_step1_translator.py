"""Unit tests for Step 1: UTF-8 byte chunking, quota warning detection, input validation, and audio resilience."""

from unittest.mock import MagicMock, patch
import pytest
from config import MAX_CHUNK_BYTES
from services.audio import extraire_code_audio, generer_audio_mp3
from services.translator import (
    ErreurTraduction,
    _traduire_sans_cache,
    decouper_texte_utf8,
    verifier_reponse_quota,
)


def test_decoupage_2000_caracteres_multilingue_utf8():
    """
    Verifies that a 2000-character text in multi-byte scripts (Russian, Arabic, Chinese)
    is split into chunks <= 450 UTF-8 bytes and reassembled in the exact order.
    """
    echantillons = [
        ("Russian", "Привет мир, это тест перевода длинного текста. "),
        ("Arabic", "مرحبا بالعالم هذا اختبار لترجمة نص طويل جدا. "),
        ("Chinese", "人工智能非常棒，我正在构建一个伟大的翻译项目。"),
    ]

    for nom_langue, phrase_base in echantillons:
        repetitions = (2000 // len(phrase_base)) + 2
        texte_2000 = (phrase_base * repetitions)[:2000]
        assert len(texte_2000) == 2000

        morceaux = decouper_texte_utf8(texte_2000, max_bytes=MAX_CHUNK_BYTES)
        assert len(morceaux) > 1, f"{nom_langue} text should be split into multiple chunks."

        for idx, morceau in enumerate(morceaux):
            taille_octets = len(morceau.encode("utf-8"))
            assert taille_octets <= MAX_CHUNK_BYTES, (
                f"Chunk {idx} in {nom_langue} is {taille_octets} bytes (> {MAX_CHUNK_BYTES})."
            )

        original_sans_espace = "".join(texte_2000.split())
        reassemble_sans_espace = "".join("".join(morceaux).split())
        assert reassemble_sans_espace == original_sans_espace


def test_detection_quota_mymemory():
    """Verifies that a MyMemory quota warning response is converted into ErreurTraduction."""
    fausse_traduction_quota = (
        "MYMEMORY WARNING: YOU USED ALL AVAILABLE FREE TRANSLATIONS FOR TODAY. "
        "NEXT AVAILABLE IN 14 HOURS 22 MINUTES 10 SECONDS"
    )
    with pytest.raises(ErreurTraduction) as exc_info:
        verifier_reponse_quota(fausse_traduction_quota)

    assert "quota" in str(exc_info.value).lower()


def test_refus_texte_vide_et_langues_identiques():
    """Verifies clean rejection of empty input text or identical source/target languages."""
    with pytest.raises(ErreurTraduction, match="enter some text"):
        _traduire_sans_cache("   ", "fr-FR", "en-US")

    with pytest.raises(ErreurTraduction, match="identical"):
        _traduire_sans_cache("Bonjour tout le monde", "fr-FR", "fr-FR")


@patch("services.translator.MyMemoryTranslator")
def test_assemblage_traduction_avec_mock(mock_translator_cls):
    """Verifies that chunks are translated in order and reassembled without real network calls."""
    instance = MagicMock()
    instance.translate.side_effect = ["Hello world.", "How are you?"]
    mock_translator_cls.return_value = instance

    with patch(
        "services.translator.decouper_texte_utf8",
        return_value=["Bonjour le monde.", "Comment ça va ?"],
    ):
        resultat = _traduire_sans_cache(
            "Bonjour le monde. Comment ça va ?", "fr-FR", "en-US"
        )

    assert resultat == "Hello world. How are you?"
    assert instance.translate.call_count == 2


def test_code_audio_exception_chinois():
    """Verifies the 2-letter gTTS language code extraction rule except for zh-CN."""
    assert extraire_code_audio("en-US") == "en"
    assert extraire_code_audio("fr-FR") == "fr"
    assert extraire_code_audio("zh-CN") == "zh-CN"


@patch("services.audio.gTTS")
def test_repli_audio_en_cas_de_panne(mock_gtts):
    """Verifies that a gTTS crash does not raise an unhandled exception."""
    mock_gtts.side_effect = RuntimeError("Network unreachable")
    audio_bytes, msg_erreur = generer_audio_mp3("Hello", "en-US")

    assert audio_bytes is None
    assert msg_erreur is not None
    assert "unavailable" in msg_erreur.lower()
