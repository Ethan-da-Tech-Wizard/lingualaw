"""Deterministic English Grammar Validation Engine (EN-LAW-01 through EN-LAW-10)."""

from __future__ import annotations

import re
from typing import Any

from lingualaw.grammar.models import LawViolation, TokenInfo, ValidationResult

_PUNCT_TRAILING_RE = re.compile(r"([?!.,]+)$")

# ---------------------------------------------------------------------------
# Deterministic English Lexicons
# ---------------------------------------------------------------------------

SUBJECT_PRONOUNS: dict[str, dict[str, Any]] = {
    "i": {"person": 1, "number": "sg", "be": "am", "do": "do", "dont": "don't", "third_sg": False, "gloss_hi": "मैं"},
    "you": {"person": 2, "number": "pl", "be": "are", "do": "do", "dont": "don't", "third_sg": False, "gloss_hi": "तुम / आप"},
    "he": {"person": 3, "number": "sg", "be": "is", "do": "does", "dont": "doesn't", "third_sg": True, "gloss_hi": "वह (पु.)"},
    "she": {"person": 3, "number": "sg", "be": "is", "do": "does", "dont": "doesn't", "third_sg": True, "gloss_hi": "वह (स्त्री.)"},
    "it": {"person": 3, "number": "sg", "be": "is", "do": "does", "dont": "doesn't", "third_sg": True, "gloss_hi": "यह / वह"},
    "we": {"person": 1, "number": "pl", "be": "are", "do": "do", "dont": "don't", "third_sg": False, "gloss_hi": "हम"},
    "they": {"person": 3, "number": "pl", "be": "are", "do": "do", "dont": "don't", "third_sg": False, "gloss_hi": "वे"},
}

BE_FORMS: dict[str, str] = {
    "am": "हूँ",
    "is": "है",
    "are": "हैं / हो",
}

# Verb base -> {s_form, ing_form, past, gloss_hi}
VERBS: dict[str, dict[str, str]] = {
    "eat": {"s": "eats", "ing": "eating", "past": "ate", "gloss_hi": "खाना"},
    "drink": {"s": "drinks", "ing": "drinking", "past": "drank", "gloss_hi": "पीना"},
    "go": {"s": "goes", "ing": "going", "past": "went", "gloss_hi": "जाना"},
    "come": {"s": "comes", "ing": "coming", "past": "came", "gloss_hi": "आना"},
    "read": {"s": "reads", "ing": "reading", "past": "read", "gloss_hi": "पढ़ना"},
    "write": {"s": "writes", "ing": "writing", "past": "wrote", "gloss_hi": "लिखना"},
    "speak": {"s": "speaks", "ing": "speaking", "past": "spoke", "gloss_hi": "बोलना"},
    "learn": {"s": "learns", "ing": "learning", "past": "learned", "gloss_hi": "सीखना"},
    "work": {"s": "works", "ing": "working", "past": "worked", "gloss_hi": "काम करना"},
    "see": {"s": "sees", "ing": "seeing", "past": "saw", "gloss_hi": "देखना"},
    "watch": {"s": "watches", "ing": "watching", "past": "watched", "gloss_hi": "देखना"},
    "like": {"s": "likes", "ing": "liking", "past": "liked", "gloss_hi": "पसंद करना"},
    "love": {"s": "loves", "ing": "loving", "past": "loved", "gloss_hi": "प्यार करना"},
    "study": {"s": "studies", "ing": "studying", "past": "studied", "gloss_hi": "अध्ययन करना"},
    "play": {"s": "plays", "ing": "playing", "past": "played", "gloss_hi": "खेलना"},
    "sleep": {"s": "sleeps", "ing": "sleeping", "past": "slept", "gloss_hi": "सोना"},
    "walk": {"s": "walks", "ing": "walking", "past": "walked", "gloss_hi": "चलना"},
    "live": {"s": "lives", "ing": "living", "past": "lived", "gloss_hi": "रहना"},
    "have": {"s": "has", "ing": "having", "past": "had", "gloss_hi": "रखना / होना"},
    "make": {"s": "makes", "ing": "making", "past": "made", "gloss_hi": "बनाना"},
    "know": {"s": "knows", "ing": "knowing", "past": "known", "gloss_hi": "जानना"},
    "want": {"s": "wants", "ing": "wanting", "past": "wanted", "gloss_hi": "चाहना"},
    "buy": {"s": "buys", "ing": "buying", "past": "bought", "gloss_hi": "खरीदना"},
    "cook": {"s": "cooks", "ing": "cooking", "past": "cooked", "gloss_hi": "पकाना"},
    "run": {"s": "runs", "ing": "running", "past": "ran", "gloss_hi": "दौड़ना"},
}

