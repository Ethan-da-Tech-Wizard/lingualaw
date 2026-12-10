# Open-Source Attributions & Data Licenses

LinguaLaw's source code is released under the **MIT License** (`LICENSE`).
All linguistic datasets and offline translation models are sourced strictly from verified open-source projects and remain under their respective licenses:

1. **Wiktionary / Kaikki.org Structured Hindi Dictionary**
   - **Source:** https://kaikki.org/dictionary/Hindi/ (`kaikki.org-dictionary-Hindi.jsonl.gz`)
   - **Extracted by:** `wiktextract` (Tatu Ylonen, LREC 2022) from English Wiktionary.
   - **License:** Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0) & GNU Free Documentation License (GFDL).
   - **Usage:** Indexed locally into SQLite FTS5 (`data/dictionary.db`) for 100% offline bilingual search (Devanagari, Romanized/phonetic, and English glosses). Raw/compiled data is downloaded locally via `scripts/build_dictionary.py` and excluded from git history to keep the repository lightweight.

2. **Argos Translate (OpenNMT / CTranslate2 Offline Models)**
   - **Source:** https://github.com/argosopentech/argos-translate
   - **Models:** `translate-en_hi` and `translate-hi_en`
   - **License:** MIT License / Apache-2.0 (models trained on open parallel corpora including OPUS/CCMatrix/Tatoeba).
   - **Usage:** Local offline neural machine translation for fluid bidirectional sentence translation and two-person chat.

3. **Self-Built Components (MIT License)**
   - **Devanagari Phonetic Transliteration Engine** (`lingualaw/transliterate/devanagari.py`) — pure-Python deterministic phonetic/ITRANS-friendly Roman-to-Devanagari and Devanagari-to-Roman engine with syllable breakdown.
   - **Deterministic Grammar Law & Sentence Validation Engine** (`lingualaw/grammar/`) — self-built rule-based parser, checker, and deterministic fixer with zero LLM hallucination.
   - **Bilingual Language Laws** (`packs/langs/hi/laws.json`, `packs/langs/en/laws.json`) — structured grammar rules authored in both English and Hindi.
   - **1-Hour Hindi Crash Course for English Speakers** (`packs/courses/en-to-hi/course.json`) — practical 60-minute curriculum and typing drills.
   - **One-Time-Key E2EE Local Chat** (`lingualaw/chat/` + WebCrypto AES-GCM) — zero-cloud, zero-account, ephemeral encrypted local/LAN relay.
