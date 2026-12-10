"""Unit tests for LanguageRegistry, Devanagari transliterator, and SQLite FTS5 DictionaryDB."""

from __future__ import annotations

import gzip
import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from lingualaw.core.registry import LanguageRegistry
from lingualaw.dictionary.db import DictionaryDB
from lingualaw.dictionary.starter_lexicon import STARTER_LEXICON
from lingualaw.transliterate.devanagari import (
    detect_script,
    devanagari_to_roman,
    roman_to_devanagari,
)
from scripts.build_dictionary import build_dictionary


class TestTransliteration(unittest.TestCase):
    def test_common_words_and_nasals(self) -> None:
        cases = {
            "namaste": "नमस्ते",
            "main": "मैं",
            "hain": "हैं",
            "hoon": "हूँ",
            "hun": "हूँ",
            "nahin": "नहीं",
            "nahi": "नहीं",
            "haan": "हाँ",
            "han": "हाँ",
            "hindi": "हिंदी",
            "dhanyavaad": "धन्यवाद",
            "dhanyawad": "धन्यवाद",
            "kya": "क्या",
            "kyaa": "क्या",
            "aap": "आप",
            "tum": "तुम",
            "mera": "मेरा",
            "meri": "मेरी",
            "paani": "पानी",
            "pani": "पानी",
            "khaana": "खाना",
            "khana": "खाना",
            "shukriya": "शुक्रिया",
        }
        for roman, expected in cases.items():
            result = roman_to_devanagari(roman)
            self.assertEqual(
                result["devanagari"],
                expected,
                f"Expected '{roman}' -> '{expected}', got '{result['devanagari']}'",
            )
            self.assertIsInstance(result["syllables"], list)
            self.assertGreater(len(result["syllables"]), 0)
            for syl in result["syllables"]:
                self.assertIn("roman", syl)
                self.assertIn("devanagari", syl)
                self.assertIn("hint", syl)

    def test_consonant_clusters_and_vowels(self) -> None:
        self.assertEqual(roman_to_devanagari("prem")["devanagari"], "प्रेम")
        self.assertEqual(roman_to_devanagari("dost")["devanagari"], "दोस्त")
        self.assertEqual(roman_to_devanagari("ri")["devanagari"], "ऋ")
        self.assertEqual(roman_to_devanagari("a aa i ee u oo e ai o au")["devanagari"], "अ आ इ ई उ ऊ ए ऐ ओ औ")
        self.assertEqual(roman_to_devanagari("ksha")["devanagari"], "क्षा")
        self.assertEqual(roman_to_devanagari("gyan")["devanagari"], "ज्ञन")
        self.assertEqual(roman_to_devanagari("tra")["devanagari"], "त्रा")

    def test_sentence_transliteration(self) -> None:
        res = roman_to_devanagari("namaste, mera naam paani hai.")
        self.assertEqual(res["devanagari"], "नमस्ते, मेरा नाम पानी है।")

    def test_devanagari_to_roman_and_roundtrip(self) -> None:
        self.assertEqual(devanagari_to_roman("नमस्ते"), "namaste")
        self.assertEqual(devanagari_to_roman("भारत"), "bharat")
        self.assertEqual(devanagari_to_roman("पानी"), "paani")
        self.assertEqual(devanagari_to_roman("धन्यवाद"), "dhanyavaad")
        self.assertEqual(devanagari_to_roman("क्या"), "kya")
        self.assertEqual(devanagari_to_roman("प्रेम"), "prem")
        self.assertEqual(devanagari_to_roman("नमस्ते भारत"), "namaste bharat")

        # Roundtrip check on key words
        for word in ("namaste", "main", "kya", "paani", "dhanyavaad", "mera", "meri"):
            dev = roman_to_devanagari(word)["devanagari"]
            back = devanagari_to_roman(dev)
            self.assertEqual(back, word)

    def test_detect_script(self) -> None:
        self.assertEqual(detect_script("नमस्ते"), "devanagari")
        self.assertEqual(detect_script("namaste"), "latin")
        self.assertEqual(detect_script("namaste नमस्ते"), "mixed")
        self.assertEqual(detect_script("12345"), "latin")


