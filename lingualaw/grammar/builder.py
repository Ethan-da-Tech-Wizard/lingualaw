"""Deterministic Bilingual Sentence Structure Builder (Hindi SOV <-> English SVO)."""

from __future__ import annotations

from typing import Any

from lingualaw.grammar.models import BuildSentenceRequest, BuildSentenceResult, SentenceSlot

# ---------------------------------------------------------------------------
# Structured Semantic Lexicon for Sentence Building
# ---------------------------------------------------------------------------

SUBJECTS: dict[str, dict[str, Any]] = {
    "I": {
        "hi_dev": "मैं",
        "hi_rom": "main",
        "hi_copula": ("हूँ", "hoon"),
        "hi_num": "sg",
        "hi_future_key": "1sg",
        "en": "I",
        "en_be": "am",
        "en_do": "do",
        "en_3sg": False,
        "label_en": "I (1st sg)",
        "label_hi": "मैं",
    },
    "you_informal": {
        "hi_dev": "तुम",
        "hi_rom": "tum",
        "hi_copula": ("हो", "ho"),
        "hi_num": "pl",
        "hi_future_key": "2fam",
        "en": "you",
        "en_be": "are",
        "en_do": "do",
        "en_3sg": False,
        "label_en": "You (informal / तुम)",
        "label_hi": "तुम (परिचित)",
    },
    "you_formal": {
        "hi_dev": "आप",
        "hi_rom": "aap",
        "hi_copula": ("हैं", "hain"),
        "hi_num": "pl",
        "hi_future_key": "pl",
        "en": "you",
        "en_be": "are",
        "en_do": "do",
        "en_3sg": False,
        "label_en": "You (formal / आप)",
        "label_hi": "आप (आदरसूचक)",
    },
    "he": {
        "hi_dev": "वह",
        "hi_rom": "vah",
        "hi_copula": ("है", "hai"),
        "hi_num": "sg",
        "hi_future_key": "3sg",
        "en": "he",
        "en_be": "is",
        "en_do": "does",
        "en_3sg": True,
        "forced_gender": "m",
        "label_en": "He (3rd sg masc)",
        "label_hi": "वह (पुल्लिंग)",
    },
    "she": {
        "hi_dev": "वह",
        "hi_rom": "vah",
        "hi_copula": ("है", "hai"),
        "hi_num": "sg",
        "hi_future_key": "3sg",
        "en": "she",
        "en_be": "is",
        "en_do": "does",
        "en_3sg": True,
        "forced_gender": "f",
        "label_en": "She (3rd sg fem)",
        "label_hi": "वह (स्त्रीलिंग)",
    },
    "we": {
        "hi_dev": "हम",
        "hi_rom": "ham",
        "hi_copula": ("हैं", "hain"),
        "hi_num": "pl",
        "hi_future_key": "pl",
        "en": "we",
        "en_be": "are",
        "en_do": "do",
        "en_3sg": False,
        "label_en": "We (1st pl)",
        "label_hi": "हम",
    },
    "they": {
        "hi_dev": "वे",
        "hi_rom": "ve",
        "hi_copula": ("हैं", "hain"),
        "hi_num": "pl",
        "hi_future_key": "pl",
        "en": "they",
        "en_be": "are",
        "en_do": "do",
        "en_3sg": False,
        "label_en": "They (3rd pl)",
        "label_hi": "वे",
    },
}

