"""Deterministic Hindi Grammar Validation Engine (HI-LAW-01 through HI-LAW-12)."""

from __future__ import annotations

import re
from typing import Any

from lingualaw.grammar.models import LawViolation, TokenInfo, ValidationResult

try:
    from lingualaw.transliterate import roman_to_devanagari as _ext_roman_to_devanagari
except Exception:  # pragma: no cover - optional cross-module import
    _ext_roman_to_devanagari = None

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_LATIN_RE = re.compile(r"[A-Za-z]")
_PUNCT_TRAILING_RE = re.compile(r"([।?!.,]+)$")

# ---------------------------------------------------------------------------
# Deterministic Hindi Lexicons
# ---------------------------------------------------------------------------

PRONOUNS: dict[str, dict[str, Any]] = {
    "मैं": {"person": 1, "number": "sg", "politeness": "neutral", "gender": None, "copula": "हूँ", "gloss_en": "I"},
    "तू": {"person": 2, "number": "sg", "politeness": "intimate", "gender": None, "copula": "है", "gloss_en": "you (intimate)"},
    "तुम": {"person": 2, "number": "pl", "politeness": "familiar", "gender": None, "copula": "हो", "gloss_en": "you (familiar)"},
    "आप": {"person": 2, "number": "pl", "politeness": "formal", "gender": None, "copula": "हैं", "gloss_en": "you (formal)"},
    "यह": {"person": 3, "number": "sg", "politeness": "neutral", "gender": None, "copula": "है", "gloss_en": "this / he / she"},
    "वह": {"person": 3, "number": "sg", "politeness": "neutral", "gender": None, "copula": "है", "gloss_en": "that / he / she"},
    "हम": {"person": 1, "number": "pl", "politeness": "neutral", "gender": None, "copula": "हैं", "gloss_en": "we"},
    "ये": {"person": 3, "number": "pl", "politeness": "neutral", "gender": None, "copula": "हैं", "gloss_en": "these / they"},
    "वे": {"person": 3, "number": "pl", "politeness": "neutral", "gender": None, "copula": "हैं", "gloss_en": "those / they"},
    # Fused oblique / ergative / dative pronouns
    "मैंने": {"person": 1, "number": "sg", "case": "erg", "gloss_en": "I (erg.)"},
    "मुझे": {"person": 1, "number": "sg", "case": "dat", "gloss_en": "to me"},
    "तुझे": {"person": 2, "number": "sg", "case": "dat", "gloss_en": "to you (intimate)"},
    "तूने": {"person": 2, "number": "sg", "case": "erg", "gloss_en": "you (intimate, erg.)"},
    "तुम्हें": {"person": 2, "number": "pl", "case": "dat", "gloss_en": "to you (familiar)"},
    "तुमने": {"person": 2, "number": "pl", "case": "erg", "gloss_en": "you (familiar, erg.)"},
    "आपको": {"person": 2, "number": "pl", "case": "dat", "gloss_en": "to you (formal)"},
    "आपने": {"person": 2, "number": "pl", "case": "erg", "gloss_en": "you (formal, erg.)"},
    "हमें": {"person": 1, "number": "pl", "case": "dat", "gloss_en": "to us"},
    "हमने": {"person": 1, "number": "pl", "case": "erg", "gloss_en": "we (erg.)"},
    "उसे": {"person": 3, "number": "sg", "case": "dat", "gloss_en": "to him/her"},
    "उसने": {"person": 3, "number": "sg", "case": "erg", "gloss_en": "he/she (erg.)"},
    "इसे": {"person": 3, "number": "sg", "case": "dat", "gloss_en": "to this/him/her"},
    "इसने": {"person": 3, "number": "sg", "case": "erg", "gloss_en": "this/he/she (erg.)"},
    "उन्हें": {"person": 3, "number": "pl", "case": "dat", "gloss_en": "to them"},
    "उन्होंने": {"person": 3, "number": "pl", "case": "erg", "gloss_en": "they (erg.)"},
}

COPULAS: dict[str, dict[str, Any]] = {
    "हूँ": {"tense": "present", "person": 1, "number": "sg", "gloss_en": "am"},
    "है": {"tense": "present", "person": 3, "number": "sg", "gloss_en": "is"},
    "हैं": {"tense": "present", "person": 3, "number": "pl", "gloss_en": "are"},
    "हो": {"tense": "present", "person": 2, "number": "pl", "gloss_en": "are (familiar)"},
    "था": {"tense": "past", "gender": "m", "number": "sg", "gloss_en": "was (m.sg)"},
    "थी": {"tense": "past", "gender": "f", "number": "sg", "gloss_en": "was (f.sg)"},
    "थे": {"tense": "past", "gender": "m", "number": "pl", "gloss_en": "were (m.pl)"},
    "थीं": {"tense": "past", "gender": "f", "number": "pl", "gloss_en": "were (f.pl)"},
}

POSTPOSITIONS: dict[str, str] = {
    "ने": "ergative marker",
    "को": "to / dative-accusative",
    "में": "in",
    "पर": "on / at",
    "से": "from / with / by",
    "तक": "until / up to",
    "का": "of / 's (m.sg)",
    "के": "of / 's (m.pl/obl)",
    "की": "of / 's (f)",
    "लिए": "for",
}

# Oblique fusions for pronoun + postposition
PRONOUN_POSTPOSITION_FUSIONS: dict[tuple[str, str], str] = {
    ("मैं", "को"): "मुझे",
    ("मैं", "ने"): "मैंने",
    ("मैं", "से"): "मुझसे",
    ("तू", "को"): "तुझे",
    ("तू", "ने"): "तूने",
    ("तुम", "को"): "तुम्हें",
    ("तुम", "ने"): "तुमने",
    ("हम", "को"): "हमें",
    ("हम", "ने"): "हमने",
    ("आप", "को"): "आपको",
    ("आप", "ने"): "आपने",
    ("वह", "को"): "उसे",
    ("वह", "ने"): "उसने",
    ("वह", "में"): "उसमें",
    ("वह", "से"): "उससे",
    ("यह", "को"): "इसे",
    ("यह", "ने"): "इसने",
    ("वे", "को"): "उन्हें",
    ("वे", "ने"): "उन्होंने",
    ("ये", "को"): "इन्हें",
    ("ये", "ने"): "इन्होंने",
}