class TestLanguageRegistry(unittest.TestCase):
    def test_builtin_packs(self) -> None:
        reg = LanguageRegistry()
        langs = reg.list_languages()
        codes = {lang["code"] for lang in langs}
        self.assertIn("en", codes)
        self.assertIn("hi", codes)

        en = reg.get_language("en")
        hi = reg.get_language("hi")
        self.assertIsNotNone(en)
        self.assertIsNotNone(hi)
        assert en is not None and hi is not None

        self.assertEqual(en["word_order"], "SVO")
        self.assertEqual(hi["word_order"], "SOV")
        self.assertFalse(en["has_transliteration"])
        self.assertTrue(hi["has_transliteration"])
        self.assertEqual(hi["direction"], "ltr")
        self.assertIn("hi", en["names"])
        self.assertIn("en", hi["names"])

    def test_ui_loading_and_fallback(self) -> None:
        reg = LanguageRegistry()
        en_ui = reg.get_ui("en")
        hi_ui = reg.get_ui("hi")
        self.assertEqual(en_ui["nav"]["dictionary"], "Dictionary")
        self.assertEqual(hi_ui["nav"]["dictionary"], "शब्दकोश")
        self.assertEqual(hi_ui["nav"]["crash_course"], "क्रैश कोर्स")
        self.assertEqual(hi_ui["nav"]["offline_chat"], "ऑफ़लाइन चैट")

        # Unknown language falls back cleanly to English
        fallback_ui = reg.get_ui("fr")
        self.assertEqual(fallback_ui["nav"]["dictionary"], "Dictionary")

    def test_dynamic_discovery_with_partial_ui_and_course(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            packs_dir = Path(tmp) / "packs"
            (packs_dir / "langs" / "en").mkdir(parents=True)
            (packs_dir / "langs" / "es").mkdir(parents=True)
            (packs_dir / "courses" / "en-to-es").mkdir(parents=True)

            (packs_dir / "langs" / "en" / "meta.json").write_text(
                json.dumps({"code": "en", "native_name": "English"}), encoding="utf-8"
            )
            (packs_dir / "langs" / "en" / "ui.json").write_text(
                json.dumps({"nav": {"dictionary": "Dictionary", "typing_lab": "Typing Lab"}}),
                encoding="utf-8",
            )
            (packs_dir / "langs" / "es" / "meta.json").write_text(
                json.dumps({"code": "es", "native_name": "Español"}), encoding="utf-8"
            )
            (packs_dir / "langs" / "es" / "ui.json").write_text(
                json.dumps({"nav": {"dictionary": "Diccionario"}}), encoding="utf-8"
            )
            (packs_dir / "courses" / "en-to-es" / "course.json").write_text(
                json.dumps({"id": "en-to-es", "source_lang": "en", "target_lang": "es", "title": "Spanish 101"}),
                encoding="utf-8",
            )

            reg = LanguageRegistry(packs_dir=packs_dir)
            self.assertTrue(reg.has_language("es"))
            es_ui = reg.get_ui("es")
            self.assertEqual(es_ui["nav"]["dictionary"], "Diccionario")
            self.assertEqual(es_ui["nav"]["typing_lab"], "Typing Lab")

            courses = reg.list_courses(source_lang="en", target_lang="es")
            self.assertEqual(len(courses), 1)
            self.assertEqual(courses[0]["id"], "en-to-es")


class TestDictionaryDB(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmp.name) / "test_dictionary.db"
        self.db = DictionaryDB(db_path=self.db_path, auto_seed=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_starter_lexicon_size_and_stats(self) -> None:
        self.assertGreaterEqual(len(STARTER_LEXICON), 150)
        stats = self.db.stats()
        self.assertEqual(stats["total_entries"], len(STARTER_LEXICON))
        self.assertIn("core", stats["sources"])
        self.assertIn("hi", stats["languages"])
        self.assertIn("en", stats["languages"])

    def test_search_english(self) -> None:
        results = self.db.search("water")
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0]["word"], "पानी")
        self.assertEqual(results[0]["roman"], "paani")
        self.assertEqual(results[0]["gender"], "m")

        book_res = self.db.search("book")
        self.assertGreater(len(book_res), 0)
        self.assertEqual(book_res[0]["word"], "किताब")

    def test_search_devanagari(self) -> None:
        results = self.db.search("पानी")
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0]["word"], "पानी")
        self.assertIn("water", results[0]["glosses"])

        greet_res = self.db.search("नमस्ते")
        self.assertGreater(len(greet_res), 0)
        self.assertEqual(greet_res[0]["roman"], "namaste")

    def test_search_romanized_and_hinglish_variants(self) -> None:
        for q in ("paani", "pani"):
            results = self.db.search(q)
            self.assertGreater(len(results), 0, f"No results for '{q}'")
            self.assertEqual(results[0]["word"], "पानी")

        for q in ("dhanyavaad", "dhanyawad"):
            results = self.db.search(q)
            self.assertGreater(len(results), 0, f"No results for '{q}'")
            self.assertEqual(results[0]["word"], "धन्यवाद")

    def test_search_punctuation_safety(self) -> None:
        # Should never raise sqlite3.OperationalError on FTS5 special chars
        res = self.db.search("aap kaise hain?")
        self.assertGreater(len(res), 0)
        self.assertEqual(self.db.search('"" ??? ---'), [])

    def test_build_dictionary_with_synthetic_kaikki_dump(self) -> None:
        dump_path = Path(self._tmp.name) / "kaikki-hi.jsonl.gz"
        built_db_path = Path(self._tmp.name) / "built.db"

        records = [
            {
                "lang_code": "hi",
                "word": "सूरज",
                "pos": "noun",
                "forms": [{"form": "sūraj", "tags": ["romanization"]}],
                "sounds": [{"ipa": "/suː.ɾədʒ/"}],
                "tags": ["masculine"],
                "senses": [
                    {
                        "glosses": ["sun"],
                        "examples": [{"text": "सूरज चमक रहा है।", "english": "The sun is shining."}],
                    }
                ],
            },
            {
                # Duplicate of core entry (पानी, noun) -> should be deduplicated
                "lang_code": "hi",
                "word": "पानी",
                "pos": "noun",
                "senses": [{"glosses": ["water"]}],
            },
            {
                # Non-Hindi entry -> should be skipped
                "lang_code": "fr",
                "word": "soleil",
                "pos": "noun",
                "senses": [{"glosses": ["sun"]}],
            },
        ]
        with gzip.open(dump_path, "wt", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

        stats = build_dictionary(db_path=built_db_path, dump_path=dump_path, download=False)
        self.assertEqual(stats["sources"]["core"], len(STARTER_LEXICON))
        self.assertEqual(stats["sources"]["wiktionary"], 1)

        db = DictionaryDB(db_path=built_db_path, auto_seed=False)
        res = db.search("sun")
        self.assertGreater(len(res), 0)
        self.assertEqual(res[0]["word"], "सूरज")
        self.assertEqual(res[0]["gender"], "m")
        self.assertEqual(res[0]["origin"], "wiktionary")

        # Also searchable via ASCII romanization without diacritics
        res_rom = db.search("suraj")
        self.assertGreater(len(res_rom), 0)
        self.assertEqual(res_rom[0]["word"], "सूरज")


if __name__ == "__main__":
    unittest.main()
