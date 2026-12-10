"""Comprehensive unit tests for Bilingual Language Laws, Grammar Engines, and Sentence Builder."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from lingualaw.grammar import (
    BuildSentenceRequest,
    EnglishGrammarEngine,
    GrammarEngineRegistry,
    HindiGrammarEngine,
    build_sentence,
    get_builder_options,
    validate_sentence,
)

ROOT = Path(__file__).resolve().parent.parent
HI_LAWS_PATH = ROOT / "packs" / "langs" / "hi" / "laws.json"
EN_LAWS_PATH = ROOT / "packs" / "langs" / "en" / "laws.json"

BILINGUAL_TEXT_FIELDS = (
    "title",
    "summary",
    "formula",
    "explanation",
    "common_mistake",
    "fix_rule",
)


# ---------------------------------------------------------------------------
# 1. Bilingual Language Law Packs JSON Integrity
# ---------------------------------------------------------------------------


def test_hindi_laws_pack_structure() -> None:
    laws = json.loads(HI_LAWS_PATH.read_text(encoding="utf-8"))
    assert len(laws) == 12
    expected_ids = [f"HI-LAW-{i:02d}" for i in range(1, 13)]
    assert [law["id"] for law in laws] == expected_ids

    for law in laws:
        assert law["lang"] == "hi"
        assert law["difficulty"] in (1, 2, 3)
        assert law["category"]
        for field in BILINGUAL_TEXT_FIELDS:
            assert isinstance(law[field], dict), f"{law['id']}.{field} must be bilingual dict"
            assert law[field].get("en", "").strip(), f"{law['id']}.{field}.en missing"
            assert law[field].get("hi", "").strip(), f"{law['id']}.{field}.hi missing"
        assert 2 <= len(law["examples"]) <= 4
        for ex in law["examples"]:
            for key in ("devanagari", "roman", "en", "breakdown"):
                assert ex.get(key, "").strip(), f"{law['id']} example missing {key}"


def test_english_laws_pack_structure() -> None:
    laws = json.loads(EN_LAWS_PATH.read_text(encoding="utf-8"))
    assert len(laws) == 10
    expected_ids = [f"EN-LAW-{i:02d}" for i in range(1, 11)]
    assert [law["id"] for law in laws] == expected_ids

    for law in laws:
        assert law["lang"] == "en"
        assert law["difficulty"] in (1, 2, 3)
        assert law["category"]
        for field in BILINGUAL_TEXT_FIELDS:
            assert isinstance(law[field], dict), f"{law['id']}.{field} must be bilingual dict"
            assert law[field].get("en", "").strip(), f"{law['id']}.{field}.en missing"
            assert law[field].get("hi", "").strip(), f"{law['id']}.{field}.hi missing"
        assert 2 <= len(law["examples"]) <= 4
        for ex in law["examples"]:
            for key in ("devanagari", "roman", "en", "breakdown"):
                assert ex.get(key, "").strip(), f"{law['id']} example missing {key}"


# ---------------------------------------------------------------------------
# 2. Hindi Deterministic Grammar Engine Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "sentence",
    [
        "मैं खुश हूँ।",
        "आप कैसे हैं?",
        "तुम अच्छे हो।",
        "मैं सेब खाता हूँ।",
        "वह लड़की किताब पढ़ती है।",
        "हम हिंदी सीख रहे हैं।",
        "लड़के ने सेब खाया।",
        "मैं कमरे में हूँ।",
        "मैं चाय नहीं पीता हूँ।",
        "यह मेरी किताब है।",
        "वह मेरा घर है।",
        "आप हिंदी सीखती हैं।",
    ],
)
def test_hindi_valid_sentences(sentence: str) -> None:
    engine = HindiGrammarEngine()
    res = engine.validate(sentence)
    assert res.valid is True, f"Unexpected violations for '{sentence}': {res.violations}"
    assert res.score == 100
    assert res.violations == []
    assert len(res.tokens) > 0


@pytest.mark.parametrize(
    ("bad", "expected_law", "expected_fix"),
    [
        # HI-LAW-02: Subject-Copula agreement
        ("मैं खुश है", "HI-LAW-02", "मैं खुश हूँ"),
        ("आप कैसे हो", "HI-LAW-02", "आप कैसे हैं"),
        ("तुम अच्छा हैं", "HI-LAW-02", "तुम अच्छे हो"),
        # HI-LAW-01: SOV word order
        ("मैं खाता हूँ सेब", "HI-LAW-01", "मैं सेब खाता हूँ"),
        ("मैं पीता हूँ पानी", "HI-LAW-01", "मैं पानी पीता हूँ"),
        # HI-LAW-03: Adjective agreement
        ("बड़ा किताब", "HI-LAW-03", "बड़ी किताब"),
        # HI-LAW-04: Habitual participle agreement
        ("हम जाता हैं", "HI-LAW-04", "हम जाते हैं"),
        ("वह लड़की जाता है", "HI-LAW-04", "वह लड़की जाती है"),
        ("आप हिंदी सीखता हैं", "HI-LAW-04", "आप हिंदी सीखते हैं"),
        # HI-LAW-05: Progressive participle agreement
        ("वह लड़की खा रहा है", "HI-LAW-05", "वह लड़की खा रही है"),
        ("हम जा रहा हैं", "HI-LAW-05", "हम जा रहे हैं"),
        # HI-LAW-06: Postposition after noun
        ("में कमरा", "HI-LAW-06", "कमरे में"),
        # HI-LAW-07: Oblique case & pronoun fusion before postpositions
        ("लड़का ने", "HI-LAW-07", "लड़के ने"),
        ("कमरा में", "HI-LAW-07", "कमरे में"),
        ("मैं को", "HI-LAW-07", "मुझे"),
        ("मैं ने", "HI-LAW-07", "मैंने"),
        ("तू को", "HI-LAW-07", "तुझे"),
        # HI-LAW-09: Negation placement
        ("मैं जाता हूँ नहीं", "HI-LAW-09", "मैं नहीं जाता हूँ"),
        # HI-LAW-12: Possession agreement
        ("मेरा किताब", "HI-LAW-12", "मेरी किताब"),
        ("मेरी घर", "HI-LAW-12", "मेरा घर"),
    ],
)
def test_hindi_violations_and_autofix(bad: str, expected_law: str, expected_fix: str) -> None:
    engine = HindiGrammarEngine()
    res = engine.validate(bad)
    assert res.valid is False
    assert res.score < 100
    law_ids = [v.law_id for v in res.violations]
    assert expected_law in law_ids, f"Expected {expected_law} in {law_ids} for '{bad}'"
    assert res.corrected_sentence == expected_fix
    for v in res.violations:
        assert v.message_en.strip()
        assert v.message_hi.strip()


def test_hindi_romanized_input_support() -> None:
    engine = HindiGrammarEngine()
    res = engine.validate("main khush hai")
    assert res.valid is False
    assert any(v.law_id == "HI-LAW-02" for v in res.violations)
    assert res.corrected_sentence == "मैं खुश हूँ"


# ---------------------------------------------------------------------------
# 3. English Deterministic Grammar Engine Tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "sentence",
    [
        "I am happy.",
        "He is tall.",
        "They are here.",
        "She eats an apple.",
        "I go home.",
        "An hour and a university.",
        "He doesn't like tea.",
        "I don't drink coffee.",
        "Does he go to the market?",
        "Do you speak Hindi?",
    ],
)
def test_english_valid_sentences(sentence: str) -> None:
    engine = EnglishGrammarEngine()
    res = engine.validate(sentence)
    assert res.valid is True, f"Unexpected violations for '{sentence}': {res.violations}"
    assert res.score == 100
    assert res.violations == []


@pytest.mark.parametrize(
    ("bad", "expected_law", "expected_fix"),
    [
        # EN-LAW-02: Subject-Be agreement
        ("I is happy", "EN-LAW-02", "I am happy"),
        ("he are tall", "EN-LAW-02", "he is tall"),
        ("they is here", "EN-LAW-02", "they are here"),
        ("you is good", "EN-LAW-02", "you are good"),
        # EN-LAW-03: 3rd-person singular -s / non-3rd-person extra -s
        ("he go", "EN-LAW-03", "he goes"),
        ("she eat", "EN-LAW-03", "she eats"),
        ("it work", "EN-LAW-03", "it works"),
        ("I goes", "EN-LAW-03", "I go"),
        ("they eats", "EN-LAW-03", "they eat"),
        # EN-LAW-04: Indefinite articles a vs an (sound-based)
        ("a apple", "EN-LAW-04", "an apple"),
        ("an book", "EN-LAW-04", "a book"),
        ("a hour", "EN-LAW-04", "an hour"),
        ("a honest man", "EN-LAW-04", "an honest man"),
        ("an university", "EN-LAW-04", "a university"),
        # EN-LAW-06: Do-support negation
        ("he don't like tea", "EN-LAW-06", "he doesn't like tea"),
        ("I doesn't go", "EN-LAW-06", "I don't go"),
        ("he does not goes", "EN-LAW-06", "he does not go"),
        # EN-LAW-07: Do-support questions
        ("does he goes", "EN-LAW-07", "does he go"),
        ("do she eat", "EN-LAW-07", "does she eat"),
        # EN-LAW-01: SOV-transfer detection
        ("I water drink", "EN-LAW-01", "I drink water"),
        ("she apple eats", "EN-LAW-01", "she eats apple"),
    ],
)
def test_english_violations_and_autofix(bad: str, expected_law: str, expected_fix: str) -> None:
    engine = EnglishGrammarEngine()
    res = engine.validate(bad)
    assert res.valid is False
    assert res.score < 100
    law_ids = [v.law_id for v in res.violations]
    assert expected_law in law_ids, f"Expected {expected_law} in {law_ids} for '{bad}'"
    assert res.corrected_sentence == expected_fix
    for v in res.violations:
        assert v.message_en.strip()
        assert v.message_hi.strip()


# ---------------------------------------------------------------------------
# 4. Bilingual Sentence Structure Builder Tests
# ---------------------------------------------------------------------------


def test_builder_habitual_present_male_and_female() -> None:
    res_m = build_sentence(
        BuildSentenceRequest(
            subject="I",
            subject_gender="m",
            verb="eat",
            obj="apple",
            tense="habitual_present",
            polarity="affirmative",
            is_question=False,
        )
    )
    assert res_m.hindi_devanagari == "मैं सेब खाता हूँ।"
    assert res_m.english_text == "I eat an apple."
    assert "HI-LAW-01" in res_m.hindi_applied_laws
    assert "HI-LAW-04" in res_m.hindi_applied_laws
    assert "EN-LAW-01" in res_m.english_applied_laws
    assert "EN-LAW-04" in res_m.english_applied_laws
    assert validate_sentence("hi", res_m.hindi_devanagari).valid is True
    assert validate_sentence("en", res_m.english_text).valid is True

    res_f = build_sentence(
        BuildSentenceRequest(
            subject="she",
            subject_gender="f",
            verb="read",
            obj="book",
            tense="habitual_present",
            polarity="affirmative",
            is_question=False,
        )
    )
    assert res_f.hindi_devanagari == "वह किताब पढ़ती है।"
    assert res_f.english_text == "She reads a book."
    assert validate_sentence("hi", res_f.hindi_devanagari).valid is True
    assert validate_sentence("en", res_f.english_text).valid is True


def test_builder_continuous_negative_and_question() -> None:
    res_neg = build_sentence(
        BuildSentenceRequest(
            subject="we",
            subject_gender="m",
            verb="learn",
            obj="hindi",
            tense="continuous_present",
            polarity="negative",
            is_question=False,
        )
    )
    assert res_neg.hindi_devanagari == "हम हिंदी नहीं सीख रहे हैं।"
    assert res_neg.english_text == "We are not learning Hindi."
    assert "HI-LAW-05" in res_neg.hindi_applied_laws
    assert "HI-LAW-09" in res_neg.hindi_applied_laws
    assert "EN-LAW-09" in res_neg.english_applied_laws

    res_q = build_sentence(
        BuildSentenceRequest(
            subject="you_formal",
            subject_gender="m",
            verb="speak",
            obj="hindi",
            tense="habitual_present",
            polarity="affirmative",
            is_question=True,
        )
    )
    assert res_q.hindi_devanagari == "क्या आप हिंदी बोलते हैं?"
    assert res_q.english_text == "Do you speak Hindi?"
    assert "HI-LAW-10" in res_q.hindi_applied_laws
    assert "HI-LAW-11" in res_q.hindi_applied_laws
    assert "EN-LAW-07" in res_q.english_applied_laws


def test_builder_simple_future_and_go_market() -> None:
    res = build_sentence(
        BuildSentenceRequest(
            subject="he",
            subject_gender="m",
            verb="go",
            obj="market",
            tense="simple_future",
            polarity="affirmative",
            is_question=False,
        )
    )
    assert res.hindi_devanagari == "वह बाज़ार जाएगा।"
    assert res.english_text == "He will go to the market."
    assert "EN-LAW-05" in res.english_applied_laws


def test_builder_options_structure() -> None:
    opts = get_builder_options()
    for key in ("subjects", "subject_genders", "verbs", "objects", "tenses", "polarities"):
        assert key in opts and len(opts[key]) >= 2


# ---------------------------------------------------------------------------
# 5. Registry Dispatch Tests
# ---------------------------------------------------------------------------


def test_registry_dispatch_and_unsupported_language() -> None:
    reg = GrammarEngineRegistry()
    assert reg.supported_languages() == ["en", "hi"]
    assert reg.validate("hi", "मैं खुश है").corrected_sentence == "मैं खुश हूँ"
    assert reg.validate("en", "I is happy").corrected_sentence == "I am happy"

    with pytest.raises(ValueError, match="Unsupported grammar engine language"):
        reg.validate("fr", "Je suis heureux")