# Possessive paradigms: surface -> (base_key, form_tag)
# form_tag in {"m_sg", "m_pl_obl", "f"}
POSSESSIVE_PARADIGMS: dict[str, dict[str, str]] = {
    "मेरा": {"m_sg": "मेरा", "m_pl_obl": "मेरे", "f": "मेरी", "gloss_en": "my"},
    "तेरा": {"m_sg": "तेरा", "m_pl_obl": "तेरे", "f": "तेरी", "gloss_en": "your (intimate)"},
    "तुम्हारा": {"m_sg": "तुम्हारा", "m_pl_obl": "तुम्हारे", "f": "तुम्हारी", "gloss_en": "your (familiar)"},
    "हमारा": {"m_sg": "हमारा", "m_pl_obl": "हमारे", "f": "हमारी", "gloss_en": "our"},
    "आपका": {"m_sg": "आपका", "m_pl_obl": "आपके", "f": "आपकी", "gloss_en": "your (formal)"},
    "उसका": {"m_sg": "उसका", "m_pl_obl": "उसके", "f": "उसकी", "gloss_en": "his/her"},
    "उनका": {"m_sg": "उनका", "m_pl_obl": "उनके", "f": "उनकी", "gloss_en": "their"},
    "इसका": {"m_sg": "इसका", "m_pl_obl": "इसके", "f": "इसकी", "gloss_en": "its/his/her"},
    "का": {"m_sg": "का", "m_pl_obl": "के", "f": "की", "gloss_en": "'s / of"},
}

POSSESSIVE_LOOKUP: dict[str, tuple[str, str]] = {}
for _base, _forms in POSSESSIVE_PARADIGMS.items():
    for _tag in ("m_sg", "m_pl_obl", "f"):
        POSSESSIVE_LOOKUP[_forms[_tag]] = (_base, _tag)

# Nouns: surface -> {gender, number, oblique, gloss_en, animate?}
NOUNS: dict[str, dict[str, Any]] = {
    # Masculine -आ nouns (inflect to -ए in oblique / plural)
    "लड़का": {"gender": "m", "number": "sg", "oblique": "लड़के", "gloss_en": "boy"},
    "लड़के": {"gender": "m", "number": "pl", "oblique": "लड़के", "gloss_en": "boys / boy (obl)"},
    "कमरा": {"gender": "m", "number": "sg", "oblique": "कमरे", "gloss_en": "room"},
    "कमरे": {"gender": "m", "number": "pl", "oblique": "कमरे", "gloss_en": "rooms / room (obl)"},
    "बच्चा": {"gender": "m", "number": "sg", "oblique": "बच्चे", "gloss_en": "child"},
    "बच्चे": {"gender": "m", "number": "pl", "oblique": "बच्चे", "gloss_en": "children / child (obl)"},
    "दरवाज़ा": {"gender": "m", "number": "sg", "oblique": "दरवाज़े", "gloss_en": "door"},
    "दरवाज़े": {"gender": "m", "number": "pl", "oblique": "दरवाज़े", "gloss_en": "doors / door (obl)"},
    "कपड़ा": {"gender": "m", "number": "sg", "oblique": "कपड़े", "gloss_en": "cloth"},
    "कुत्ता": {"gender": "m", "number": "sg", "oblique": "कुत्ते", "gloss_en": "dog"},
    "केला": {"gender": "m", "number": "sg", "oblique": "केले", "gloss_en": "banana"},
    "बेटा": {"gender": "m", "number": "sg", "oblique": "बेटे", "gloss_en": "son"},
    "रास्ता": {"gender": "m", "number": "sg", "oblique": "रास्ते", "gloss_en": "road / way"},
    "खाना": {"gender": "m", "number": "sg", "oblique": "खाने", "gloss_en": "food"},
    "गाना": {"gender": "m", "number": "sg", "oblique": "गाने", "gloss_en": "song"},
    "पैसा": {"gender": "m", "number": "sg", "oblique": "पैसे", "gloss_en": "money"},
    "जूता": {"gender": "m", "number": "sg", "oblique": "जूते", "gloss_en": "shoe"},
    "महीना": {"gender": "m", "number": "sg", "oblique": "महीने", "gloss_en": "month"},
    # Masculine invariant nouns
    "घर": {"gender": "m", "number": "sg", "oblique": "घर", "gloss_en": "home / house"},
    "सेब": {"gender": "m", "number": "sg", "oblique": "सेब", "gloss_en": "apple"},
    "पानी": {"gender": "m", "number": "sg", "oblique": "पानी", "gloss_en": "water"},
    "दूध": {"gender": "m", "number": "sg", "oblique": "दूध", "gloss_en": "milk"},
    "स्कूल": {"gender": "m", "number": "sg", "oblique": "स्कूल", "gloss_en": "school"},
    "बाज़ार": {"gender": "m", "number": "sg", "oblique": "बाज़ार", "gloss_en": "market"},
    "दोस्त": {"gender": "m", "number": "sg", "oblique": "दोस्त", "gloss_en": "friend"},
    "भाई": {"gender": "m", "number": "sg", "oblique": "भाई", "gloss_en": "brother"},
    "आदमी": {"gender": "m", "number": "sg", "oblique": "आदमी", "gloss_en": "man"},
    "शहर": {"gender": "m", "number": "sg", "oblique": "शहर", "gloss_en": "city"},
    "देश": {"gender": "m", "number": "sg", "oblique": "देश", "gloss_en": "country"},
    "नाम": {"gender": "m", "number": "sg", "oblique": "नाम", "gloss_en": "name"},
    "काम": {"gender": "m", "number": "sg", "oblique": "काम", "gloss_en": "work"},
    "समय": {"gender": "m", "number": "sg", "oblique": "समय", "gloss_en": "time"},
    "दिन": {"gender": "m", "number": "sg", "oblique": "दिन", "gloss_en": "day"},
    "पत्र": {"gender": "m", "number": "sg", "oblique": "पत्र", "gloss_en": "letter"},
    "फल": {"gender": "m", "number": "sg", "oblique": "फल", "gloss_en": "fruit"},
    "राम": {"gender": "m", "number": "sg", "oblique": "राम", "gloss_en": "Ram"},
    "राहुल": {"gender": "m", "number": "sg", "oblique": "राहुल", "gloss_en": "Rahul"},
    # Feminine nouns
    "लड़की": {"gender": "f", "number": "sg", "oblique": "लड़की", "gloss_en": "girl"},
    "लड़कियाँ": {"gender": "f", "number": "pl", "oblique": "लड़कियों", "gloss_en": "girls"},
    "किताब": {"gender": "f", "number": "sg", "oblique": "किताब", "gloss_en": "book"},
    "किताबें": {"gender": "f", "number": "pl", "oblique": "किताबों", "gloss_en": "books"},
    "चाय": {"gender": "f", "number": "sg", "oblique": "चाय", "gloss_en": "tea"},
    "हिंदी": {"gender": "f", "number": "sg", "oblique": "हिंदी", "gloss_en": "Hindi"},
    "अंग्रेज़ी": {"gender": "f", "number": "sg", "oblique": "अंग्रेज़ी", "gloss_en": "English"},
    "मेज़": {"gender": "f", "number": "sg", "oblique": "मेज़", "gloss_en": "table"},
    "बहन": {"gender": "f", "number": "sg", "oblique": "बहन", "gloss_en": "sister"},
    "माँ": {"gender": "f", "number": "sg", "oblique": "माँ", "gloss_en": "mother"},
    "औरत": {"gender": "f", "number": "sg", "oblique": "औरत", "gloss_en": "woman"},
    "बेटी": {"gender": "f", "number": "sg", "oblique": "बेटी", "gloss_en": "daughter"},
    "गाड़ी": {"gender": "f", "number": "sg", "oblique": "गाड़ी", "gloss_en": "car / train"},
    "रोटी": {"gender": "f", "number": "sg", "oblique": "रोटी", "gloss_en": "bread / roti"},
    "सब्ज़ी": {"gender": "f", "number": "sg", "oblique": "सब्ज़ी", "gloss_en": "vegetable"},
    "कॉफी": {"gender": "f", "number": "sg", "oblique": "कॉफी", "gloss_en": "coffee"},
    "भाषा": {"gender": "f", "number": "sg", "oblique": "भाषा", "gloss_en": "language"},
    "बात": {"gender": "f", "number": "sg", "oblique": "बात", "gloss_en": "matter / talk"},
    "रात": {"gender": "f", "number": "sg", "oblique": "रात", "gloss_en": "night"},
    "सुबह": {"gender": "f", "number": "sg", "oblique": "सुबह", "gloss_en": "morning"},
    "कहानी": {"gender": "f", "number": "sg", "oblique": "कहानी", "gloss_en": "story"},
    "कुर्सी": {"gender": "f", "number": "sg", "oblique": "कुर्सी", "gloss_en": "chair"},
    "दुकान": {"gender": "f", "number": "sg", "oblique": "दुकान", "gloss_en": "shop"},
    "कलम": {"gender": "f", "number": "sg", "oblique": "कलम", "gloss_en": "pen"},
    "सीता": {"gender": "f", "number": "sg", "oblique": "सीता", "gloss_en": "Sita"},
    "प्रिया": {"gender": "f", "number": "sg", "oblique": "प्रिया", "gloss_en": "Priya"},
}

