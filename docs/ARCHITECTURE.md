# LinguaLaw Architecture

## Directory Layout

```text
lingualaw/
├── LICENSE                        # MIT License
├── ATTRIBUTIONS.md                # Open-source dataset & model licenses
├── README.md                      # Quickstart, features, adding languages
├── pyproject.toml                 # Python 3.12+ dependencies (uv-managed)
├── docs/
│   ├── ARCHITECTURE.md            # This file
│   └── DECISIONS.md               # Architectural Decision Records (ADRs)
├── packs/
│   ├── langs/
│   │   ├── en/                    # English language pack (meta, ui, laws)
│   │   └── hi/                    # Hindi language pack (meta, ui, laws)
│   └── courses/
│       └── en-to-hi/              # 1-Hour Hindi Crash Course for English Speakers
├── lingualaw/
│   ├── core/                      # Language pack registry & i18n loader
│   ├── transliterate/             # Phonetic Roman <-> Devanagari engine
│   ├── dictionary/                # SQLite FTS5 indexer & bidirectional search
│   ├── grammar/                   # Deterministic Grammar Law Engine & Sentence Builder
│   ├── translate/                 # Offline Argos Translate + fallback + Romanization
│   ├── chat/                      # One-Time-Key ephemeral E2EE room manager
│   └── api/                       # FastAPI REST + WebSocket server
├── web/static/                    # 100% offline, high-contrast accessible UI
├── scripts/
│   ├── build_dictionary.py        # Safe downloader & SQLite FTS5 indexer (Kaikki/Wiktionary)
│   └── install_models.py          # Safe offline Argos Translate model installer
├── data/                          # Local runtime DB & downloaded dumps (gitignored)
└── tests/                         # Pytest suite for every subsystem
```

## Universal Data Flow

```text
User Input (Any Script: Devanagari / Romanized / Latin)
   │
   ├──► Transliterator ──► Script Conversion + Phonetic Breakdown
   │
   ├──► Dictionary Engine (SQLite FTS5) ──► Bidirectional Word/Gloss/IPA/Gender Lookup
   │
   ├──► Grammar Law Engine (Deterministic) ──► Tokenize → Rule Checks → Law IDs + Auto-Fix
   │
   ├──► Offline Translator (Argos NMT + Dict Fallback) ──► Fluid Translation + Romanization
   │
   └──► Chat Engine (Same-Device OR One-Time-Key AES-GCM WS) ──► Live Bilingual Conversation
```

## Adding a New Language (e.g., Spanish `es` or Japanese `ja`)
1. Add `packs/langs/<iso>/{meta.json, ui.json, laws.json}`.
2. Add a Kaikki Wiktionary JSONL source entry in `scripts/build_dictionary.py`.
3. Register a deterministic validator in `lingualaw/grammar/registry.py`.
4. Install the Argos Translate language pair via `scripts/install_models.py`.
5. Optionally add directed crash courses under `packs/courses/<src>-to-<tgt>/`.