VERBS: dict[str, dict[str, Any]] = {
    "eat": {
        "hi_prefix": None,
        "hi_stem_dev": "खा",
        "hi_stem_rom": "khaa",
        "hi_future": {
            "1sg": {"m": ("खाऊँगा", "khaaoongaa"), "f": ("खाऊँगी", "khaaoongii")},
            "2fam": {"m": ("खाओगे", "khaaoge"), "f": ("खाओगी", "khaaogii")},
            "3sg": {"m": ("खाएगा", "khaaegaa"), "f": ("खाएगी", "khaaegii")},
            "pl": {"m": ("खाएँगे", "khaaenge"), "f": ("खाएँगी", "khaaengii")},
        },
        "en_base": "eat",
        "en_3sg": "eats",
        "en_ing": "eating",
        "label_en": "eat (खाना)",
        "label_hi": "खाना (eat)",
    },
    "drink": {
        "hi_prefix": None,
        "hi_stem_dev": "पी",
        "hi_stem_rom": "pii",
        "hi_future": {
            "1sg": {"m": ("पियूँगा", "piyoongaa"), "f": ("पियूँगी", "piyoongii")},
            "2fam": {"m": ("पियोगे", "piyoge"), "f": ("पियोगी", "piyogii")},
            "3sg": {"m": ("पिएगा", "piegaa"), "f": ("पिएगी", "piegii")},
            "pl": {"m": ("पिएँगे", "pienge"), "f": ("पिएँगी", "piengii")},
        },
        "en_base": "drink",
        "en_3sg": "drinks",
        "en_ing": "drinking",
        "label_en": "drink (पीना)",
        "label_hi": "पीना (drink)",
    },
    "learn": {
        "hi_prefix": None,
        "hi_stem_dev": "सीख",
        "hi_stem_rom": "siikh",
        "hi_future": {
            "1sg": {"m": ("सीखूँगा", "siikhoongaa"), "f": ("सीखूँगी", "siikhoongii")},
            "2fam": {"m": ("सीखोगे", "siikhoge"), "f": ("सीखोगी", "siikhogii")},
            "3sg": {"m": ("सीखेगा", "siikhegaa"), "f": ("सीखेगी", "siikhegii")},
            "pl": {"m": ("सीखेंगे", "siikhenge"), "f": ("सीखेंगी", "siikhengii")},
        },
        "en_base": "learn",
        "en_3sg": "learns",
        "en_ing": "learning",
        "label_en": "learn (सीखना)",
        "label_hi": "सीखना (learn)",
    },
    "speak": {
        "hi_prefix": None,
        "hi_stem_dev": "बोल",
        "hi_stem_rom": "bol",
        "hi_future": {
            "1sg": {"m": ("बोलूँगा", "boloongaa"), "f": ("बोलूँगी", "boloongii")},
            "2fam": {"m": ("बोलोगे", "bologe"), "f": ("बोलोगी", "bologii")},
            "3sg": {"m": ("बोलेगा", "bolegaa"), "f": ("बोलेगी", "bolegii")},
            "pl": {"m": ("बोलेंगे", "bolenge"), "f": ("बोलेंगी", "bolengii")},
        },
        "en_base": "speak",
        "en_3sg": "speaks",
        "en_ing": "speaking",
        "label_en": "speak (बोलना)",
        "label_hi": "बोलना (speak)",
    },
    "read": {
        "hi_prefix": None,
        "hi_stem_dev": "पढ़",
        "hi_stem_rom": "padh",
        "hi_future": {
            "1sg": {"m": ("पढ़ूँगा", "padhoongaa"), "f": ("पढ़ूँगी", "padhoongii")},
            "2fam": {"m": ("पढ़ोगे", "padhoge"), "f": ("पढ़ोगी", "padhogii")},
            "3sg": {"m": ("पढ़ेगा", "padhegaa"), "f": ("पढ़ेगी", "padhegii")},
            "pl": {"m": ("पढ़ेंगे", "padhenge"), "f": ("पढ़ेंगी", "padhengii")},
        },
        "en_base": "read",
        "en_3sg": "reads",
        "en_ing": "reading",
        "label_en": "read (पढ़ना)",
        "label_hi": "पढ़ना (read)",
    },
    "write": {
        "hi_prefix": None,
        "hi_stem_dev": "लिख",
        "hi_stem_rom": "likh",
        "hi_future": {
            "1sg": {"m": ("लिखूँगा", "likhoongaa"), "f": ("लिखूँगी", "likhoongii")},
            "2fam": {"m": ("लिखोगे", "likhoge"), "f": ("लिखोगी", "likhogii")},
            "3sg": {"m": ("लिखेगा", "likhegaa"), "f": ("लिखेगी", "likhegii")},
            "pl": {"m": ("लिखेंगे", "likhenge"), "f": ("लिखेंगी", "likhengii")},
        },
        "en_base": "write",
        "en_3sg": "writes",
        "en_ing": "writing",
        "label_en": "write (लिखना)",
        "label_hi": "लिखना (write)",
    },
    "go": {
        "hi_prefix": None,
        "hi_stem_dev": "जा",
        "hi_stem_rom": "jaa",
        "hi_future": {
            "1sg": {"m": ("जाऊँगा", "jaaoongaa"), "f": ("जाऊँगी", "jaaoongii")},
            "2fam": {"m": ("जाओगे", "jaaoge"), "f": ("जाओगी", "jaaogii")},
            "3sg": {"m": ("जाएगा", "jaaegaa"), "f": ("जाएगी", "jaaegii")},
            "pl": {"m": ("जाएँगे", "jaaenge"), "f": ("जाएँगी", "jaaengii")},
        },
        "en_base": "go",
        "en_3sg": "goes",
        "en_ing": "going",
        "label_en": "go (जाना)",
        "label_hi": "जाना (go)",
    },
    "see": {
        "hi_prefix": None,
        "hi_stem_dev": "देख",
        "hi_stem_rom": "dekh",
        "hi_future": {
            "1sg": {"m": ("देखूँगा", "dekhoongaa"), "f": ("देखूँगी", "dekhoongii")},
            "2fam": {"m": ("देखोगे", "dekhoge"), "f": ("देखोगी", "dekhogii")},
            "3sg": {"m": ("देखेगा", "dekhegaa"), "f": ("देखेगी", "dekhegii")},
            "pl": {"m": ("देखेंगे", "dekhenge"), "f": ("देखेंगी", "dekhengii")},
        },
        "en_base": "see",
        "en_3sg": "sees",
        "en_ing": "seeing",
        "label_en": "see (देखना)",
        "label_hi": "देखना (see)",
    },
    "like": {
        "hi_prefix": ("पसंद", "pasand"),
        "hi_stem_dev": "कर",
        "hi_stem_rom": "kar",
        "hi_future": {
            "1sg": {"m": ("करूँगा", "karoongaa"), "f": ("करूँगी", "karoongii")},
            "2fam": {"m": ("करोगे", "karoge"), "f": ("करोगी", "karogii")},
            "3sg": {"m": ("करेगा", "karegaa"), "f": ("करेगी", "karegii")},
            "pl": {"m": ("करेंगे", "karenge"), "f": ("करेंगी", "karengii")},
        },
        "en_base": "like",
        "en_3sg": "likes",
        "en_ing": "liking",
        "label_en": "like (पसंद करना)",
        "label_hi": "पसंद करना (like)",
    },
    "work": {
        "hi_prefix": ("काम", "kaam"),
        "hi_stem_dev": "कर",
        "hi_stem_rom": "kar",
        "hi_future": {
            "1sg": {"m": ("करूँगा", "karoongaa"), "f": ("करूँगी", "karoongii")},
            "2fam": {"m": ("करोगे", "karoge"), "f": ("करोगी", "karogii")},
            "3sg": {"m": ("करेगा", "karegaa"), "f": ("करेगी", "karegii")},
            "pl": {"m": ("करेंगे", "karenge"), "f": ("करेंगी", "karengii")},
        },
        "en_base": "work",
        "en_3sg": "works",
        "en_ing": "working",
        "label_en": "work (काम करना)",
        "label_hi": "काम करना (work)",
    },
}