VERB_STEMS: dict[str, str] = {
    "खा": "eat",
    "पी": "drink",
    "जा": "go",
    "आ": "come",
    "पढ़": "read / study",
    "लिख": "write",
    "बोल": "speak",
    "सीख": "learn",
    "कर": "do",
    "देख": "see / watch",
    "सुन": "listen / hear",
    "सो": "sleep",
    "चल": "walk / move",
    "रह": "live / stay",
    "मिल": "meet / get",
    "दे": "give",
    "ले": "take",
    "बैठ": "sit",
    "उठ": "wake / rise",
    "खेल": "play",
    "बना": "make",
    "समझ": "understand",
    "जान": "know",
    "चाह": "want",
    "खरीद": "buy",
}

PROGRESSIVE_MARKERS: dict[str, dict[str, str]] = {
    "रहा": {"gender": "m", "number": "sg", "gloss_en": "progressive (m.sg)"},
    "रही": {"gender": "f", "number": "sg", "gloss_en": "progressive (f)"},
    "रहे": {"gender": "m", "number": "pl", "gloss_en": "progressive (m.pl/hon)"},
}

# Variable adjectives: base -> {m_sg, m_pl_obl, f, gloss_en}
VARIABLE_ADJECTIVES: dict[str, dict[str, str]] = {
    "अच्छा": {"m_sg": "अच्छा", "m_pl_obl": "अच्छे", "f": "अच्छी", "gloss_en": "good"},
    "बड़ा": {"m_sg": "बड़ा", "m_pl_obl": "बड़े", "f": "बड़ी", "gloss_en": "big"},
    "छोटा": {"m_sg": "छोटा", "m_pl_obl": "छोटे", "f": "छोटी", "gloss_en": "small"},
    "नया": {"m_sg": "नया", "m_pl_obl": "नए", "f": "नई", "gloss_en": "new"},
    "पुराना": {"m_sg": "पुराना", "m_pl_obl": "पुराने", "f": "पुरानी", "gloss_en": "old"},
    "ठंडा": {"m_sg": "ठंडा", "m_pl_obl": "ठंडे", "f": "ठंडी", "gloss_en": "cold"},
    "लंबा": {"m_sg": "लंबा", "m_pl_obl": "लंबे", "f": "लंबी", "gloss_en": "tall / long"},
    "मीठा": {"m_sg": "मीठा", "m_pl_obl": "मीठे", "f": "मीठी", "gloss_en": "sweet"},
    "सस्ता": {"m_sg": "सस्ता", "m_pl_obl": "सस्ते", "f": "सस्ती", "gloss_en": "cheap"},
    "महँगा": {"m_sg": "महँगा", "m_pl_obl": "महँगे", "f": "महँगी", "gloss_en": "expensive"},
    "काला": {"m_sg": "काला", "m_pl_obl": "काले", "f": "काली", "gloss_en": "black"},
    "कैसा": {"m_sg": "कैसा", "m_pl_obl": "कैसे", "f": "कैसी", "gloss_en": "how / what kind"},
}

VARIABLE_ADJ_LOOKUP: dict[str, tuple[str, str]] = {}
for _adj_base, _adj_forms in VARIABLE_ADJECTIVES.items():
    for _tag in ("m_sg", "m_pl_obl", "f"):
        VARIABLE_ADJ_LOOKUP[_adj_forms[_tag]] = (_adj_base, _tag)

INVARIANT_ADJECTIVES: dict[str, str] = {
    "सुंदर": "beautiful",
    "गरम": "hot",
    "खुश": "happy",
    "लाल": "red",
    "सफेद": "white",
    "साफ": "clean",
    "पसंद": "liked",
    "तैयार": "ready",
    "आसान": "easy",
    "मुश्किल": "difficult",
    "बीमार": "sick",
}

QUESTION_WORDS: dict[str, str] = {
    "क्या": "what / Yes-No marker",
    "कहाँ": "where",
    "कब": "when",
    "कौन": "who",
    "क्यों": "why",
    "कैसे": "how (m.pl/adv)",
    "कैसा": "how (m.sg)",
    "कैसी": "how (f)",
    "कितना": "how much (m.sg)",
    "कितने": "how many (m.pl)",
    "कितनी": "how much/many (f)",
}

NEGATIONS: dict[str, str] = {
    "नहीं": "not",
    "मत": "do not (imperative)",
    "न": "not / neither",
}

