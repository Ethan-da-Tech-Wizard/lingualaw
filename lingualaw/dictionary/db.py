"""Offline SQLite FTS5 bidirectional dictionary engine."""

from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any, Iterable

from lingualaw.dictionary.starter_lexicon import STARTER_LEXICON
from lingualaw.transliterate.devanagari import detect_script, roman_to_devanagari

DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "dictionary.db"

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_lang TEXT NOT NULL,
    target_lang TEXT NOT NULL,
    word TEXT NOT NULL,
    roman TEXT NOT NULL DEFAULT '',
    ascii_roman TEXT NOT NULL DEFAULT '',
    ipa TEXT NOT NULL DEFAULT '',
    pos TEXT NOT NULL DEFAULT '',
    gender TEXT NOT NULL DEFAULT 'n/a',
    glosses_json TEXT NOT NULL DEFAULT '[]',
    examples_json TEXT NOT NULL DEFAULT '[]',
    origin TEXT NOT NULL DEFAULT 'core'
);

CREATE INDEX IF NOT EXISTS idx_entries_word ON entries(word);
CREATE INDEX IF NOT EXISTS idx_entries_roman ON entries(roman COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_entries_source_lang ON entries(source_lang);
CREATE INDEX IF NOT EXISTS idx_entries_origin ON entries(origin);

CREATE VIRTUAL TABLE IF NOT EXISTS entries_fts USING fts5(
    word,
    roman,
    ascii_roman,
    glosses_text,
    tokenize='unicode61 remove_diacritics 0'
);
"""


def normalize_ascii_roman(text: str) -> str:
    """Fold diacritics and repeated vowels into a forgiving ASCII search string."""
    if not text:
        return ""
    decomposed = unicodedata.normalize("NFKD", text)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    lower = stripped.lower().strip()
    collapsed = (
        lower.replace("aa", "a")
        .replace("ee", "i")
        .replace("ii", "i")
        .replace("oo", "u")
        .replace("uu", "u")
    )
    if collapsed != lower:
        return f"{lower} {collapsed}"
    return lower


def _sanitize_fts_query(query: str, prefix: bool = True) -> str:
    """Convert raw user text into a safe FTS5 MATCH expression."""
    tokens = re.findall(r"[\w\u0900-\u097F]+", query, flags=re.UNICODE)
    if not tokens:
        return ""
    parts: list[str] = []
    for tok in tokens:
        escaped = tok.replace('"', '""')
        if prefix:
            parts.append(f'"{escaped}"*')
        else:
            parts.append(f'"{escaped}"')
    return " AND ".join(parts)


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    try:
        glosses = json.loads(row["glosses_json"])
    except (TypeError, ValueError):
        glosses = []
    try:
        examples = json.loads(row["examples_json"])
    except (TypeError, ValueError):
        examples = []
    return {
        "id": row["id"],
        "source_lang": row["source_lang"],
        "target_lang": row["target_lang"],
        "word": row["word"],
        "roman": row["roman"],
        "ascii_roman": row["ascii_roman"],
        "ipa": row["ipa"],
        "pos": row["pos"],
        "gender": row["gender"],
        "glosses": glosses,
        "examples": examples,
        "origin": row["origin"],
    }


class DictionaryDB:
    """SQLite FTS5 offline dictionary with Devanagari, Romanized, and English lookup."""

    def __init__(self, db_path: Path | str | None = None, auto_seed: bool = True) -> None:
        self.db_path = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        if auto_seed and self._count_entries() == 0:
            self.insert_entries(STARTER_LEXICON)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA_SQL)

    def _count_entries(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM entries").fetchone()
            return int(row["cnt"]) if row else 0

    def clear(self) -> None:
        """Delete all entries and FTS rows."""
        with self._connect() as conn:
            conn.execute("DELETE FROM entries")
            conn.execute("DELETE FROM entries_fts")
            conn.commit()

    def insert_entries(self, entries: Iterable[dict[str, Any]], rebuild_index: bool = True) -> int:
        """Bulk insert dictionary entries in a single transaction and index into FTS5."""
        inserted = 0
        with self._connect() as conn:
            cur = conn.cursor()
            for item in entries:
                glosses = item.get("glosses") or []
                examples = item.get("examples") or []
                roman = str(item.get("roman") or "").strip()
                ascii_roman = str(item.get("ascii_roman") or "").strip()
                if not ascii_roman and roman:
                    ascii_roman = normalize_ascii_roman(roman)

                cur.execute(
                    """
                    INSERT INTO entries (
                        source_lang, target_lang, word, roman, ascii_roman,
                        ipa, pos, gender, glosses_json, examples_json, origin
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(item.get("source_lang") or "hi"),
                        str(item.get("target_lang") or "en"),
                        str(item.get("word") or "").strip(),
                        roman,
                        ascii_roman,
                        str(item.get("ipa") or "").strip(),
                        str(item.get("pos") or "").strip(),
                        str(item.get("gender") or "n/a").strip(),
                        json.dumps(glosses, ensure_ascii=False),
                        json.dumps(examples, ensure_ascii=False),
                        str(item.get("origin") or "core").strip(),
                    ),
                )
                row_id = cur.lastrowid
                if not rebuild_index:
                    glosses_text = " ; ".join(str(g) for g in glosses)
                    cur.execute(
                        """
                        INSERT INTO entries_fts (rowid, word, roman, ascii_roman, glosses_text)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            row_id,
                            str(item.get("word") or "").strip(),
                            roman,
                            ascii_roman,
                            glosses_text,
                        ),
                    )
                inserted += 1

            if rebuild_index:
                self._rebuild_fts_in_conn(conn)
            conn.commit()
        return inserted

    def rebuild_fts(self) -> None:
        """Rebuild the FTS5 index cleanly from `entries`."""
        with self._connect() as conn:
            self._rebuild_fts_in_conn(conn)
            conn.commit()

    @staticmethod
    def _rebuild_fts_in_conn(conn: sqlite3.Connection) -> None:
        conn.execute("DELETE FROM entries_fts")
        rows = conn.execute(
            "SELECT id, word, roman, ascii_roman, glosses_json FROM entries"
        ).fetchall()
        fts_rows = []
        for row in rows:
            try:
                glosses = json.loads(row["glosses_json"])
            except (TypeError, ValueError):
                glosses = []
            glosses_text = " ; ".join(str(g) for g in glosses)
            fts_rows.append(
                (row["id"], row["word"], row["roman"], row["ascii_roman"], glosses_text)
            )
        conn.executemany(
            """
            INSERT INTO entries_fts (rowid, word, roman, ascii_roman, glosses_text)
            VALUES (?, ?, ?, ?, ?)
            """,
            fts_rows,
        )

    def search(
        self,
        query: str,
        source_lang: str = "any",
        limit: int = 25,
    ) -> list[dict[str, Any]]:
        """Search dictionary entries across Devanagari, Romanized/Hinglish, and English.

        Ranks exact matches first, then prefix matches, then FTS5 matches.
        """
        q = query.strip()
        if not q or limit <= 0:
            return []

        q_lower = q.lower()
        q_ascii = normalize_ascii_roman(q).split(" ")[0]
        script = detect_script(q)
        dev_candidate = ""
        if script == "latin":
            dev_candidate = roman_to_devanagari(q).get("devanagari", "").strip()

        lang_filter_sql = ""
        lang_params: list[Any] = []
        if source_lang and source_lang.lower() != "any":
            lang_filter_sql = " AND e.source_lang = ?"
            lang_params.append(source_lang.lower())

        candidates: dict[int, tuple[tuple[int, int, int, int], dict[str, Any]]] = {}

        def _register(row: sqlite3.Row, tier: int, fts_order: int = 0) -> None:
            entry = _row_to_dict(row)
            eid = entry["id"]
            origin_rank = 0 if entry["origin"] == "core" else 1
            word_len = len(entry["word"])
            score = (tier, origin_rank, fts_order, word_len)
            prev = candidates.get(eid)
            if prev is None or score < prev[0]:
                candidates[eid] = (score, entry)

        with self._connect() as conn:
            # 1) Exact matches on word, roman, ascii_roman token, or transliterated Devanagari
            exact_sql = f"""
                SELECT e.*
                FROM entries e
                WHERE (
                    e.word = ?
                    OR LOWER(e.roman) = ?
                    OR (' ' || LOWER(e.ascii_roman) || ' ') LIKE ?
                    OR (? != '' AND e.word = ?)
                )
                {lang_filter_sql}
                LIMIT ?
            """
            exact_params: list[Any] = [
                q,
                q_lower,
                f"% {q_ascii} %",
                dev_candidate,
                dev_candidate,
                *lang_params,
                limit * 3,
            ]
            for row in conn.execute(exact_sql, exact_params).fetchall():
                _register(row, tier=0)

            # 2) Prefix matches on word, roman, ascii_roman
            prefix_sql = f"""
                SELECT e.*
                FROM entries e
                WHERE (
                    e.word LIKE ?
                    OR LOWER(e.roman) LIKE ?
                    OR LOWER(e.ascii_roman) LIKE ?
                    OR (? != '' AND e.word LIKE ?)
                )
                {lang_filter_sql}
                LIMIT ?
            """
            prefix_params: list[Any] = [
                f"{q}%",
                f"{q_lower}%",
                f"{q_ascii}%",
                dev_candidate,
                f"{dev_candidate}%",
                *lang_params,
                limit * 3,
            ]
            for row in conn.execute(prefix_sql, prefix_params).fetchall():
                _register(row, tier=1)

            # 3) FTS5 full-text search (covers English glosses, multi-word phrases, roman, Devanagari)
            fts_queries = []
            primary_fts = _sanitize_fts_query(q, prefix=True)
            if primary_fts:
                fts_queries.append(primary_fts)
            if q_ascii and q_ascii != q_lower:
                ascii_fts = _sanitize_fts_query(q_ascii, prefix=True)
                if ascii_fts and ascii_fts not in fts_queries:
                    fts_queries.append(ascii_fts)
            if dev_candidate and dev_candidate != q:
                dev_fts = _sanitize_fts_query(dev_candidate, prefix=True)
                if dev_fts and dev_fts not in fts_queries:
                    fts_queries.append(dev_fts)

            for fts_q in fts_queries:
                fts_sql = f"""
                    SELECT e.*, bm25(entries_fts) AS rank
                    FROM entries_fts
                    JOIN entries e ON e.id = entries_fts.rowid
                    WHERE entries_fts MATCH ?
                    {lang_filter_sql}
                    ORDER BY rank
                    LIMIT ?
                """
                try:
                    rows = conn.execute(fts_sql, [fts_q, *lang_params, limit * 4]).fetchall()
                except sqlite3.OperationalError:
                    rows = []

                for idx, row in enumerate(rows):
                    entry = _row_to_dict(row)
                    # Promote exact or prefix English gloss matches cleanly
                    glosses_lower = [str(g).strip().lower() for g in entry["glosses"]]
                    if any(g == q_lower for g in glosses_lower):
                        tier = 0
                    elif any(
                        g.startswith(q_lower + " ")
                        or g.startswith(q_lower + "(")
                        or g.startswith("to " + q_lower) and (len(g) == len(q_lower) + 3 or g[len(q_lower) + 3] in " (,")
                        or g.startswith(q_lower)
                        for g in glosses_lower
                    ):
                        tier = 1
                    else:
                        tier = 2
                    _register(row, tier=tier, fts_order=idx)

        ordered = sorted(candidates.values(), key=lambda pair: pair[0])
        return [entry for _, entry in ordered[:limit]]

    def stats(self) -> dict[str, Any]:
        """Return summary statistics about the indexed dictionary."""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) AS cnt FROM entries").fetchone()["cnt"]
            origin_rows = conn.execute(
                "SELECT origin, COUNT(*) AS cnt FROM entries GROUP BY origin ORDER BY cnt DESC"
            ).fetchall()
            lang_rows = conn.execute(
                "SELECT source_lang, target_lang, COUNT(*) AS cnt "
                "FROM entries GROUP BY source_lang, target_lang ORDER BY cnt DESC"
            ).fetchall()

        sources = {row["origin"]: int(row["cnt"]) for row in origin_rows}
        languages = sorted(
            {row["source_lang"] for row in lang_rows} | {row["target_lang"] for row in lang_rows}
        )
        pairs = [
            {
                "source_lang": row["source_lang"],
                "target_lang": row["target_lang"],
                "count": int(row["cnt"]),
            }
            for row in lang_rows
        ]
        return {
            "total_entries": int(total),
            "sources": sources,
            "languages": languages,
            "pairs": pairs,
            "db_path": str(self.db_path),
        }