OBJECTS: dict[str, dict[str, Any]] = {
    "water": {"hi_dev": "पानी", "hi_rom": "paanii", "en": "water", "label_en": "water (पानी)", "label_hi": "पानी (water)"},
    "food": {"hi_dev": "खाना", "hi_rom": "khaanaa", "en": "food", "label_en": "food (खाना)", "label_hi": "खाना (food)"},
    "hindi": {"hi_dev": "हिंदी", "hi_rom": "hindii", "en": "Hindi", "label_en": "Hindi (हिंदी)", "label_hi": "हिंदी (Hindi)"},
    "english": {"hi_dev": "अंग्रेज़ी", "hi_rom": "angrezii", "en": "English", "label_en": "English (अंग्रेज़ी)", "label_hi": "अंग्रेज़ी (English)"},
    "book": {"hi_dev": "किताब", "hi_rom": "kitaab", "en": "a book", "uses_article": True, "label_en": "a book (किताब)", "label_hi": "किताब (a book)"},
    "apple": {"hi_dev": "सेब", "hi_rom": "seb", "en": "an apple", "uses_article": True, "label_en": "an apple (सेब)", "label_hi": "सेब (an apple)"},
    "tea": {"hi_dev": "चाय", "hi_rom": "chaay", "en": "tea", "label_en": "tea (चाय)", "label_hi": "चाय (tea)"},
    "home": {"hi_dev": "घर", "hi_rom": "ghar", "en": "home", "en_go": "home", "label_en": "home (घर)", "label_hi": "घर (home)"},
    "market": {
        "hi_dev": "बाज़ार",
        "hi_rom": "baazaar",
        "en": "the market",
        "en_go": "to the market",
        "uses_prep_with_go": True,
        "label_en": "market (बाज़ार)",
        "label_hi": "बाज़ार (market)",
    },
}


