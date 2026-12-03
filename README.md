# [01] Language Translation & Linguistic System

> **CodeAlpha AI Internship — Task 01 (Language Translation Tool)**
> Engineered by **Spidey — Data & AI Builder**

A modular **Python & Streamlit** web application designed with a **Neo-Brutalist Technical Blueprint** aesthetic (powder-blue canvas `#DCE9F9`, cobalt engineering blue `#0F52CC`, crisp white cards `#FFFFFF` with `2px` black borders `#111827` and `4px` hard offset shadows, geometric SVG line-art icons, and monospace index badges).

It extends the official CodeAlpha translation requirements into a complete **Translate -> Inspect -> Retain** workflow with in-memory MP3 speech synthesis, linguistic register & idiom analysis, and a vocabulary notebook supporting **Microsoft Word (`.docx`)** and **PDF (`.pdf`)** study sheets.

---

## Core Modules

### Module `[01]` — Translation Pipeline
- **10 Supported Languages**: English (`en-US`), French (`fr-FR`), Spanish (`es-ES`), German (`de-DE`), Italian (`it-IT`), Russian (`ru-RU`), Arabic (`ar-SA`), Hindi (`hi-IN`), Chinese (`zh-CN`), Japanese (`ja-JP`).
- **UTF-8 Byte-Level Sentence Chunking (`<= 450` bytes)**: Safely bypasses the MyMemory API 500-byte per-request payload limit for texts up to 2,000 characters, preventing truncation or crashes on multi-byte scripts (Cyrillic, Arabic, Devanagari, CJK).
- **Quota Exhaustion Interception**: Detects disguised MyMemory quota warnings (`MYMEMORY WARNING: YOU USED ALL AVAILABLE FREE TRANSLATIONS`) and raises a clean domain exception instead of displaying them as translations.
- **In-Memory Speech Synthesis (`gTTS` + `io.BytesIO`)**: Streams MP3 audio directly from RAM without writing temporary files to disk, handles the `zh-CN` exception, and isolates network failures so text translations always render even if audio is unreachable.
- **Instant Language Swap (`SWAP` via `on_click` callback)**, one-click clipboard copy (`st.code`), and `@st.cache_data` caching.

### Module `[02]` — Linguistic & Register Inspection
- Analyzes every translation across 4 dimensions: **Semantic Nuance**, **Formality Register (T-V distinction / politeness)**, **Natural Native Phrasing**, and **Pragmatic Usage Note**.
- **Mode B (Default Offline Engine — No API Key Required)**: Matches against **43 curated idiomatic expressions** in `data/expressions.json` and applies language-specific politeness heuristics (German `Sie/du`, Mandarin `您 nín / 你 nǐ`, Japanese `-masu/desu`, French `vous/tu`, Spanish `usted/tú`, Russian `Вы/ты`).
- **Mode A (Optional Generative AI Engine)**: Automatically activates if `GEMINI_API_KEY` (`gemini-2.5-flash`) or `GROQ_API_KEY` (`llama-3.3-70b-versatile`) is provided in `.env` or `.streamlit/secrets.toml`. Falls back silently to Mode B on timeout or network failure.

### Module `[03]` — Study Notebook & Flashcards (`.docx` & `.pdf`)
- **End-User Document Export & Import**: Rather than exposing raw JSON to end users, Module `[03]` exports a formatted **Microsoft Word (`.docx`) Study Sheet** containing a structured vocabulary table and re-imports vocabulary pairs directly from uploaded **Word (`.docx`)** or **PDF (`.pdf`)** study sheets.
- **Active Recall Flashcards**: Interactive front/back cards with on-demand MP3 pronunciation and `MASTERED` / `NEEDS REVIEW` status tracking.

### Pixel-Art Companion Agent (`Kobo`)
- **6 Original Procedural Sprites**: Generated via Pillow (`tools/generate_sprites.py`) from 16x16 pixel matrices upscaled to 96x96 with `Image.Resampling.NEAREST` (`accueil`, `reflexion`, `parle`, `content`, `perplexe`, `erreur`).
- Color palette is defined at the top of `tools/generate_sprites.py` for effortless customization.

---

## Project Architecture

```text
CodeAlpha_LanguageTranslation/
├── app.py                      # Streamlit entry point (English UI, 3 modules, session state)
├── config.py                   # Constants, 10-language ISO mapping, UTF-8 byte limits, sprite paths
├── services/
│   ├── translator.py           # UTF-8 <= 450-byte chunking, MyMemory API client, quota guard, cache
│   ├── audio.py                # In-memory gTTS MP3 generation (BytesIO) + isolated failure recovery
│   ├── explainer.py            # Hybrid linguistic analyzer (Mode A REST LLM + Mode B offline JSON)
│   └── notebook.py             # Study Notebook CRUD, Word (.docx) export/import, PDF (.pdf) extraction
├── ui/
│   ├── theme.py                # Neo-Brutalist Blueprint CSS + geometric line-art SVG icons
│   ├── avatar.py               # Pixel-art companion status bar and reactive messages
│   └── components.py           # Architectural header, translation card, register specs, flashcards
├── assets/avatar/              # 6 generated PNG sprites (accueil, reflexion, parle, content, perplexe, erreur)
├── tools/
│   └── generate_sprites.py     # Pillow pixel-art sprite generator with configurable palette
├── data/
│   └── expressions.json        # 43 curated FR/EN idiomatic expressions for offline Mode B
├── tests/
│   ├── test_step1_translator.py
│   └── test_steps_3_4_5.py
├── .streamlit/
│   └── config.toml             # Light Blueprint theme configuration (#DCE9F9, #0F52CC, #FFFFFF, #111827)
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation & Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Run automated unit tests
PYTHONPATH=. pytest -v

# Launch the Streamlit web application
streamlit run app.py
```

---

## Optional LLM Configuration (Mode A)

The application runs **100% offline without any API key** using Mode B. To enable dynamic LLM linguistic breakdowns (Mode A), set an environment variable or create `.streamlit/secrets.toml` (git-ignored):

```toml
# .streamlit/secrets.toml (Optional)
GEMINI_API_KEY = "your_google_ai_studio_key"
# or
GROQ_API_KEY = "your_groq_cloud_key"
```

| Provider (Mode A) | Model | Verified Free Tier Quota | Regional Availability |
| :--- | :--- | :--- | :--- |
| **Google AI Studio (Gemini)** | `gemini-2.5-flash` | Free tier available without credit card (15 RPM / 1,000 RPD on AI Studio free tier). | Available in Togo & internationally |
| **Groq Cloud** | `llama-3.3-70b-versatile` | Free developer tier (30 RPM / 1,000+ RPD). | Available in Togo & internationally |
