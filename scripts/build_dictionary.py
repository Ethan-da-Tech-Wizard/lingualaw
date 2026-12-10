#!/usr/bin/env python3
"""Safe offline dictionary builder for LinguaLaw (SQLite FTS5).

1. Always seeds `STARTER_LEXICON` (`origin="core"`).
2. If `data/kaikki-hi.jsonl.gz` exists (or `--download` is passed), streams the
   Kaikki.org Wiktionary Hindi dump line-by-line, extracts Devanagari headwords,
   romanization, IPA, POS, grammatical gender, English glosses, and examples,
   deduplicates, bulk-inserts into SQLite, and rebuilds the FTS5 index in a
   single transaction.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
import urllib.request
from pathlib import Path
from typing import Any, Iterator

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from lingualaw.dictionary.db import DEFAULT_DB_PATH, DictionaryDB, normalize_ascii_roman
from lingualaw.dictionary.starter_lexicon import STARTER_LEXICON
from lingualaw.transliterate.devanagari import detect_script, devanagari_to_roman

KAIKKI_HI_URL = "https://kaikki.org/dictionary/Hindi/kaikki.org-dictionary-Hindi.jsonl.gz"
DEFAULT_DUMP_PATH = PROJECT_ROOT / "data" / "kaikki-hi.jsonl.gz"


def download_kaikki_dump(url: str, dest: Path) -> None:
    """Safely stream-download the Kaikki gzipped JSONL dump to `dest` via atomic rename."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = dest.with_suffix(dest.suffix + ".part")
    print(f"Downloading {url} -> {dest} ...")
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "LinguaLaw-Offline-DictBuilder/0.1 (+https://kaikki.org)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp, tmp_path.open("wb") as out:
            total = 0
            while True:
                chunk = resp.read(1024 * 256)
                if not chunk:
                    break
                out.write(chunk)
                total += len(chunk)
        tmp_path.replace(dest)
        print(f"Downloaded {total / (1024 * 1024):.2f} MB to {dest}")
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise


def _extract_romanization(record: dict[str, Any], word: str) -> str:
    """Extract romanization from Kaikki `forms` or fall back to `devanagari_to_roman`."""
    for form in record.get("forms") or []:
        tags = form.get("tags") or []
        if "romanization" in tags:
            val = str(form.get("form") or "").strip()
            if val:
                return val
    return devanagari_to_roman(word)


def _extract_ipa(record: dict[str, Any]) -> str:
    """Extract the first IPA transcription from Kaikki `sounds`."""
    for sound in record.get("sounds") or []:
        ipa = str(sound.get("ipa") or "").strip()
        if ipa:
            return ipa
    return ""


def _extract_gender(record: dict[str, Any]) -> str:
    """Extract grammatical gender ('m', 'f', or 'n/a') from `tags` or `head_templates`."""
    tag_set: set[str] = set()
    for tag in record.get("tags") or []:
        tag_set.add(str(tag).lower())
    for sense in record.get("senses") or []:
        for tag in sense.get("tags") or []:
            tag_set.add(str(tag).lower())
    for ht in record.get("head_templates") or []:
        args = ht.get("args") or {}
        for k in ("g", "g1", "1", "2"):
            v = str(args.get(k) or "").strip().lower()
            if v in ("m", "m-in", "m-an", "masculine"):
                return "m"
            if v in ("f", "f-in", "f-an", "feminine"):
                return "f"
        expansion = str(ht.get("expansion") or "").lower()
        if " m " in f" {expansion} " or " masculine" in expansion:
            return "m"
        if " f " in f" {expansion} " or " feminine" in expansion:
            return "f"

    if "masculine" in tag_set:
        return "m"
    if "feminine" in tag_set:
        return "f"
    return "n/a"