def _capitalize_first(text: str) -> str:
    if not text:
        return text
    return text[0].upper() + text[1:]


def build_sentence(req: BuildSentenceRequest) -> BuildSentenceResult:
    """Deterministically construct parallel Hindi (SOV) and English (SVO) sentences."""
    subj = SUBJECTS[req.subject]
    verb = VERBS[req.verb]
    obj = OBJECTS[req.obj] if req.obj else None

    gender = subj.get("forced_gender", req.subject_gender)
    hi_num = subj["hi_num"]

    # Determine Hindi agreement tag ('m_sg', 'f', 'm_pl')
    if gender == "f":
        hi_tag = "f"
    elif hi_num == "pl":
        hi_tag = "m_pl"
    else:
        hi_tag = "m_sg"

    # ------------------------------------------------------------------
    # 1. Construct Hindi Sentence (SOV)
    # ------------------------------------------------------------------
    hi_slots: list[SentenceSlot] = []
    hi_laws: list[str] = ["HI-LAW-01"]

    if req.is_question:
        hi_slots.append(SentenceSlot(role="Question", text="क्या", roman="kyaa", gloss="Yes/No question marker"))
        hi_laws.append("HI-LAW-10")

    hi_slots.append(
        SentenceSlot(
            role="Subject",
            text=subj["hi_dev"],
            roman=subj["hi_rom"],
            gloss=subj["label_en"],
        )
    )
    if req.subject in {"you_informal", "you_formal"}:
        hi_laws.append("HI-LAW-11")

    if obj is not None:
        hi_slots.append(
            SentenceSlot(
                role="Object",
                text=obj["hi_dev"],
                roman=obj["hi_rom"],
                gloss=obj["en"],
            )
        )

    # Conjunct verb prefix (e.g. पसंद for like, काम for work) sits before negation/verb
    if verb["hi_prefix"] is not None:
        pref_dev, pref_rom = verb["hi_prefix"]
        hi_slots.append(SentenceSlot(role="Complement", text=pref_dev, roman=pref_rom, gloss=f"conjunct noun for '{req.verb}'"))

    if req.polarity == "negative":
        hi_slots.append(SentenceSlot(role="Negation", text="नहीं", roman="nahiin", gloss="not"))
        hi_laws.append("HI-LAW-09")

    if req.tense == "habitual_present":
        part_suffix_dev = {"m_sg": "ता", "f": "ती", "m_pl": "ते"}[hi_tag]
        part_suffix_rom = {"m_sg": "taa", "f": "tii", "m_pl": "te"}[hi_tag]
        part_dev = f"{verb['hi_stem_dev']}{part_suffix_dev}"
        part_rom = f"{verb['hi_stem_rom']}{part_suffix_rom}"
        cop_dev, cop_rom = subj["hi_copula"]
        hi_slots.append(SentenceSlot(role="Verb", text=part_dev, roman=part_rom, gloss=f"habitual ({hi_tag})"))
        hi_slots.append(SentenceSlot(role="Auxiliary", text=cop_dev, roman=cop_rom, gloss="present copula"))
        hi_laws.extend(["HI-LAW-04", "HI-LAW-02"])

    elif req.tense == "continuous_present":
        prog_dev, prog_rom = {
            "m_sg": ("रहा", "rahaa"),
            "f": ("रही", "rahii"),
            "m_pl": ("रहे", "rahe"),
        }[hi_tag]
        cop_dev, cop_rom = subj["hi_copula"]
        hi_slots.append(SentenceSlot(role="Verb", text=verb["hi_stem_dev"], roman=verb["hi_stem_rom"], gloss="bare verb stem"))
        hi_slots.append(SentenceSlot(role="Aspect", text=prog_dev, roman=prog_rom, gloss=f"progressive ({hi_tag})"))
        hi_slots.append(SentenceSlot(role="Auxiliary", text=cop_dev, roman=cop_rom, gloss="present copula"))
        hi_laws.extend(["HI-LAW-05", "HI-LAW-02"])

    else:  # simple_future
        fut_dev, fut_rom = verb["hi_future"][subj["hi_future_key"]][gender]
        hi_slots.append(SentenceSlot(role="Verb", text=fut_dev, roman=fut_rom, gloss=f"future ({subj['hi_future_key']}, {gender})"))

    hi_punct_dev = "?" if req.is_question else "।"
    hi_punct_rom = "?" if req.is_question else "."
    hindi_devanagari = " ".join(s.text for s in hi_slots) + hi_punct_dev
    hindi_roman = " ".join(s.roman or s.text for s in hi_slots) + hi_punct_rom

    # ------------------------------------------------------------------
    # 2. Construct English Sentence (SVO)
    # ------------------------------------------------------------------
    en_slots: list[SentenceSlot] = []
    en_laws: list[str] = ["EN-LAW-01"]

    en_obj_text: str | None = None
    if obj is not None:
        if req.verb == "go" and "en_go" in obj:
            en_obj_text = obj["en_go"]
            if obj.get("uses_prep_with_go"):
                en_laws.append("EN-LAW-05")
        else:
            en_obj_text = obj["en"]
        if obj.get("uses_article"):
            en_laws.append("EN-LAW-04")

    en_subj = subj["en"]

    if req.tense == "habitual_present":
        if req.is_question:
            en_laws.append("EN-LAW-07")
            en_slots.append(SentenceSlot(role="Auxiliary", text=subj["en_do"], gloss="question do-support"))
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            if req.polarity == "negative":
                en_laws.append("EN-LAW-06")
                en_slots.append(SentenceSlot(role="Negation", text="not", gloss="negation"))
            en_slots.append(SentenceSlot(role="Verb", text=verb["en_base"], gloss="base verb"))
        elif req.polarity == "negative":
            en_laws.append("EN-LAW-06")
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            en_slots.append(SentenceSlot(role="Auxiliary", text=subj["en_do"], gloss="do-support"))
            en_slots.append(SentenceSlot(role="Negation", text="not", gloss="negation"))
            en_slots.append(SentenceSlot(role="Verb", text=verb["en_base"], gloss="base verb"))
        else:
            en_laws.append("EN-LAW-03")
            v_form = verb["en_3sg"] if subj["en_3sg"] else verb["en_base"]
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            en_slots.append(SentenceSlot(role="Verb", text=v_form, gloss="3rd-sg present" if subj["en_3sg"] else "present base"))

    elif req.tense == "continuous_present":
        en_laws.extend(["EN-LAW-02", "EN-LAW-09"])
        if req.is_question:
            en_slots.append(SentenceSlot(role="Auxiliary", text=subj["en_be"], gloss="be copula"))
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            if req.polarity == "negative":
                en_slots.append(SentenceSlot(role="Negation", text="not", gloss="negation"))
            en_slots.append(SentenceSlot(role="Verb", text=verb["en_ing"], gloss="present participle (-ing)"))
        else:
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            en_slots.append(SentenceSlot(role="Auxiliary", text=subj["en_be"], gloss="be copula"))
            if req.polarity == "negative":
                en_slots.append(SentenceSlot(role="Negation", text="not", gloss="negation"))
            en_slots.append(SentenceSlot(role="Verb", text=verb["en_ing"], gloss="present participle (-ing)"))

    else:  # simple_future
        if req.is_question:
            en_slots.append(SentenceSlot(role="Auxiliary", text="will", gloss="future modal"))
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            if req.polarity == "negative":
                en_slots.append(SentenceSlot(role="Negation", text="not", gloss="negation"))
            en_slots.append(SentenceSlot(role="Verb", text=verb["en_base"], gloss="base verb"))
        else:
            en_slots.append(SentenceSlot(role="Subject", text=en_subj, gloss="subject"))
            en_slots.append(SentenceSlot(role="Auxiliary", text="will", gloss="future modal"))
            if req.polarity == "negative":
                en_slots.append(SentenceSlot(role="Negation", text="not", gloss="negation"))
            en_slots.append(SentenceSlot(role="Verb", text=verb["en_base"], gloss="base verb"))

    if en_obj_text is not None:
        en_slots.append(SentenceSlot(role="Object", text=en_obj_text, gloss="object / complement"))

    en_punct = "?" if req.is_question else "."
    raw_en = " ".join(s.text for s in en_slots)
    english_text = _capitalize_first(raw_en) + en_punct

    # Deduplicate applied law lists preserving order
    hi_laws_dedup = list(dict.fromkeys(hi_laws))
    en_laws_dedup = list(dict.fromkeys(en_laws))

    return BuildSentenceResult(
        request=req,
        hindi_devanagari=hindi_devanagari,
        hindi_roman=hindi_roman,
        hindi_word_order="SOV",
        hindi_slots=hi_slots,
        hindi_applied_laws=hi_laws_dedup,
        english_text=english_text,
        english_word_order="SVO",
        english_slots=en_slots,
        english_applied_laws=en_laws_dedup,
    )


