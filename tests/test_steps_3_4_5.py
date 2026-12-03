"""Unit tests for Steps 3, 4, and 5: avatar sprites, linguistic explainer, and DOCX/PDF/JSON notebook."""

from pathlib import Path
from unittest.mock import patch
import pytest
from services.explainer import charger_expressions_locales, expliquer
from services.notebook import (
    ErreurCarnet,
    ajouter_au_carnet,
    exporter_carnet_docx,
    exporter_carnet_json,
    importer_carnet_docx,
    importer_carnet_json,
    importer_document_carnet,
    supprimer_du_carnet,
)
from tools.generate_sprites import generer_tous_les_sprites


def test_generation_6_sprites_avatar(tmp_path: Path):
    """Verifies that all 6 pixel-art PNG sprites are generated with valid dimensions."""
    chemins = generer_tous_les_sprites(tmp_path, taille_finale=96)
    assert set(chemins.keys()) == {
        "accueil",
        "reflexion",
        "parle",
        "content",
        "perplexe",
        "erreur",
    }
    for chemin in chemins.values():
        assert chemin.exists()
        assert chemin.stat().st_size > 100


def test_dictionnaire_expressions_contient_au_moins_40_entrees():
    """Verifies that data/expressions.json contains at least 40 idiomatic expressions."""
    expressions = charger_expressions_locales()
    assert len(expressions) >= 40


def test_explainer_repli_mode_b_sans_cle_api(monkeypatch):
    """Verifies that without an API key, expliquer() returns a valid Mode B analysis with zero network calls."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with patch("services.explainer.requests.post") as mock_post:
        res_idiome = expliquer(
            "Il pleut des cordes aujourd'hui !",
            "It is raining cats and dogs today!",
            "French",
            "English",
        )
        assert mock_post.call_count == 0
        assert set(res_idiome.keys()) >= {
            "nuance",
            "registre",
            "variante_naturelle",
            "astuce",
        }
        assert "MODE B" in res_idiome["mode"]
        assert "ropes" in res_idiome["astuce"] or "cats and dogs" in res_idiome["variante_naturelle"]


def test_explainer_bascule_mode_b_si_llm_echoue(monkeypatch):
    """Verifies automatic fallback to Mode B if an API key is set but the network call fails."""
    monkeypatch.setenv("GEMINI_API_KEY", "fake_key_for_test")

    with patch("services.explainer.requests.post", side_effect=RuntimeError("Timeout API")):
        res = expliquer("Hello Sir, please wait.", "Bonjour Monsieur, veuillez patienter.", "English", "French")
        assert "MODE B" in res["mode"]
        assert "Formal" in res["registre"]


def test_carnet_export_import_docx_et_json():
    """Verifies round-trip export and re-import for both Word (.docx) Study Sheets and JSON."""
    carnet = []
    carnet = ajouter_au_carnet(
        carnet,
        texte_source="Break a leg!",
        traduction="Bonne chance !",
        langue_source="English",
        langue_cible="French",
        note="Theater idiom",
    )
    carnet = ajouter_au_carnet(
        carnet,
        texte_source="On the same page",
        traduction="Sur la même longueur d'onde",
        langue_source="English",
        langue_cible="French",
        note="Engineering alignment",
    )
    assert len(carnet) == 2

    # 1. Word (.docx) export & import round-trip
    docx_bytes = exporter_carnet_docx(carnet)
    assert len(docx_bytes) > 500
    carnet_depuis_docx = importer_carnet_docx(docx_bytes)
    assert len(carnet_depuis_docx) == 2
    assert carnet_depuis_docx[0]["texte_source"] == carnet[0]["texte_source"]
    assert carnet_depuis_docx[0]["traduction"] == carnet[0]["traduction"]
    assert carnet_depuis_docx[0]["note"] == carnet[0]["note"]

    # 2. JSON export & import round-trip
    json_str = exporter_carnet_json(carnet)
    carnet_reimporte = importer_carnet_json(json_str)
    assert carnet_reimporte == carnet

    # 3. Entry removal
    id_a_supprimer = carnet[0]["id"]
    carnet_reduit = supprimer_du_carnet(carnet, id_a_supprimer)
    assert len(carnet_reduit) == 1

    # 4. Invalid file rejection
    with pytest.raises(ErreurCarnet):
        importer_document_carnet("corrupted.docx", b"not_a_zip_docx")

    with pytest.raises(ErreurCarnet, match="valid JSON"):
        importer_carnet_json("{broken_json:")

    with pytest.raises(ErreurCarnet, match="incomplete"):
        importer_carnet_json('[{"id": "123", "texte_source": "Hello"}]')