def _extract_glosses_and_examples(record: dict[str, Any]) -> tuple[list[str], list[dict[str, str]]]:
    """Extract deduplicated English glosses and bilingual examples from `senses`."""
    glosses: list[str] = []
    seen_glosses: set[str] = set()
    examples: list[dict[str, str]] = []

    for sense in record.get("senses") or []:
        for gloss in sense.get("glosses") or []:
            g = str(gloss).strip()
            g_low = g.lower()
            if g and g_low not in seen_glosses:
                seen_glosses.add(g_low)
                glosses.append(g)
        for ex in sense.get("examples") or []:
            if len(examples) >= 3:
                break
            hi_text = str(ex.get("text") or "").strip()
            en_text = str(ex.get("english") or ex.get("translation") or "").strip()
            rom_text = str(ex.get("roman") or "").strip()
            if hi_text and en_text:
                if not rom_text:
                    rom_text = devanagari_to_roman(hi_text)
                examples.append({"hi": hi_text, "roman": rom_text, "en": en_text})

    return glosses[:8], examples


def iter_kaikki_hi_entries(dump_path: Path, max_entries: int | None = None) -> Iterator[dict[str, Any]]:
    """Stream-parse Kaikki Hindi JSONL.gz and yield normalized dictionary entries."""
    count = 0
    with gzip.open(dump_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue

            if record.get("lang_code") != "hi":
                continue

            word = str(record.get("word") or "").strip()
            if not word or detect_script(word) != "devanagari":
                continue

            glosses, examples = _extract_glosses_and_examples(record)
            if not glosses:
                continue

            roman = _extract_romanization(record, word)
            # Combine Kaikki romanization + algorithmic phonetic romanization for forgiving search
            algo_roman = devanagari_to_roman(word)
            ascii_tokens = []
            for candidate in (normalize_ascii_roman(roman), normalize_ascii_roman(algo_roman)):
                for tok in candidate.split():
                    if tok and tok not in ascii_tokens:
                        ascii_tokens.append(tok)

            yield {
                "source_lang": "hi",
                "target_lang": "en",
                "word": word,
                "roman": roman,
                "ascii_roman": " ".join(ascii_tokens),
                "ipa": _extract_ipa(record),
                "pos": str(record.get("pos") or "").strip().lower(),
                "gender": _extract_gender(record),
                "glosses": glosses,
                "examples": examples,
                "origin": "wiktionary",
            }
            count += 1
            if max_entries is not None and count >= max_entries:
                break


def build_dictionary(
    db_path: Path = DEFAULT_DB_PATH,
    dump_path: Path = DEFAULT_DUMP_PATH,
    download: bool = False,
    max_entries: int | None = None,
) -> dict[str, Any]:
    """Build or rebuild `dictionary.db` from starter lexicon + optional Kaikki dump."""
    if download and not dump_path.exists():
        download_kaikki_dump(KAIKKI_HI_URL, dump_path)

    db = DictionaryDB(db_path=db_path, auto_seed=False)
    db.clear()

    seen_keys: set[tuple[str, str, str]] = set()
    to_insert: list[dict[str, Any]] = []

    # 1) Always seed starter lexicon first (origin="core")
    for item in STARTER_LEXICON:
        key = (item["source_lang"], item["word"], item["pos"])
        if key not in seen_keys:
            seen_keys.add(key)
            to_insert.append(item)

    core_count = len(to_insert)

    # 2) Optionally stream Kaikki Hindi dump if present
    wiki_count = 0
    if dump_path.is_file():
        print(f"Streaming Kaikki dump from {dump_path} ...")
        for item in iter_kaikki_hi_entries(dump_path, max_entries=max_entries):
            key = (item["source_lang"], item["word"], item["pos"])
            if key in seen_keys:
                continue
            seen_keys.add(key)
            to_insert.append(item)
            wiki_count += 1

    print(f"Inserting {len(to_insert)} entries ({core_count} core, {wiki_count} wiktionary)...")
    db.insert_entries(to_insert, rebuild_index=True)
    stats = db.stats()
    print(f"Dictionary build complete: {stats['total_entries']} entries indexed at {stats['db_path']}")
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build LinguaLaw offline SQLite FTS5 dictionary.")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH, help="Output SQLite DB path")
    parser.add_argument("--dump-path", type=Path, default=DEFAULT_DUMP_PATH, help="Path to kaikki-hi.jsonl.gz")
    parser.add_argument("--download", action="store_true", help="Download Kaikki Hindi dump if missing")
    parser.add_argument("--max-entries", type=int, default=None, help="Optional cap on Wiktionary entries")
    args = parser.parse_args(argv)

    build_dictionary(
        db_path=args.db_path,
        dump_path=args.dump_path,
        download=args.download,
        max_entries=args.max_entries,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
