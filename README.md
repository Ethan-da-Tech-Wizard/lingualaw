# LinguaLaw

**100% Offline-First, Open-Source Universal Language Learning, Indexed Dictionary, Deterministic Grammar Law Engine & Encrypted Bilingual Chat.**

Built as a **language-agnostic platform** where any language pack can become the primary UI/operational language — starting with **English (`en`)** and **Hindi (`hi`)**, including the **1-Hour Hindi Crash Course (For English Speakers)**, and structured so any world language can be added cleanly.

---

## Core Features

1. **1-Hour Hindi Crash Course (*For English Speakers Learning Hindi*)**
   - 6 timed 10-minute modules (not boring school — practical reading, phonetic typing, SOV mental flip, survival phrases, action verbs, postpositions, and real dialogues).
   - 31 interactive phonetic typing drills with live Devanagari feedback.
   - Directed course-pack format (`packs/courses/<src>-to-<tgt>/`) ready for future language pairs (`hi-to-en`, `es-to-hi`, `en-to-ja`, etc.).

2. **Offline Indexed Bilingual Dictionary (39,000+ Entries)**
   - Built from open-source **Wiktionary / Kaikki.org** (`CC BY-SA 4.0`) + curated core lexicon.
   - Indexed locally in **SQLite FTS5** for sub-30ms offline search in **English**, **Devanagari** (`पानी`), or **Romanized/Hinglish** (`paani` / `pani`).

3. **Bilingual Language Laws (Grammar Rules in Both Languages)**
   - **12 Hindi Language Laws (`HI-LAW-01`–`HI-LAW-12`)** and **10 English Language Laws (`EN-LAW-01`–`EN-LAW-10`)**.
   - Every law is authored in **both English and Hindi** — read Hindi grammar laws in English or Hindi, and English grammar laws in Hindi or English (or side-by-side).

4. **Deterministic Grammar Validator & Bilingual Sentence Builder**
   - Literal rule-based parser and validator — **zero LLM hallucination**.
   - Detects SOV/SVO word order errors, subject–copula agreement (`मैं ... हूँ`), gender/number participles (`-ता/-ती/-ते`), oblique case before postpositions (`कमरा में` → `कमरे में`), possession agreement (`मेरा किताब` → `मेरी किताब`), English `be`/3rd-person `-s`/`a` vs `an`/do-support — and provides **1-click deterministic auto-fix**.
   - Interactive Sentence Structure Builder generates parallel valid Hindi (SOV) and English (SVO) sentences with slot-by-slot breakdowns and applied Law IDs.

5. **Phonetic Hindi Typing Lab**
   - Type Hindi phonetically on a standard English QWERTY keyboard with live Devanagari output and syllable-by-syllable breakdown, plus reverse Devanagari → phonetic Romanization.

6. **Offline Neural Translation & Two-Person Private Chat**
   - Powered by open-source **Argos Translate** (`en ↔ hi` CTranslate2/OpenNMT models) running 100% offline.
   - **Same-Device Split Chat**: Two speakers on one screen (with optional face-to-face flip mode).
   - **One-Time-Key Encrypted Stranger Chat**: Generates a single-use cryptographic key (`ROOMID:XXXX-XXXX-XXXX-XXXX`), locks after 2 participants, and encrypts every message client-side via **WebCrypto PBKDF2 + AES-256-GCM** over local Wi-Fi/hotspot — zero internet, zero accounts, zero cloud.

7. **Accessibility-First High-Contrast UI**
   - Large readable typography, A−/A+ text scaling, Dark/Light high-contrast themes, full keyboard/ARIA support, and live UI language switching (`English` ↔ `हिन्दी`).

---

## Quickstart (Arch Linux / Linux / macOS)

```bash
# 1. Clone & enter repo
git clone https://github.com/Ethan-da-Tech-Wizard/lingualaw.git && cd lingualaw

# 2. Create Python 3.12 virtual environment with uv
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python fastapi "uvicorn[standard]" pydantic httpx pytest argostranslate

# 3. Build the 39,000+ entry offline SQLite FTS5 dictionary (downloads 18 MB Kaikki/Wiktionary dump)
.venv/bin/python scripts/build_dictionary.py --download

# 4. Install offline Argos Translate neural models (en <-> hi)
.venv/bin/python scripts/install_models.py

# 5. Launch the 100% offline web app
.venv/bin/python -m lingualaw
# Open http://localhost:8765
```

---

## Running Tests

```bash
PYTHONPATH=. .venv/bin/pytest -v
```

---

## Documentation & Licenses

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — System design & how to add new languages
- [`docs/DECISIONS.md`](docs/DECISIONS.md) — Architectural Decision Records (ADRs)
- [`ATTRIBUTIONS.md`](ATTRIBUTIONS.md) — Open-source dataset & model licenses (MIT, CC BY-SA 4.0)
- [`LICENSE`](LICENSE) — MIT License