def get_builder_options() -> dict[str, Any]:
    """Return dynamic dropdown/chip options for the frontend Sentence Builder UI."""
    return {
        "subjects": [
            {"value": key, "label_en": meta["label_en"], "label_hi": meta["label_hi"]}
            for key, meta in SUBJECTS.items()
        ],
        "subject_genders": [
            {"value": "m", "label_en": "Masculine", "label_hi": "पुल्लिंग"},
            {"value": "f", "label_en": "Feminine", "label_hi": "स्त्रीलिंग"},
        ],
        "verbs": [
            {"value": key, "label_en": meta["label_en"], "label_hi": meta["label_hi"]}
            for key, meta in VERBS.items()
        ],
        "objects": [
            {"value": None, "label_en": "(None / Intransitive)", "label_hi": "(कोई नहीं)"},
            *[
                {"value": key, "label_en": meta["label_en"], "label_hi": meta["label_hi"]}
                for key, meta in OBJECTS.items()
            ],
        ],
        "tenses": [
            {"value": "habitual_present", "label_en": "Habitual Present", "label_hi": "सामान्य वर्तमान"},
            {"value": "continuous_present", "label_en": "Present Continuous", "label_hi": "अपूर्ण वर्तमान"},
            {"value": "simple_future", "label_en": "Simple Future", "label_hi": "सामान्य भविष्यत्"},
        ],
        "polarities": [
            {"value": "affirmative", "label_en": "Affirmative", "label_hi": "सकारात्मक"},
            {"value": "negative", "label_en": "Negative", "label_hi": "नकारात्मक"},
        ],
    }