VERB_S_TO_BASE: dict[str, str] = {meta["s"]: base for base, meta in VERBS.items()}
VERB_ING_TO_BASE: dict[str, str] = {meta["ing"]: base for base, meta in VERBS.items()}

COMMON_NOUNS: dict[str, str] = {
    "water": "पानी",
    "food": "खाना",
    "apple": "सेब",
    "tea": "चाय",
    "coffee": "कॉफी",
    "milk": "दूध",
    "book": "किताब",
    "books": "किताबें",
    "hindi": "हिंदी",
    "english": "अंग्रेज़ी",
    "home": "घर",
    "house": "घर",
    "room": "कमरा",
    "table": "मेज़",
    "market": "बाज़ार",
    "school": "स्कूल",
    "boy": "लड़का",
    "girl": "लड़की",
    "friend": "दोस्त",
    "hour": "घंटा",
    "university": "विश्वविद्यालय",
    "uniform": "वर्दी",
    "umbrella": "छाता",
    "orange": "संतरा",
    "egg": "अंडा",
    "elephant": "हाथी",
    "car": "गाड़ी",
    "pen": "कलम",
    "letter": "पत्र",
    "music": "संगीत",
    "movie": "फिल्म",
    "rice": "चावल",
    "bread": "रोटी",
}

PREPOSITIONS: dict[str, str] = {
    "in": "में",
    "on": "पर",
    "at": "पर / में",
    "to": "को / की ओर",
    "from": "से",
    "for": "के लिए",
    "with": "के साथ",
}

ADJECTIVES: dict[str, str] = {
    "happy": "खुश",
    "good": "अच्छा",
    "big": "बड़ा",
    "small": "छोटा",
    "new": "नया",
    "old": "पुराना",
    "tall": "लंबा",
    "cold": "ठंडा",
    "hot": "गरम",
    "honest": "ईमानदार",
    "useful": "उपयोगी",
    "unique": "अनोखा",
    "beautiful": "सुंदर",
    "red": "लाल",
}

# Phonetic article exceptions (EN-LAW-04)
SILENT_H_WORDS: set[str] = {
    "hour",
    "hours",
    "hourly",
    "honest",
    "honestly",
    "honor",
    "honour",
    "honorable",
    "honourable",
    "heir",
    "heiress",
    "herb",
}

CONSONANT_SOUND_VOWEL_PREFIXES: tuple[str, ...] = (
    "uni",      # university, uniform, unique, unit, union, unicorn
    "use",      # user, useful, useless
    "usu",      # usual, usually
    "euro",     # european, euro
    "eul",      # eulogy
    "euph",     # euphemism
    "uten",     # utensil
    "ukul",     # ukulele
    "one",      # one, one-way
    "once",     # once
)

CONSONANT_SOUND_EXACT: set[str] = {
    "one",
    "once",
    "user",
    "useful",
    "usual",
    "university",
    "uniform",
    "unique",
    "unit",
    "union",
    "european",
}


def _split_trailing_punct(text: str) -> tuple[str, str]:
    stripped = text.strip()
    m = _PUNCT_TRAILING_RE.search(stripped)
    if m:
        return stripped[: m.start()].strip(), m.group(1)
    return stripped, ""