ADVERBS: dict[str, str] = {
    "रोज़": "daily",
    "आज": "today",
    "कल": "yesterday / tomorrow",
    "अभी": "right now",
    "यहाँ": "here",
    "वहाँ": "there",
    "बहुत": "very / much",
    "अंदर": "inside",
    "बाहर": "outside",
}

# Lightweight deterministic Romanized Hindi -> Devanagari vocabulary map
ROMAN_TO_DEV_LEXICON: dict[str, str] = {
    "main": "मैं",
    "mai": "मैं",
    "tu": "तू",
    "tuu": "तू",
    "tum": "तुम",
    "aap": "आप",
    "yah": "यह",
    "yeh": "यह",
    "vah": "वह",
    "woh": "वह",
    "wo": "वह",
    "ham": "हम",
    "hum": "हम",
    "ye": "ये",
    "ve": "वे",
    "hoon": "हूँ",
    "hun": "हूँ",
    "hu": "हूँ",
    "hai": "है",
    "hain": "हैं",
    "ho": "हो",
    "tha": "था",
    "thaa": "था",
    "thi": "थी",
    "thii": "थी",
    "the": "थे",
    "nahin": "नहीं",
    "nahiin": "नहीं",
    "nahi": "नहीं",
    "mat": "मत",
    "kya": "क्या",
    "kyaa": "क्या",
    "kahan": "कहाँ",
    "kahaan": "कहाँ",
    "kab": "कब",
    "kaun": "कौन",
    "kyon": "क्यों",
    "kaise": "कैसे",
    "kaisa": "कैसा",
    "kaisi": "कैसी",
    "khush": "खुश",
    "accha": "अच्छा",
    "acchaa": "अच्छा",
    "achha": "अच्छा",
    "acche": "अच्छे",
    "achhe": "अच्छे",
    "acchi": "अच्छी",
    "acchii": "अच्छी",
    "achhi": "अच्छी",
    "bada": "बड़ा",
    "badaa": "बड़ा",
    "bade": "बड़े",
    "badi": "बड़ी",
    "chhota": "छोटा",
    "chhote": "छोटे",
    "chhoti": "छोटी",
    "sundar": "सुंदर",
    "garam": "गरम",
    "thanda": "ठंडा",
    "ladka": "लड़का",
    "ladkaa": "लड़का",
    "ladke": "लड़के",
    "ladki": "लड़की",
    "ladkii": "लड़की",
    "kamra": "कमरा",
    "kamraa": "कमरा",
    "kamre": "कमरे",
    "ghar": "घर",
    "seb": "सेब",
    "paani": "पानी",
    "paanii": "पानी",
    "pani": "पानी",
    "chaay": "चाय",
    "chai": "चाय",
    "kitaab": "किताब",
    "kitab": "किताब",
    "hindi": "हिंदी",
    "hindii": "हिंदी",
    "angrezi": "अंग्रेज़ी",
    "baazaar": "बाज़ार",
    "bazaar": "बाज़ार",
    "skool": "स्कूल",
    "school": "स्कूल",
    "khaana": "खाना",
    "khana": "खाना",
    "mez": "मेज़",
    "mera": "मेरा",
    "meraa": "मेरा",
    "mere": "मेरे",
    "meri": "मेरी",
    "merii": "मेरी",
    "aapka": "आपका",
    "aapke": "आपके",
    "aapki": "आपकी",
    "tumhara": "तुम्हारा",
    "tumhare": "तुम्हारे",
    "tumhari": "तुम्हारी",
    "ne": "ने",
    "ko": "को",
    "men": "में",
    "mein": "में",
    "me": "में",
    "par": "पर",
    "se": "से",
    "ka": "का",
    "kaa": "का",
    "ke": "के",
    "ki": "की",
    "kii": "की",
    "mujhe": "मुझे",
    "mainne": "मैंने",
    "maine": "मैंने",
    "tujhe": "तुझे",
    "use": "उसे",
    "pasand": "पसंद",
    "raha": "रहा",
    "rahaa": "रहा",
    "rahi": "रही",
    "rahii": "रही",
    "rahe": "रहे",
    "khaata": "खाता",
    "khaataa": "खाता",
    "khata": "खाता",
    "khaati": "खाती",
    "khaatii": "खाती",
    "khati": "खाती",
    "khaate": "खाते",
    "khate": "खाते",
    "piita": "पीता",
    "piitaa": "पीता",
    "pita": "पीता",
    "piiti": "पीती",
    "piitii": "पीती",
    "piite": "पीते",
    "jaata": "जाता",
    "jaataa": "जाता",
    "jata": "जाता",
    "jaati": "जाती",
    "jaatii": "जाती",
    "jati": "जाती",
    "jaate": "जाते",
    "jate": "जाते",
    "siikhta": "सीखता",
    "siikhtaa": "सीखता",
    "sikhta": "सीखता",
    "siikhti": "सीखती",
    "siikhte": "सीखते",
    "sikhte": "सीखते",
    "padhta": "पढ़ता",
    "padhti": "पढ़ती",
    "padhte": "पढ़ते",
    "bolta": "बोलता",
    "bolti": "बोलती",
    "bolte": "बोलते",
    "khaa": "खा",
    "kha": "खा",
    "pii": "पी",
    "pi": "पी",
    "jaa": "जा",
    "ja": "जा",
    "padh": "पढ़",
    "likh": "लिख",
    "bol": "बोल",
    "siikh": "सीख",
    "sikh": "सीख",
    "kar": "कर",
    "dekh": "देख",
}


def _split_trailing_punct(text: str) -> tuple[str, str]:
    stripped = text.strip()
    m = _PUNCT_TRAILING_RE.search(stripped)
    if m:
        return stripped[: m.start()].strip(), m.group(1)
    return stripped, ""


def _parse_habitual(word: str) -> tuple[str, str] | None:
    """If word is a known verb stem + ता/ती/ते, return (stem, ending_tag)."""
    for suffix, tag in (("ता", "m_sg"), ("ती", "f"), ("ते", "m_pl")):
        if word.endswith(suffix) and len(word) > len(suffix):
            stem = word[: -len(suffix)]
            if stem in VERB_STEMS:
                return stem, tag
    return None


def _inflect_habitual(stem: str, tag: str) -> str:
    suffix = {"m_sg": "ता", "f": "ती", "m_pl": "ते"}[tag]
    return f"{stem}{suffix}"


def _inflect_progressive(tag: str) -> str:
    return {"m_sg": "रहा", "f": "रही", "m_pl": "रहे"}[tag]


