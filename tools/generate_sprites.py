"""
Pixel-Art Sprite Generator (16x16 upscaled to 96x96 via NEAREST resampling) using Pillow.
Original Character: Kobo, Technical Polyglot Companion (Neo-Brutalist Blueprint palette).
Customize the RGBA constants at the top of this file to modify Kobo's appearance.
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple
from PIL import Image

# --- 1. CONFIGURABLE PALETTE (Blueprint Cobalt & Amber Edition) ---
COULEUR_FOND: Optional[Tuple[int, int, int, int]] = (0, 0, 0, 0)  # Transparent
COULEUR_CHEVEUX = (17, 24, 39, 255)      # Ink Black (#111827)
COULEUR_PEAU = (198, 134, 66, 255)       # Warm Skin Tone
COULEUR_VISIERE = (15, 82, 204, 255)     # Cobalt Engineering Blue (#0F52CC)
COULEUR_CASQUE = (244, 197, 99, 255)     # Warm Amber Badge (#F4C563)
COULEUR_VESTE = (15, 82, 204, 255)      # Cobalt Blue Jacket (#0F52CC)
COULEUR_OEIL = (17, 24, 39, 255)         # Dark Ink
COULEUR_BLANC = (255, 255, 255, 255)     # Pure White
COULEUR_ALERTE = (220, 38, 38, 255)      # Error Crimson

PALETTE: Dict[str, Optional[Tuple[int, int, int, int]]] = {
    ".": COULEUR_FOND,
    "H": COULEUR_CHEVEUX,
    "S": COULEUR_PEAU,
    "V": COULEUR_VISIERE,
    "C": COULEUR_CASQUE,
    "J": COULEUR_VESTE,
    "W": COULEUR_BLANC,
    "E": COULEUR_OEIL,
    "R": COULEUR_ALERTE,
}

# --- 2. 16x16 PIXEL MATRICES FOR THE 6 STATES ---
SPRITES_16X16: Dict[str, List[str]] = {
    "accueil": [
        "....HHHHHHHH....",
        "...HHHHHHHHHH...",
        "..HHHHHHHHHHHH..",
        "..CCSSSSSSSSCC..",
        "..CCVVVVVVVVCC..",
        "..CCVWWVVWWVCC..",
        "..CCSSSSSSSSCC..",
        "...SSSSSSSSSS...",
        "...SSSWWWWSSS...",
        "....SSSSSSSS....",
        ".....SSSSSS.....",
        "...JJJJWWJJJJ...",
        "..JJJJJWWJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "...JJJJJJJJJJ...",
    ],
    "reflexion": [
        "....HHHHHHHH...C",
        "...HHHHHHHHHH.CC",
        "..HHHHHHHHHHHH..",
        "..CCSSSSSSSSCC..",
        "..CCVVVVVVVVCC..",
        "..CCVVWWVVWWCC..",
        "..CCSSSSSSSSCC..",
        "...SSSSSSSSSS...",
        "...SSSSWWSSSS...",
        "....SSSSSSSS....",
        ".....SSSSSS.....",
        "...JJJJWWJJJJ...",
        "..JJJJJWWJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "...JJJJJJJJJJ...",
    ],
    "parle": [
        "....HHHHHHHH....",
        "...HHHHHHHHHH...",
        "..HHHHHHHHHHHH..",
        "..CCSSSSSSSSCC..",
        "..CCVVVVVVVVCC..",
        "..CCVWWVVWWVCC..",
        "..CCSSSSSSSSCC..",
        "...SSSSSSSSSS...",
        "...SSSWEEWSSS...",
        "...SSSWEEWSSS...",
        ".....SSSSSS.....",
        "...JJJJWWJJJJ...",
        "..JJJJJWWJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "...JJJJJJJJJJ...",
    ],
    "content": [
        "....HHHHHHHH....",
        "...HHHHHHHHHH...",
        "..HHHHHHHHHHHH..",
        "..CCSSSSSSSSCC..",
        "..CCVVVVVVVVCC..",
        "..CCVWWVVWWVCC..",
        "..CCSSSSSSSSCC..",
        "...SSSSSSSSSS...",
        "...SSWWWWWWSS...",
        "....SWWWWWWS....",
        ".....SSSSSS.....",
        "...JJJJCCJJJJ...",
        "..JJJJJCCJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "...JJJJJJJJJJ...",
    ],
    "perplexe": [
        "....HHHHHHHH..CC",
        "...HHHHHHHHHH..C",
        "..HHHHHHHHHHHH..",
        "..CCSSSSSSSSCC..",
        "..CCVVVVVVVVCC..",
        "..CCVEEVVWWVCC..",
        "..CCSSSSSSSSCC..",
        "...SSSSSSSSSS...",
        "...SSSSWWSSSS...",
        "...SSSWSSWSSS...",
        ".....SSSSSS.....",
        "...JJJJWWJJJJ...",
        "..JJJJJWWJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "..JJJJJJJJJJJJ..",
        "...JJJJJJJJJJ...",
    ],
    "erreur": [
        "....HHHHHHHH....",
        "...HHHHHHHHHH...",
        "..HHHHHHHHHHHH..",
        "..RRSSSSSSSSRR..",
        "..RRVVVVVVVVRR..",
        "..RRVRRVVRRVRR..",
        "..RRSSSSSSSSRR..",
        "...SSSSSSSSSS...",
        "...SSSWWWWSSS...",
        "...SSWSSSSWSS...",
        ".....SSSSSS.....",
        "...RRRRWWRRRR...",
        "..RRRRRWWRRRRR..",
        "..RRRRRRRRRRRR..",
        "..RRRRRRRRRRRR..",
        "...RRRRRRRRRR...",
    ],
}


def generer_tous_les_sprites(dossier_sortie: Path, taille_finale: int = 96) -> Dict[str, Path]:
    """Generates the 6 PNG sprite files in `dossier_sortie` using NEAREST resampling."""
    dossier_sortie.mkdir(parents=True, exist_ok=True)
    chemins: Dict[str, Path] = {}

    for nom_etat, lignes in SPRITES_16X16.items():
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        pixels = img.load()
        for y, ligne in enumerate(lignes):
            for x, code in enumerate(ligne[:16]):
                couleur = PALETTE.get(code, COULEUR_FOND)
                if couleur is not None:
                    pixels[x, y] = couleur

        img_agrandie = img.resize((taille_finale, taille_finale), Image.Resampling.NEAREST)
        chemin_png = dossier_sortie / f"{nom_etat}.png"
        img_agrandie.save(chemin_png, format="PNG")
        chemins[nom_etat] = chemin_png

    return chemins


if __name__ == "__main__":
    racine = Path(__file__).resolve().parent.parent
    cible = racine / "assets" / "avatar"
    fichiers = generer_tous_les_sprites(cible)
    print(f"Generated {len(fichiers)} sprites in {cible}: {[p.name for p in fichiers.values()]}")