def _match_case(template: str, replacement: str) -> str:
    """Preserve capitalization of template word on replacement."""
    if not template:
        return replacement
    if template == "I" or replacement == "I":
        return replacement
    if template[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement


def _expected_indefinite_article(next_word: str) -> str:
    """Return 'an' if next_word begins with a vowel SOUND, else 'a'."""
    w = next_word.lower()
    if w in SILENT_H_WORDS:
        return "an"
    if w in CONSONANT_SOUND_EXACT:
        return "a"
    for pref in CONSONANT_SOUND_VOWEL_PREFIXES:
        if w.startswith(pref):
            return "a"
    if w and w[0] in {"a", "e", "i", "o", "u"}:
        return "an"
    return "a"


class EnglishGrammarEngine:
    """Deterministic English grammar validator and auto-corrector."""

    lang: str = "en"

    def tokenize(self, text: str) -> list[TokenInfo]:
        body, _ = _split_trailing_punct(text)
        raw_tokens = [t for t in body.split() if t]
        tokens: list[TokenInfo] = []
        for idx, raw in enumerate(raw_tokens):
            tok, _ = _split_trailing_punct(raw)
            tokens.append(self._tag_token(idx, raw, tok.lower()))
        return tokens

    def _tag_token(self, idx: int, surface: str, lower: str) -> TokenInfo:
        if lower in SUBJECT_PRONOUNS:
            meta = SUBJECT_PRONOUNS[lower]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="pronoun",
                lemma=lower,
                gloss_en=lower,
                gloss_hi=meta["gloss_hi"],
                features={"person": meta["person"], "number": meta["number"], "third_sg": meta["third_sg"]},
            )
        if lower in BE_FORMS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="copula",
                lemma="be",
                gloss_en=lower,
                gloss_hi=BE_FORMS[lower],
            )
        if lower in {"do", "does", "did", "don't", "doesn't", "didn't"}:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="auxiliary",
                lemma="do",
                gloss_en=lower,
                gloss_hi="सहायक क्रिया",
            )
        if lower == "not":
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="negation",
                lemma="not",
                gloss_en="not",
                gloss_hi="नहीं",
            )
        if lower in {"a", "an", "the"}:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="article",
                lemma=lower,
                gloss_en=lower,
                gloss_hi="उपपद (article)",
            )
        if lower in PREPOSITIONS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="preposition",
                lemma=lower,
                gloss_en=lower,
                gloss_hi=PREPOSITIONS[lower],
            )
        if lower in VERBS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="verb",
                lemma=lower,
                gloss_en=lower,
                gloss_hi=VERBS[lower]["gloss_hi"],
                features={"form": "base"},
            )
        if lower in VERB_S_TO_BASE:
            base = VERB_S_TO_BASE[lower]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="verb",
                lemma=base,
                gloss_en=lower,
                gloss_hi=VERBS[base]["gloss_hi"],
                features={"form": "3sg"},
            )
        if lower in VERB_ING_TO_BASE:
            base = VERB_ING_TO_BASE[lower]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="participle",
                lemma=base,
                gloss_en=lower,
                gloss_hi=VERBS[base]["gloss_hi"],
                features={"form": "ing"},
            )
        if lower in COMMON_NOUNS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="noun",
                lemma=lower,
                gloss_en=lower,
                gloss_hi=COMMON_NOUNS[lower],
            )
        if lower in ADJECTIVES:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=lower,
                pos="adjective",
                lemma=lower,
                gloss_en=lower,
                gloss_hi=ADJECTIVES[lower],
            )
        return TokenInfo(
            index=idx,
            surface=surface,
            normalized=lower,
            pos="unknown",
            lemma=lower,
        )

    def validate(self, text: str) -> ValidationResult:
        """Validate an English sentence and produce deterministic auto-fixes."""
        cleaned = " ".join(text.strip().split())
        body, punct = _split_trailing_punct(cleaned)
        initial_tokens = self.tokenize(body)
        working = [t.surface for t in initial_tokens]

        violations: list[LawViolation] = []
        applied_laws: list[str] = []

        def mark_law(law_id: str) -> None:
            if law_id not in applied_laws:
                applied_laws.append(law_id)

        if not working:
            return ValidationResult(
                lang=self.lang,
                input_text=text,
                normalized_text=cleaned,
                valid=True,
                score=100,
                tokens=[],
                violations=[],
                corrected_sentence="",
                applied_laws=[],
            )

        # ------------------------------------------------------------------
        # 1. EN-LAW-01: Detect SOV-transfer (Subject + Object + Verb)
        # ------------------------------------------------------------------
        if len(working) == 3:
            w0, w1, w2 = working[0].lower(), working[1].lower(), working[2].lower()
            if (
                w0 in SUBJECT_PRONOUNS
                and w1 in COMMON_NOUNS
                and (w2 in VERBS or w2 in VERB_S_TO_BASE)
            ):
                mark_law("EN-LAW-01")
                subj_tok, obj_tok, verb_tok = working[0], working[1], working[2]
                working = [subj_tok, verb_tok, obj_tok]
                violations.append(
                    LawViolation(
                        law_id="EN-LAW-01",
                        severity="error",
                        message_en=(
                            f"English uses SVO word order: place verb '{verb_tok}' before object '{obj_tok}' "
                            f"→ '{subj_tok} {verb_tok} {obj_tok}'."
                        ),
                        message_hi=(
                            f"अंग्रेज़ी में SVO शब्द क्रम होता है: क्रिया '{verb_tok}' को कर्म '{obj_tok}' से पहले रखें "
                            f"→ '{subj_tok} {verb_tok} {obj_tok}'।"
                        ),
                        suggestion=f"{subj_tok} {verb_tok} {obj_tok}",
                        span_tokens=[0, 1, 2],
                    )
                )

        # ------------------------------------------------------------------
        # 2. EN-LAW-07: Do-Support for Questions (Do/Does + Subject + Base Verb)
        # ------------------------------------------------------------------
        if len(working) >= 3 and working[0].lower() in {"do", "does"} and working[1].lower() in SUBJECT_PRONOUNS:
            mark_law("EN-LAW-07")
            aux_raw = working[0]
            aux_low = aux_raw.lower()
            subj_low = working[1].lower()
            expected_aux = SUBJECT_PRONOUNS[subj_low]["do"]
            if aux_low != expected_aux:
                fixed_aux = _match_case(aux_raw, expected_aux)
                violations.append(
                    LawViolation(
                        law_id="EN-LAW-07",
                        severity="error",
                        message_en=f"Question auxiliary '{aux_raw}' does not match subject '{working[1]}' → use '{fixed_aux}'.",
                        message_hi=f"प्रश्नवाचक सहायक क्रिया '{aux_raw}' कर्ता '{working[1]}' से मेल नहीं खाती → '{fixed_aux}' प्रयोग करें।",
                        suggestion=f"{fixed_aux} {working[1]}",
                        span_tokens=[0, 1],
                    )
                )
                working[0] = fixed_aux

            # Main verb after Do/Does + Subject must be base form
            verb_low = working[2].lower()
            if verb_low in VERB_S_TO_BASE:
                base = VERB_S_TO_BASE[verb_low]
                fixed_verb = _match_case(working[2], base)
                violations.append(
                    LawViolation(
                        law_id="EN-LAW-07",
                        severity="error",
                        message_en=(
                            f"After '{working[0]} {working[1]}', the main verb must be in base form "
                            f"'{fixed_verb}', not '{working[2]}'."
                        ),
                        message_hi=(
                            f"'{working[0]} {working[1]}' के बाद मुख्य क्रिया मूल रूप '{fixed_verb}' में होनी चाहिए, "
                            f"'{working[2]}' नहीं।"
                        ),
                        suggestion=f"{working[0]} {working[1]} {fixed_verb}",
                        span_tokens=[0, 1, 2],
                    )
                )
                working[2] = fixed_verb

        # ------------------------------------------------------------------
        # 3. EN-LAW-06: Do-Support for Negation (don't/doesn't / do not/does not)
        # ------------------------------------------------------------------
        if len(working) >= 2 and working[0].lower() in SUBJECT_PRONOUNS:
            subj_low = working[0].lower()
            subj_meta = SUBJECT_PRONOUNS[subj_low]
            w1_low = working[1].lower()

            # Contracted negation: don't / doesn't
            if w1_low in {"don't", "doesn't"}:
                mark_law("EN-LAW-06")
                expected_dont = subj_meta["dont"]
                if w1_low != expected_dont:
                    fixed = _match_case(working[1], expected_dont)
                    violations.append(
                        LawViolation(
                            law_id="EN-LAW-06",
                            severity="error",
                            message_en=f"Subject '{working[0]}' requires '{expected_dont}', not '{working[1]}'.",
                            message_hi=f"कर्ता '{working[0]}' के साथ '{expected_dont}' आता है, '{working[1]}' नहीं।",
                            suggestion=f"{working[0]} {fixed}",
                            span_tokens=[0, 1],
                        )
                    )
                    working[1] = fixed

                # Main verb after don't/doesn't must be base form
                if len(working) >= 3 and working[2].lower() in VERB_S_TO_BASE:
                    base = VERB_S_TO_BASE[working[2].lower()]
                    fixed_verb = _match_case(working[2], base)
                    violations.append(
                        LawViolation(
                            law_id="EN-LAW-06",
                            severity="error",
                            message_en=f"Use base verb '{fixed_verb}' after '{working[1]}', not '{working[2]}'.",
                            message_hi=f"'{working[1]}' के बाद मूल क्रिया '{fixed_verb}' का प्रयोग करें, '{working[2]}' नहीं।",
                            suggestion=f"{working[1]} {fixed_verb}",
                            span_tokens=[1, 2],
                        )
                    )
                    working[2] = fixed_verb

            # Uncontracted negation: do not / does not
            elif w1_low in {"do", "does"} and len(working) >= 3 and working[2].lower() == "not":
                mark_law("EN-LAW-06")
                expected_do = subj_meta["do"]
                if w1_low != expected_do:
                    fixed_do = _match_case(working[1], expected_do)
                    violations.append(
                        LawViolation(
                            law_id="EN-LAW-06",
                            severity="error",
                            message_en=f"Subject '{working[0]}' requires '{expected_do} not', not '{working[1]} not'.",
                            message_hi=f"कर्ता '{working[0]}' के साथ '{expected_do} not' आता है, '{working[1]} not' नहीं।",
                            suggestion=f"{working[0]} {fixed_do} not",
                            span_tokens=[0, 1],
                        )
                    )
                    working[1] = fixed_do

                if len(working) >= 4 and working[3].lower() in VERB_S_TO_BASE:
                    base = VERB_S_TO_BASE[working[3].lower()]
                    fixed_verb = _match_case(working[3], base)
                    violations.append(
                        LawViolation(
                            law_id="EN-LAW-06",
                            severity="error",
                            message_en=f"Use base verb '{fixed_verb}' after '{working[1]} not', not '{working[3]}'.",
                            message_hi=f"'{working[1]} not' के बाद मूल क्रिया '{fixed_verb}' का प्रयोग करें, '{working[3]}' नहीं।",
                            suggestion=f"{working[1]} not {fixed_verb}",
                            span_tokens=[1, 2, 3],
                        )
                    )
                    working[3] = fixed_verb

        # ------------------------------------------------------------------
        # 4. EN-LAW-02: Subject–'Be' Copula Agreement
        # ------------------------------------------------------------------
        if len(working) >= 2 and working[0].lower() in SUBJECT_PRONOUNS and working[1].lower() in BE_FORMS:
            mark_law("EN-LAW-02")
            subj_low = working[0].lower()
            expected_be = SUBJECT_PRONOUNS[subj_low]["be"]
            actual_be = working[1].lower()
            if actual_be != expected_be:
                fixed_be = _match_case(working[1], expected_be)
                violations.append(
                    LawViolation(
                        law_id="EN-LAW-02",
                        severity="error",
                        message_en=f"Subject '{working[0]}' requires '{expected_be}', not '{working[1]}'.",
                        message_hi=f"कर्ता '{working[0]}' के साथ '{expected_be}' क्रिया आती है, '{working[1]}' नहीं।",
                        suggestion=f"{working[0]} {fixed_be}",
                        span_tokens=[0, 1],
                    )
                )
                working[1] = fixed_be

        # ------------------------------------------------------------------
        # 5. EN-LAW-03: Third-Person Singular Present (-s / -es)
        # ------------------------------------------------------------------
        if len(working) >= 2 and working[0].lower() in SUBJECT_PRONOUNS:
            subj_low = working[0].lower()
            subj_meta = SUBJECT_PRONOUNS[subj_low]
            w1_low = working[1].lower()
            if subj_meta["third_sg"] and w1_low in VERBS:
                mark_law("EN-LAW-03")
                s_form = VERBS[w1_low]["s"]
                fixed_v = _match_case(working[1], s_form)
                violations.append(
                    LawViolation(
                        law_id="EN-LAW-03",
                        severity="error",
                        message_en=(
                            f"Third-person singular subject '{working[0]}' requires '-s/-es': "
                            f"use '{fixed_v}', not '{working[1]}'."
                        ),
                        message_hi=(
                            f"अन्य पुरुष एकवचन कर्ता '{working[0]}' के साथ क्रिया में '-s/-es' लगता है: "
                            f"'{fixed_v}' प्रयोग करें, '{working[1]}' नहीं।"
                        ),
                        suggestion=f"{working[0]} {fixed_v}",
                        span_tokens=[0, 1],
                    )
                )
                working[1] = fixed_v
            elif (not subj_meta["third_sg"]) and w1_low in VERB_S_TO_BASE:
                mark_law("EN-LAW-03")
                base = VERB_S_TO_BASE[w1_low]
                fixed_v = _match_case(working[1], base)
                violations.append(
                    LawViolation(
                        law_id="EN-LAW-03",
                        severity="error",
                        message_en=(
                            f"Subject '{working[0]}' takes the base verb '{fixed_v}', not 3rd-person singular '{working[1]}'."
                        ),
                        message_hi=(
                            f"कर्ता '{working[0]}' के साथ मूल क्रिया '{fixed_v}' आती है, '-s' वाला रूप '{working[1]}' नहीं।"
                        ),
                        suggestion=f"{working[0]} {fixed_v}",
                        span_tokens=[0, 1],
                    )
                )
                working[1] = fixed_v
            elif w1_low in VERBS or w1_low in VERB_S_TO_BASE:
                mark_law("EN-LAW-03")

        # ------------------------------------------------------------------
        # 6. EN-LAW-04: Indefinite Articles 'a' vs 'an' (Sound-Based)
        # ------------------------------------------------------------------
        for i in range(len(working) - 1):
            w_low = working[i].lower()
            if w_low in {"a", "an"}:
                nxt = working[i + 1]
                if not nxt or not nxt[0].isalpha():
                    continue
                mark_law("EN-LAW-04")
                expected_art = _expected_indefinite_article(nxt)
                if w_low != expected_art:
                    fixed_art = _match_case(working[i], expected_art)
                    sound_en = "a vowel sound" if expected_art == "an" else "a consonant sound"
                    sound_hi = "स्वर ध्वनि" if expected_art == "an" else "व्यंजन ध्वनि"
                    violations.append(
                        LawViolation(
                            law_id="EN-LAW-04",
                            severity="error",
                            message_en=(
                                f"Use '{expected_art}' before '{nxt}' because it begins with {sound_en} "
                                f"→ '{fixed_art} {nxt}'."
                            ),
                            message_hi=(
                                f"'{nxt}' {sound_hi} से शुरू होता है, इसलिए इसके पहले '{expected_art}' लगाएँ "
                                f"→ '{fixed_art} {nxt}'।"
                            ),
                            suggestion=f"{fixed_art} {nxt}",
                            span_tokens=[i, i + 1],
                        )
                    )
                    working[i] = fixed_art

        # Record baseline SVO / continuous laws if demonstrated cleanly
        if len(working) >= 3 and working[0].lower() in SUBJECT_PRONOUNS:
            if working[1].lower() in BE_FORMS and working[2].lower() in VERB_ING_TO_BASE:
                mark_law("EN-LAW-09")
            elif working[1].lower() in VERBS or working[1].lower() in VERB_S_TO_BASE:
                mark_law("EN-LAW-01")

        corrected_sentence = " ".join(working) + punct
        valid = len(violations) == 0
        score = max(0, 100 - len(violations) * 20)

        return ValidationResult(
            lang=self.lang,
            input_text=text,
            normalized_text=cleaned,
            valid=valid,
            score=score,
            tokens=initial_tokens,
            violations=violations,
            corrected_sentence=corrected_sentence,
            applied_laws=applied_laws,
        )
