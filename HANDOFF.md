# LinguaLaw Handoff

## TL;DR
- **`main` branch = WORKING app** (Python + local web UI). 93/93 tests passed. Run: `cd ~/lingualaw && git checkout main && .venv/bin/python -m lingualaw`, then open http://localhost:8765. This is the design you said you dislike, but it works.
- **`rust-native` branch = UNFINISHED migration** to a native desktop app. It does NOT build or run yet.

## What works (on `main`, and engines still present on `rust-native`)
- Offline dictionary: 39,052 entries (Kaikki/Wiktionary + core), SQLite FTS5 (`data/dictionary.db`, rebuild with `scripts/build_dictionary.py`)
- Roman <-> Devanagari transliteration (`lingualaw/transliterate/`)
- Bilingual Hindi/English Language Laws (`packs/langs/*/laws.json`) + deterministic grammar validator/auto-fix + sentence builder (`lingualaw/grammar/`)
- 1-hour Hindi crash course (`packs/courses/en-to-hi/course.json`)
- Offline Argos en<->hi translation (`scripts/install_models.py`)
- One-time-key E2EE chat (only on `main`; deleted on `rust-native`)

## State of the Rust rewrite (`rust-native`)
Done:
- Deleted the web UI, FastAPI server, and Python chat module
- `Cargo.toml` (iced 0.13, rusqlite, aes-gcm, pbkdf2, ...)
- `scripts/offline_translate_cli.py` (stdin/stdout translation bridge for Rust to call)

NOT done (no `src/*.rs` exists at all):
- Rust UI, dictionary reader, transliterator port, grammar-engine port
- Native chat (needs LAN TCP + AES-GCM; no localhost web server)
- `cargo build` has never been run. iced 0.14 is current on crates.io; I pinned 0.13 without testing.

## Honest gaps vs. your request
- The "scrape the 5 most popular frameworks, then the next 20" research did NOT happen. The browser subagent hit a Chrome remote-debugging timeout, then a quota limit (429, resets in ~83h). The framework pick (iced) is from one web search only.
- Nothing was verified on-screen. I have never seen the UI render.
- Hindi text shaping in iced is unverified. Noto Sans Devanagari is at /usr/share/fonts/noto/.

## Suggested next steps
1. Decide the framework (iced vs Slint vs others) after real comparison; tiny Devanagari hello-world in each.
2. Port the engines to Rust (or keep Python engines behind a subprocess as an interim step).
3. Delete `lingualaw/` Python + `pyproject.toml` once the Rust port passes equivalent tests.