class HindiGrammarEngine:
    """Deterministic Hindi grammar validator and auto-corrector."""

    lang: str = "hi"

    def normalize_input(self, text: str) -> str:
        """Normalize whitespace and convert Romanized Hindi to Devanagari if needed."""
        cleaned = " ".join(text.strip().split())
        if not cleaned:
            return ""
        # If input is Romanized (has Latin letters and no Devanagari), convert deterministically
        if _LATIN_RE.search(cleaned) and not _DEVANAGARI_RE.search(cleaned):
            body, punct = _split_trailing_punct(cleaned)
            converted: list[str] = []
            for raw_tok in body.split():
                tok_body, tok_punct = _split_trailing_punct(raw_tok)
                key = tok_body.lower()
                if key in ROMAN_TO_DEV_LEXICON:
                    dev = ROMAN_TO_DEV_LEXICON[key]
                elif _ext_roman_to_devanagari is not None:
                    dev = _ext_roman_to_devanagari(tok_body)
                else:
                    dev = tok_body
                converted.append(dev + tok_punct)
            return " ".join(converted) + punct
        return cleaned

    def tokenize(self, text: str) -> list[TokenInfo]:
        """Tokenize and morphologically tag Devanagari Hindi tokens."""
        body, _ = _split_trailing_punct(text)
        raw_tokens = [t for t in body.split() if t]
        result: list[TokenInfo] = []

        for idx, raw in enumerate(raw_tokens):
            tok, _ = _split_trailing_punct(raw)
            info = self._tag_token(idx, raw, tok)
            result.append(info)
        return result

    def _tag_token(self, idx: int, surface: str, norm: str) -> TokenInfo:
        if norm in NEGATIONS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="negation",
                lemma=norm,
                gloss_en=NEGATIONS[norm],
                gloss_hi="नकारात्मक",
            )
        if norm in QUESTION_WORDS:
            features: dict[str, Any] = {}
            if norm in VARIABLE_ADJ_LOOKUP:
                base, tag = VARIABLE_ADJ_LOOKUP[norm]
                features = {"variable_adj_base": base, "form": tag}
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="question",
                lemma=norm,
                gloss_en=QUESTION_WORDS[norm],
                gloss_hi="प्रश्नवाचक",
                features=features,
            )
        if norm in PRONOUNS:
            meta = PRONOUNS[norm]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="pronoun",
                lemma=norm,
                gloss_en=meta["gloss_en"],
                gloss_hi="सर्वनाम",
                features={k: v for k, v in meta.items() if k != "gloss_en"},
            )
        if norm in COPULAS:
            meta = COPULAS[norm]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="copula",
                lemma="होना",
                gloss_en=meta["gloss_en"],
                gloss_hi="सहायक क्रिया",
                features={k: v for k, v in meta.items() if k != "gloss_en"},
            )
        if norm in PROGRESSIVE_MARKERS:
            meta = PROGRESSIVE_MARKERS[norm]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="progressive",
                lemma="रहना",
                gloss_en=meta["gloss_en"],
                gloss_hi="निरंतर सूचक",
                features={"gender": meta["gender"], "number": meta["number"]},
            )
        if norm in POSSESSIVE_LOOKUP:
            base, tag = POSSESSIVE_LOOKUP[norm]
            is_post = base == "का"
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="postposition" if is_post else "possessive",
                lemma=base,
                gloss_en=POSSESSIVE_PARADIGMS[base]["gloss_en"],
                gloss_hi="संबंध कारक" if is_post else "संबंधवाचक सर्वनाम",
                features={"poss_base": base, "form": tag},
            )
        if norm in POSTPOSITIONS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="postposition",
                lemma=norm,
                gloss_en=POSTPOSITIONS[norm],
                gloss_hi="परसर्ग",
            )
        hab = _parse_habitual(norm)
        if hab is not None:
            stem, tag = hab
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="participle",
                lemma=f"{stem}ना",
                gloss_en=f"{VERB_STEMS[stem]} ({tag})",
                gloss_hi="वर्तमान कृदंत",
                features={"stem": stem, "form": tag},
            )
        if norm in VARIABLE_ADJ_LOOKUP:
            base, tag = VARIABLE_ADJ_LOOKUP[norm]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="adjective",
                lemma=base,
                gloss_en=VARIABLE_ADJECTIVES[base]["gloss_en"],
                gloss_hi="विशेषण",
                features={"variable_adj_base": base, "form": tag},
            )
        if norm in INVARIANT_ADJECTIVES:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="adjective",
                lemma=norm,
                gloss_en=INVARIANT_ADJECTIVES[norm],
                gloss_hi="विशेषण",
                features={"invariant": True},
            )
        if norm in NOUNS:
            meta = NOUNS[norm]
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="noun",
                lemma=norm,
                gloss_en=meta["gloss_en"],
                gloss_hi="संज्ञा",
                features={k: v for k, v in meta.items() if k != "gloss_en"},
            )
        if norm in VERB_STEMS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="verb",
                lemma=f"{norm}ना",
                gloss_en=VERB_STEMS[norm],
                gloss_hi="क्रिया धातु",
                features={"stem": norm},
            )
        if norm in ADVERBS:
            return TokenInfo(
                index=idx,
                surface=surface,
                normalized=norm,
                pos="adverb",
                lemma=norm,
                gloss_en=ADVERBS[norm],
                gloss_hi="क्रियाविशेषण",
            )
        return TokenInfo(
            index=idx,
            surface=surface,
            normalized=norm,
            pos="unknown",
            lemma=norm,
        )

    def _detect_subject(self, tokens: list[TokenInfo]) -> dict[str, Any] | None:
        """Identify the grammatical subject's person, number, gender, politeness, and expected copula."""
        if not tokens:
            return None

        start = 0
        # Skip leading Yes/No question marker 'क्या'
        if tokens[0].normalized == "क्या" and len(tokens) > 1:
            start = 1

        first = tokens[start]

        # If subject is already fused ergative/dative (e.g. मैंने, मुझे), do not enforce nominative subject agreement
        if first.pos == "pronoun" and first.features.get("case") in {"erg", "dat"}:
            return None

        # Check if followed immediately by ergative 'ने' or dative 'को'
        if start + 1 < len(tokens) and tokens[start + 1].normalized in {"ने", "को"}:
            return None

        # Demonstrative + Noun subject: e.g. 'वह लड़की', 'यह लड़का', 'वे लड़के'
        if first.normalized in {"यह", "वह", "ये", "वे"} and start + 1 < len(tokens):
            nxt = tokens[start + 1]
            if nxt.pos == "noun":
                num = "pl" if first.normalized in {"ये", "वे"} or nxt.features.get("number") == "pl" else "sg"
                return {
                    "index": start,
                    "span": [start, start + 1],
                    "surface": f"{first.normalized} {nxt.normalized}",
                    "person": 3,
                    "number": num,
                    "gender": nxt.features.get("gender"),
                    "politeness": "neutral",
                    "expected_copula": "हैं" if num == "pl" else "है",
                    "explicit_gender": nxt.features.get("gender") is not None,
                }

        if first.pos == "pronoun" and "copula" in first.features:
            return {
                "index": start,
                "span": [start],
                "surface": first.normalized,
                "person": first.features["person"],
                "number": first.features["number"],
                "gender": first.features.get("gender"),
                "politeness": first.features.get("politeness", "neutral"),
                "expected_copula": first.features["copula"],
                "explicit_gender": False,
            }

        if first.pos == "noun":
            num = first.features.get("number", "sg")
            return {
                "index": start,
                "span": [start],
                "surface": first.normalized,
                "person": 3,
                "number": num,
                "gender": first.features.get("gender"),
                "politeness": "neutral",
                "expected_copula": "हैं" if num == "pl" else "है",
                "explicit_gender": first.features.get("gender") is not None,
            }

        return None

    def validate(self, text: str) -> ValidationResult:
        """Validate a Hindi sentence (Devanagari or Romanized) and produce deterministic fixes."""
        normalized = self.normalize_input(text)
        body, punct = _split_trailing_punct(normalized)
        initial_tokens = self.tokenize(body)
        working = [t.normalized for t in initial_tokens]

        violations: list[LawViolation] = []
        applied_laws: list[str] = []

        def mark_law(law_id: str) -> None:
            if law_id not in applied_laws:
                applied_laws.append(law_id)

        if not working:
            return ValidationResult(
                lang=self.lang,
                input_text=text,
                normalized_text=normalized,
                valid=True,
                score=100,
                tokens=[],
                violations=[],
                corrected_sentence="",
                applied_laws=[],
            )

        # ------------------------------------------------------------------
        # 1. HI-LAW-06 & HI-LAW-07: Postpositions & Oblique Case
        # ------------------------------------------------------------------
        # Check English-style preposition order: postposition directly before a noun (e.g. 'में कमरा', 'पर मेज़')
        idx = 0
        while idx < len(working) - 1:
            w_cur = working[idx]
            w_nxt = working[idx + 1]
            if w_cur in {"में", "पर", "से", "तक"} and w_nxt in NOUNS:
                prev_is_noun_or_pron = idx > 0 and (working[idx - 1] in NOUNS or working[idx - 1] in PRONOUNS)
                if not prev_is_noun_or_pron:
                    mark_law("HI-LAW-06")
                    obl = NOUNS[w_nxt]["oblique"]
                    violations.append(
                        LawViolation(
                            law_id="HI-LAW-06",
                            severity="error",
                            message_en=f"Hindi postposition '{w_cur}' must follow the noun '{w_nxt}', not precede it.",
                            message_hi=f"हिंदी में परसर्ग '{w_cur}' संज्ञा '{w_nxt}' के बाद आना चाहिए, पहले नहीं।",
                            suggestion=f"{obl} {w_cur}",
                            span_tokens=[idx, idx + 1],
                        )
                    )
                    working[idx], working[idx + 1] = obl, w_cur
                    idx += 2
                    continue
            idx += 1

        # Check oblique case & pronoun fusion before postpositions
        i = 0
        while i < len(working) - 1:
            w_cur = working[i]
            w_nxt = working[i + 1]
            if w_nxt in POSTPOSITIONS:
                mark_law("HI-LAW-07")
                # Pronoun + postposition fusion
                if (w_cur, w_nxt) in PRONOUN_POSTPOSITION_FUSIONS:
                    fused = PRONOUN_POSTPOSITION_FUSIONS[(w_cur, w_nxt)]
                    violations.append(
                        LawViolation(
                            law_id="HI-LAW-07",
                            severity="error",
                            message_en=f"Pronoun '{w_cur}' + postposition '{w_nxt}' must fuse/shift into oblique form '{fused}'.",
                            message_hi=f"सर्वनाम '{w_cur}' और परसर्ग '{w_nxt}' मिलकर तिर्यक रूप '{fused}' बनते हैं।",
                            suggestion=fused,
                            span_tokens=[i, i + 1],
                        )
                    )
                    working[i : i + 2] = [fused]
                    continue
                # Masculine -आ noun before postposition -> -ए oblique
                if w_cur in NOUNS:
                    noun_meta = NOUNS[w_cur]
                    obl = noun_meta["oblique"]
                    if obl != w_cur:
                        violations.append(
                            LawViolation(
                                law_id="HI-LAW-07",
                                severity="error",
                                message_en=f"Noun '{w_cur}' must take the oblique form '{obl}' before postposition '{w_nxt}'.",
                                message_hi=f"परसर्ग '{w_nxt}' से पहले संज्ञा '{w_cur}' का तिर्यक रूप '{obl}' होना चाहिए।",
                                suggestion=f"{obl} {w_nxt}",
                                span_tokens=[i, i + 1],
                            )
                        )
                        working[i] = obl
            i += 1

        # ------------------------------------------------------------------
        # 2. HI-LAW-12: Possession Agreement (मेरा/मेरे/मेरी, का/के/की)
        # ------------------------------------------------------------------
        for i in range(len(working) - 1):
            w = working[i]
            if w in POSSESSIVE_LOOKUP:
                base, actual_form = POSSESSIVE_LOOKUP[w]
                # Find the possessed noun (immediately next, or after 1 adjective)
                noun_idx: int | None = None
                if working[i + 1] in NOUNS:
                    noun_idx = i + 1
                elif (
                    i + 2 < len(working)
                    and (working[i + 1] in VARIABLE_ADJ_LOOKUP or working[i + 1] in INVARIANT_ADJECTIVES)
                    and working[i + 2] in NOUNS
                ):
                    noun_idx = i + 2

                if noun_idx is not None:
                    mark_law("HI-LAW-12")
                    noun_word = working[noun_idx]
                    noun_meta = NOUNS[noun_word]
                    followed_by_post = noun_idx + 1 < len(working) and working[noun_idx + 1] in POSTPOSITIONS
                    if noun_meta["gender"] == "f":
                        expected_form = "f"
                    elif noun_meta["number"] == "pl" or followed_by_post:
                        expected_form = "m_pl_obl"
                    else:
                        expected_form = "m_sg"

                    if actual_form != expected_form:
                        fixed_poss = POSSESSIVE_PARADIGMS[base][expected_form]
                        g_label_en = "feminine" if noun_meta["gender"] == "f" else "masculine"
                        g_label_hi = "स्त्रीलिंग" if noun_meta["gender"] == "f" else "पुल्लिंग"
                        violations.append(
                            LawViolation(
                                law_id="HI-LAW-12",
                                severity="error",
                                message_en=(
                                    f"Possessive '{w}' must agree with the possessed {g_label_en} noun "
                                    f"'{noun_word}' → use '{fixed_poss} {noun_word}'."
                                ),
                                message_hi=(
                                    f"संबंध कारक '{w}' का मेल {g_label_hi} संज्ञा '{noun_word}' से होना चाहिए "
                                    f"→ '{fixed_poss} {noun_word}' प्रयोग करें।"
                                ),
                                suggestion=f"{fixed_poss} {noun_word}",
                                span_tokens=[i, noun_idx],
                            )
                        )
                        working[i] = fixed_poss

        # ------------------------------------------------------------------
        # 3. HI-LAW-09: Negation Placement ('नहीं' right before verb)
        # ------------------------------------------------------------------
        if len(working) >= 2 and working[-1] == "नहीं":
            mark_law("HI-LAW-09")
            # Find where the verb cluster starts (participle, verb stem + progressive, or copula)
            insert_at = len(working) - 1
            for j in range(len(working) - 2, -1, -1):
                if _parse_habitual(working[j]) is not None:
                    insert_at = j
                    break
                if working[j] in PROGRESSIVE_MARKERS and j > 0 and working[j - 1] in VERB_STEMS:
                    insert_at = j - 1
                    break
                if working[j] in COPULAS:
                    insert_at = j
            working.pop()  # remove trailing नहीं
            working.insert(insert_at, "नहीं")
            violations.append(
                LawViolation(
                    law_id="HI-LAW-09",
                    severity="error",
                    message_en="Negation 'नहीं' must be placed immediately before the main verb (or copula), not at the end of the sentence.",
                    message_hi="नकारात्मक शब्द 'नहीं' को वाक्य के अंत में नहीं, बल्कि मुख्य क्रिया (या सहायक क्रिया) से ठीक पहले रखें।",
                    suggestion=" ".join(working),
                    span_tokens=[len(working) - 1],
                )
            )
        elif len(working) >= 3 and working[0] == "नहीं" and working[1] in PRONOUNS:
            mark_law("HI-LAW-09")
            insert_at = len(working) - 1
            for j in range(len(working) - 1, 0, -1):
                if _parse_habitual(working[j]) is not None:
                    insert_at = j
                    break
                if working[j] in PROGRESSIVE_MARKERS and j > 1 and working[j - 1] in VERB_STEMS:
                    insert_at = j - 1
                    break
                if working[j] in COPULAS:
                    insert_at = j
            working.pop(0)
            working.insert(insert_at - 1, "नहीं")
            violations.append(
                LawViolation(
                    law_id="HI-LAW-09",
                    severity="error",
                    message_en="Place 'नहीं' right before the verb rather than before the subject.",
                    message_hi="'नहीं' को कर्ता से पहले नहीं, बल्कि क्रिया से ठीक पहले रखें।",
                    suggestion=" ".join(working),
                    span_tokens=[0],
                )
            )

        # ------------------------------------------------------------------
        # 4. HI-LAW-01: SOV Word Order Check (detect SVO: Verb + Copula + Object)
        # ------------------------------------------------------------------
        # Look for a verb+copula cluster followed by trailing noun/object tokens
        copula_indices = [idx for idx, w in enumerate(working) if w in COPULAS]
        if copula_indices:
            c_idx = copula_indices[0]
            if c_idx < len(working) - 1:
                trailing = working[c_idx + 1 :]
                # Verify there is a verb participle or progressive before the copula and trailing contains a noun
                has_verb_before = (
                    (c_idx >= 1 and _parse_habitual(working[c_idx - 1]) is not None)
                    or (c_idx >= 2 and working[c_idx - 1] in PROGRESSIVE_MARKERS and working[c_idx - 2] in VERB_STEMS)
                )
                has_trailing_obj = any(w in NOUNS for w in trailing)
                if has_verb_before and has_trailing_obj:
                    mark_law("HI-LAW-01")
                    # Determine start of verb phrase (including optional 'नहीं')
                    if c_idx >= 2 and working[c_idx - 1] in PROGRESSIVE_MARKERS and working[c_idx - 2] in VERB_STEMS:
                        vp_start = c_idx - 2
                    else:
                        vp_start = c_idx - 1
                    if vp_start > 0 and working[vp_start - 1] == "नहीं":
                        vp_start -= 1

                    prefix = working[:vp_start]
                    verb_phrase = working[vp_start : c_idx + 1]
                    reordered = prefix + trailing + verb_phrase
                    violations.append(
                        LawViolation(
                            law_id="HI-LAW-01",
                            severity="error",
                            message_en=(
                                f"Hindi uses SOV word order: move object '{' '.join(trailing)}' "
                                f"before the verb '{' '.join(verb_phrase)}'."
                            ),
                            message_hi=(
                                f"हिंदी में SOV शब्द क्रम होता है: कर्म '{' '.join(trailing)}' को "
                                f"क्रिया '{' '.join(verb_phrase)}' से पहले रखें।"
                            ),
                            suggestion=" ".join(reordered),
                            span_tokens=list(range(vp_start, len(working))),
                        )
                    )
                    working = reordered

        # Re-tokenize working list for subject and agreement checks
        cur_tokens = self.tokenize(" ".join(working))
        subject = self._detect_subject(cur_tokens)

        # ------------------------------------------------------------------
        # 5. HI-LAW-03: Adjective Agreement (Attributive & Predicative)
        # ------------------------------------------------------------------
        # 5a. Attributive variable adjective before noun
        for i in range(len(working) - 1):
            w = working[i]
            nxt = working[i + 1]
            if w in VARIABLE_ADJ_LOOKUP and nxt in NOUNS:
                base, actual_form = VARIABLE_ADJ_LOOKUP[w]
                if base == "कैसा":
                    continue
                mark_law("HI-LAW-03")
                noun_meta = NOUNS[nxt]
                followed_by_post = i + 2 < len(working) and working[i + 2] in POSTPOSITIONS
                if noun_meta["gender"] == "f":
                    expected_form = "f"
                elif noun_meta["number"] == "pl" or followed_by_post:
                    expected_form = "m_pl_obl"
                else:
                    expected_form = "m_sg"
                if actual_form != expected_form:
                    fixed_adj = VARIABLE_ADJECTIVES[base][expected_form]
                    violations.append(
                        LawViolation(
                            law_id="HI-LAW-03",
                            severity="error",
                            message_en=f"Adjective '{w}' must agree with noun '{nxt}' → '{fixed_adj} {nxt}'.",
                            message_hi=f"विशेषण '{w}' का मेल संज्ञा '{nxt}' के लिंग-वचन से होना चाहिए → '{fixed_adj} {nxt}'।",
                            suggestion=f"{fixed_adj} {nxt}",
                            span_tokens=[i, i + 1],
                        )
                    )
                    working[i] = fixed_adj

        # 5b. Predicative variable adjective before copula (e.g. 'तुम अच्छा हो' -> 'तुम अच्छे हो')
        if subject is not None and len(working) >= 3 and working[-1] in COPULAS:
            pred_idx = len(working) - 2
            if working[pred_idx] == "नहीं" and pred_idx >= 1:
                pred_idx -= 1
            pred_w = working[pred_idx]
            if pred_w in VARIABLE_ADJ_LOOKUP:
                base, actual_form = VARIABLE_ADJ_LOOKUP[pred_w]
                mark_law("HI-LAW-03")
                expected_adj_form: str | None = None
                if subject["explicit_gender"]:
                    if subject["gender"] == "f":
                        expected_adj_form = "f"
                    elif subject["number"] == "pl":
                        expected_adj_form = "m_pl_obl"
                    else:
                        expected_adj_form = "m_sg"
                elif subject["number"] == "pl":
                    # For तुम / आप / हम / वे: masculine plural requires -ए (never -आ); -ई is valid for female speakers/addressees
                    if actual_form == "m_sg":
                        expected_adj_form = "m_pl_obl"
                elif subject["number"] == "sg" and actual_form == "m_pl_obl":
                    expected_adj_form = "m_sg"

                if expected_adj_form is not None and actual_form != expected_adj_form:
                    fixed_adj = VARIABLE_ADJECTIVES[base][expected_adj_form]
                    violations.append(
                        LawViolation(
                            law_id="HI-LAW-03",
                            severity="error",
                            message_en=(
                                f"Adjective '{pred_w}' must agree with subject '{subject['surface']}' → '{fixed_adj}'."
                            ),
                            message_hi=(
                                f"विशेषण '{pred_w}' को कर्ता '{subject['surface']}' के अनुसार '{fixed_adj}' होना चाहिए।"
                            ),
                            suggestion=fixed_adj,
                            span_tokens=[pred_idx],
                        )
                    )
                    working[pred_idx] = fixed_adj

        # ------------------------------------------------------------------
        # 6. HI-LAW-04 & HI-LAW-05: Habitual & Progressive Participle Agreement
        # ------------------------------------------------------------------
        if subject is not None:
            for i, w in enumerate(working):
                hab = _parse_habitual(w)
                if hab is not None:
                    mark_law("HI-LAW-04")
                    stem, actual_tag = hab
                    expected_tag = self._expected_participle_tag(subject, actual_tag)
                    if expected_tag is not None and actual_tag != expected_tag:
                        fixed_part = _inflect_habitual(stem, expected_tag)
                        violations.append(
                            LawViolation(
                                law_id="HI-LAW-04",
                                severity="error",
                                message_en=(
                                    f"Habitual participle '{w}' does not agree with subject "
                                    f"'{subject['surface']}' → use '{fixed_part}'."
                                ),
                                message_hi=(
                                    f"सामान्य वर्तमान कृदंत '{w}' कर्ता '{subject['surface']}' से मेल नहीं खाता "
                                    f"→ '{fixed_part}' प्रयोग करें।"
                                ),
                                suggestion=fixed_part,
                                span_tokens=[i],
                            )
                        )
                        working[i] = fixed_part

                elif w in PROGRESSIVE_MARKERS:
                    mark_law("HI-LAW-05")
                    actual_tag = {"रहा": "m_sg", "रही": "f", "रहे": "m_pl"}[w]
                    expected_tag = self._expected_participle_tag(subject, actual_tag)
                    if expected_tag is not None and actual_tag != expected_tag:
                        fixed_prog = _inflect_progressive(expected_tag)
                        violations.append(
                            LawViolation(
                                law_id="HI-LAW-05",
                                severity="error",
                                message_en=(
                                    f"Progressive marker '{w}' does not agree with subject "
                                    f"'{subject['surface']}' → use '{fixed_prog}'."
                                ),
                                message_hi=(
                                    f"निरंतर सूचक '{w}' कर्ता '{subject['surface']}' से मेल नहीं खाता "
                                    f"→ '{fixed_prog}' प्रयोग करें।"
                                ),
                                suggestion=fixed_prog,
                                span_tokens=[i],
                            )
                        )
                        working[i] = fixed_prog

        # ------------------------------------------------------------------
        # 7. HI-LAW-02: Subject–Copula Agreement
        # ------------------------------------------------------------------
        if subject is not None and working and working[-1] in COPULAS:
            actual_copula = working[-1]
            if COPULAS[actual_copula]["tense"] == "present":
                mark_law("HI-LAW-02")
                expected_copula = subject["expected_copula"]
                if actual_copula != expected_copula:
                    violations.append(
                        LawViolation(
                            law_id="HI-LAW-02",
                            severity="error",
                            message_en=(
                                f"Subject '{subject['surface']}' requires present copula "
                                f"'{expected_copula}', not '{actual_copula}'."
                            ),
                            message_hi=(
                                f"कर्ता '{subject['surface']}' के साथ सहायक क्रिया "
                                f"'{expected_copula}' आनी चाहिए, '{actual_copula}' नहीं।"
                            ),
                            suggestion=expected_copula,
                            span_tokens=[subject["index"], len(working) - 1],
                        )
                    )
                    working[-1] = expected_copula

        # Add baseline word order law if sentence has Subject + Verb
        if any(_parse_habitual(w) is not None or w in PROGRESSIVE_MARKERS for w in working):
            mark_law("HI-LAW-01")
        if working and working[0] == "क्या":
            mark_law("HI-LAW-10")

        corrected_sentence = " ".join(working) + punct
        valid = len(violations) == 0
        score = max(0, 100 - len(violations) * 20)

        return ValidationResult(
            lang=self.lang,
            input_text=text,
            normalized_text=normalized,
            valid=valid,
            score=score,
            tokens=initial_tokens,
            violations=violations,
            corrected_sentence=corrected_sentence,
            applied_laws=applied_laws,
        )

    @staticmethod
    def _expected_participle_tag(subject: dict[str, Any], actual_tag: str) -> str | None:
        """Return the expected participle tag ('m_sg', 'f', 'm_pl') if actual_tag violates agreement."""
        if subject["explicit_gender"]:
            if subject["gender"] == "f":
                return "f"
            return "m_pl" if subject["number"] == "pl" else "m_sg"

        if subject["number"] == "pl":
            # तुम / आप / हम / वे: m_sg (-ता / रहा) is always wrong; f (-ती / रही) is valid for female subjects
            if actual_tag == "m_sg":
                return "m_pl"
            return actual_tag

        # Singular pronoun without explicit gender (मैं, तू, वह, यह): m_sg and f are valid; m_pl is wrong
        if actual_tag == "m_pl":
            return "m_sg"
        return actual_tag
