# LinguaLaw — Architectural Decision Records (ADR Log)

This document records every major architectural decision made while building **LinguaLaw**, along with the rationale and trade-offs.

---

## ADR-001: Language-Agnostic Core (`packs/langs/<iso>/`)
- **Decision:** Never hardcode English or Hindi as the "host" or "foreign" language. Every language is a symmetric pack under `packs/langs/<iso>/` containing:
  - `meta.json`: ISO code, native name, localized names, script, direction (`ltr`/`rtl`), word order (`SOV`/`SVO`), font family.
  - `ui.json`: Full UI strings so ANY installed language can become the primary operational language of the app.
  - `laws.json`: Grammar rules ("Language Laws") with multilingual text blocks (`{"en": ..., "hi": ...}`) so any user can read any language's laws in their own language OR the target language.
- **Why:** The app must scale cleanly to all world languages and serve speakers of any native language equally (not an English-centric wrapper).

## ADR-002: Explicitly Labeled Language-Pair Courses (`packs/courses/<src>-to-<tgt>/`)
- **Decision:** Store courses by explicit directed pair (e.g., `packs/courses/en-to-hi/` labeled **"Hindi Crash Course — For English Speakers"**).
- **Why:** Teaching Hindi to an English speaker requires contrasting SVO vs SOV, explaining aspirated consonants (`क` vs `ख`), and mapping English phonetic habits. A Japanese speaker learning Hindi (`ja-to-hi`) already knows SOV! Directed course packs let every language pair be taught accurately.

## ADR-003: Real Open-Source Dictionary Indexed in Local SQLite FTS5
- **Decision:** Download the verified Kaikki.org Wiktionary Hindi JSONL dump (~18 MB compressed, CC-BY-SA 4.0) via a reproducible build script (`scripts/build_dictionary.py`) and index it into a single local SQLite FTS5 database (`data/dictionary.db`) with normalized Devanagari, Romanized/phonetic, ASCII-folded Hinglish, and English gloss columns.
- **Why:**
  - 100% offline, sub-millisecond search, zero external database daemon required.
  - Maximum linguistic accuracy (real Wiktionary headwords, IPA, gender `m`/`f`, POS, inflections, and glosses).
  - Reproducible: GitHub stays clean and small; anyone running `scripts/build_dictionary.py` rebuilds the exact offline index safely.
  - A curated high-frequency starter lexicon is also bundled in-repo so the app works immediately even before downloading the full 18 MB Wiktionary dump.

## ADR-004: Self-Built Deterministic Grammar & Sentence Validation Engine
- **Decision:** Build a deterministic, rule-based grammar checker and sentence builder (`lingualaw/grammar/`) rather than relying on an opaque LLM.
- **Why:**
  - LLMs can hallucinate grammar rules or give inconsistent verdicts.
  - A deterministic engine can inspect tokens, word order (SOV vs SVO), subject-copula agreement (`मैं ... हूँ`), gender/number participles (`-ता/-ती/-ते`), oblique case before postpositions (`लड़का` -> `लड़के ने`), ergative `ने`, and English SVO/agreement/articles — returning **exact violated Language Law IDs** and **deterministic auto-fixes**.
  - Designed with a pluggable per-language rule validator interface (`LanguageValidator`) so new languages (Spanish, Arabic, Japanese, etc.) can register their own deterministic law checkers.

## ADR-005: Self-Built Pure-Python & JS Devanagari Phonetic Transliteration
- **Decision:** Self-build a clean, deterministic phonetic transliteration engine (`lingualaw/transliterate/devanagari.py` + matching client-side JS) supporting intuitive English-keyboard phonetic typing (e.g., `namaste` -> `नमस्ते`, `kyaa haal hai` -> `क्या हाल है`, `main hindi seekh raha hoon` -> `मैं हिंदी सीख रहा हूँ`) plus exact Devanagari-to-Roman conversion.
- **Why:** Safer (zero untrusted native binaries), works identically offline in backend and browser with zero latency, and provides live syllable-by-syllable teaching feedback for the 1-hour crash course.

## ADR-006: Offline Neural Translation via Argos Translate + Dictionary Fallback
- **Decision:** Use **Argos Translate** (open-source OpenNMT/CTranslate2, MIT) with local `en->hi` and `hi->en` models for fluid offline sentence translation, with an automatic graceful fallback to our indexed dictionary/phrasebook if the neural models are not yet installed.
- **Why:** Runs 100% offline on CPU (or GPU within safe thermal limits), open-source, fluid full-sentence translation, and supports 30+ languages as LinguaLaw expands.

## ADR-007: Two-Person Chat — Same-Device + One-Time-Key E2EE Local Relay
- **Decision:** Support two offline-capable conversation modes:
  1. **Same-Device Split Chat:** Two speakers share one screen (normal or flipped face-to-face mode), typing in their own language with instant offline translation + Romanization.
  2. **One-Time Key Encrypted Stranger Chat:** Generates a single-use cryptographic session key (128-bit random token formatted as an easy-to-share code). Joining consumes the one-time invite slot (max 2 participants, room auto-destructs when closed or expired). Messages are encrypted client-side with **WebCrypto PBKDF2 + AES-256-GCM** before touching the local WebSocket relay — works over local Wi-Fi / phone hotspot with **zero internet** and **zero accounts**.
- **Why:** Lets two strangers talk privately in their own languages without sharing phone numbers, accounts, or trusting any cloud server.

## ADR-008: Local Web App Stack (FastAPI + Vanilla High-Contrast HTML/CSS/JS)
- **Decision:** Python 3.12 + FastAPI + SQLite FTS5 backend serving a zero-build, zero-CDN, high-contrast, accessibility-first frontend (`web/static/`).
- **Why:**
  - Works 100% offline with zero external CDN fonts/scripts.
  - Zero fragile Node build chain required to run locally on Arch Linux (or any OS).
  - High-contrast dark/light themes, large readable Devanagari & Latin typography, generous spacing to minimize eye strain.
