"""Pure-Python deterministic phonetic transliteration engine (Roman <-> Devanagari)."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

# Unicode constants
HALANT = "\u094d"       # ्
ANUSVARA = "\u0902"     # ं
CHANDRABINDU = "\u0901" # ँ
VISARGA = "\u0903"      # ः
NUKTA = "\u093c"        # ़
DANDA = "\u0964"        # ।

# Independent vowels (longest keys first when matching)
VOWELS_INDEPENDENT: dict[str, tuple[str, str]] = {
    "aa": ("आ", "long 'aa' as in 'father'"),
    "ee": ("ई", "long 'ee' as in 'see'"),
    "ii": ("ई", "long 'ee' as in 'see'"),
    "oo": ("ऊ", "long 'oo' as in 'moon'"),
    "uu": ("ऊ", "long 'oo' as in 'moon'"),
    "ai": ("ऐ", "'ai' as in 'cat' / 'pair'"),
    "au": ("औ", "'au' as in 'caught'"),
    "Ri": ("ऋ", "vocalic 'ri'"),
    "A": ("आ", "long 'aa' as in 'father'"),
    "I": ("ई", "long 'ee' as in 'see'"),
    "U": ("ऊ", "long 'oo' as in 'moon'"),
    "a": ("अ", "short 'a' (schwa) as in 'about'"),
    "i": ("इ", "short 'i' as in 'sit'"),
    "u": ("उ", "short 'u' as in 'put'"),
    "e": ("ए", "'e' as in 'may'"),
    "o": ("ओ", "'o' as in 'go'"),
}

# Dependent vowel signs (matras)
VOWELS_MATRA: dict[str, tuple[str, str]] = {
    "aa": ("ा", "long 'aa' matra"),
    "ee": ("ी", "long 'ee' matra"),
    "ii": ("ी", "long 'ee' matra"),
    "oo": ("ू", "long 'oo' matra"),
    "uu": ("ू", "long 'oo' matra"),
    "ai": ("ै", "'ai' matra"),
    "au": ("ौ", "'au' matra"),
    "Ri": ("ृ", "vocalic 'ri' matra"),
    "A": ("ा", "long 'aa' matra"),
    "I": ("ी", "long 'ee' matra"),
    "U": ("ू", "long 'oo' matra"),
    "a": ("", "inherent 'a' (schwa)"),
    "i": ("ि", "short 'i' matra"),
    "u": ("ु", "short 'u' matra"),
    "e": ("े", "'e' matra"),
    "o": ("ो", "'o' matra"),
}

# Consonants (longest tokens first when matching)
CONSONANTS: dict[str, tuple[str, str]] = {
    "chh": ("छ", "aspirated 'chh'"),
    "ksh": ("क्ष", "conjunct 'ksh'"),
    "gya": ("ज्ञ", "conjunct 'gy'"),  # handled specially if needed, keep 'gy' below
    "kh": ("ख", "aspirated 'kh'"),
    "gh": ("घ", "aspirated 'gh'"),
    "ch": ("च", "'ch' as in 'chair'"),
    "jh": ("झ", "aspirated 'jh'"),
    "Th": ("ठ", "retroflex aspirated 'Th'"),
    "Dh": ("ढ", "retroflex aspirated 'Dh'"),
    "th": ("थ", "dental aspirated 'th'"),
    "dh": ("ध", "dental aspirated 'dh'"),
    "ph": ("फ", "aspirated 'ph' / 'f'"),
    "bh": ("भ", "aspirated 'bh'"),
    "sh": ("श", "'sh' as in 'ship'"),
    "Sh": ("ष", "retroflex 'Sh'"),
    "gy": ("ज्ञ", "conjunct 'gy'"),
    "tr": ("त्र", "conjunct 'tr'"),
    "ng": ("ङ", "velar 'ng'"),
    "ny": ("ञ", "palatal 'ny'"),
    "Rh": ("ढ़", "retroflex flapped 'Rh'"),
    "T": ("ट", "retroflex 'T'"),
    "D": ("ड", "retroflex 'D'"),
    "N": ("ण", "retroflex 'N'"),
    "R": ("ड़", "retroflex flapped 'R'"),
    "S": ("ष", "retroflex 'Sh'"),
    "k": ("क", "'k' as in 'kite'"),
    "g": ("ग", "'g' as in 'go'"),
    "j": ("ज", "'j' as in 'jam'"),
    "t": ("त", "soft dental 't'"),
    "d": ("द", "soft dental 'd'"),
    "n": ("न", "'n' as in 'no'"),
    "p": ("प", "'p' as in 'pin'"),
    "f": ("फ़", "'f' as in 'fan'"),
    "b": ("ब", "'b' as in 'bat'"),
    "m": ("म", "'m' as in 'mat'"),
    "y": ("य", "'y' as in 'yes'"),
    "r": ("र", "tapped 'r'"),
    "l": ("ल", "'l' as in 'let'"),
    "v": ("व", "'v/w'"),
    "w": ("व", "'w/v'"),
    "s": ("स", "'s' as in 'sun'"),
    "h": ("ह", "'h' as in 'hat'"),
    "z": ("ज़", "'z' as in 'zoo'"),
    "q": ("क़", "uvular 'q'"),
    "c": ("क", "hard 'k'"),
}
# Remove 'gya' from CONSONANTS so 'gy' handles the consonant and 'a'/'aa' handles the vowel
CONSONANTS.pop("gya", None)

VOWEL_KEYS_SORTED = sorted(VOWELS_INDEPENDENT.keys(), key=len, reverse=True)
CONSONANT_KEYS_SORTED = sorted(CONSONANTS.keys(), key=len, reverse=True)

# High-frequency natural Hinglish / phonetic words whose standard Devanagari spelling
# uses nasalization, retroflexes, or long vowels not obvious from casual English spelling.
COMMON_ROMAN_WORDS: dict[str, str] = {
    "main": "मैं",
    "mein": "में",
    "me": "में",
    "hai": "है",
    "hain": "हैं",
    "hoon": "हूँ",
    "hun": "हूँ",
    "ho": "हो",
    "nahin": "नहीं",
    "nahi": "नहीं",
    "haan": "हाँ",
    "han": "हाँ",
    "hindi": "हिंदी",
    "namaste": "नमस्ते",
    "namaskar": "नमस्कार",
    "dhanyavaad": "धन्यवाद",
    "dhanyawad": "धन्यवाद",
    "shukriya": "शुक्रिया",
    "kya": "क्या",
    "kyaa": "क्या",
    "aap": "आप",
    "aapka": "आपका",
    "aapki": "आपकी",
    "aapke": "आपके",
    "tum": "तुम",
    "tumhara": "तुम्हारा",
    "tumhari": "तुम्हारी",
    "tumhare": "तुम्हारे",
    "mera": "मेरा",
    "meri": "मेरी",
    "mere": "मेरे",
    "mujhe": "मुझे",
    "mujhko": "मुझको",
    "hum": "हम",
    "ham": "हम",
    "hamara": "हमारा",
    "hamari": "हमारी",
    "hamare": "हमारे",
    "woh": "वह",
    "wo": "वह",
    "vah": "वह",
    "yeh": "यह",
    "ye": "यह",
    "yah": "यह",
    "paani": "पानी",
    "pani": "पानी",
    "khaana": "खाना",
    "khana": "खाना",
    "peena": "पीना",
    "pina": "पीना",
    "bharat": "भारत",
    "bhaarat": "भारत",
    "kaise": "कैसे",
    "kaisa": "कैसा",
    "kaisi": "कैसी",
    "kahan": "कहाँ",
    "kahaan": "कहाँ",
    "yahan": "यहाँ",
    "yahaan": "यहाँ",
    "wahan": "वहाँ",
    "wahaan": "वहाँ",
    "vahan": "वहाँ",
    "kyon": "क्यों",
    "kyun": "क्यों",
    "kyunki": "क्योंकि",
    "theek": "ठीक",
    "thik": "ठीक",
    "achha": "अच्छा",
    "accha": "अच्छा",
    "achhi": "अच्छी",
    "acchi": "अच्छी",
    "achhe": "अच्छे",
    "acche": "अच्छे",
    "bahut": "बहुत",
    "bohot": "बहुत",
    "kripya": "कृपया",
    "kripaya": "कृपया",
    "kripa": "कृपा",
    "krishna": "कृष्ण",
    "ri": "ऋ",
    "rishi": "ऋषि",
    "ritu": "ऋतु",
    "maaf": "माफ़",
    "kijiye": "कीजिए",
    "chahiye": "चाहिए",
    "chai": "चाय",
    "roti": "रोटी",
    "sabzi": "सब्ज़ी",
    "dost": "दोस्त",
    "pyaar": "प्यार",
    "pyar": "प्यार",
    "ghar": "घर",
    "kitna": "कितना",
    "kitni": "कितनी",
    "kitne": "कितने",
    "kaun": "कौन",
    "kab": "कब",
    "ab": "अब",
    "abhi": "अभी",
    "aaj": "आज",
    "kal": "कल",
    "subah": "सुबह",
    "shaam": "शाम",
    "raat": "रात",
    "aur": "और",
    "lekin": "लेकिन",
    "agar": "अगर",
    "toh": "तो",
    "bhi": "भी",
    "ji": "जी",
    "tha": "था",
    "thi": "थी",
    "the": "थे",
    "hoga": "होगा",
    "hogi": "होगी",
    "honge": "होंगे",
    "sakta": "सकता",
    "sakti": "सकती",
    "sakte": "सकते",
    "ladka": "लड़का",
    "ladki": "लड़की",
    "bada": "बड़ा",
    "badi": "बड़ी",
    "bade": "बड़े",
    "chhota": "छोटा",
    "chota": "छोटा",
    "chhoti": "छोटी",
    "choti": "छोटी",
    "padhna": "पढ़ना",
    "likhna": "लिखना",
    "bolna": "बोलना",
    "sunna": "सुनना",
    "dekhna": "देखना",
    "jaana": "जाना",
    "jana": "जाना",
    "aana": "आना",
    "karna": "करना",
    "hona": "होना",
    "samajhna": "समझना",
    "samajh": "समझ",
    "madad": "मदद",
    "ka": "का",
    "ki": "की",
    "ke": "के",
    "ko": "को",
    "se": "से",
    "par": "पर",
    "ne": "ने",
    "tak": "तक",
}

# Reverse map for iconic Devanagari words so roundtrip romanization stays completely natural
COMMON_DEVANAGARI_WORDS: dict[str, str] = {
    "मैं": "main",
    "में": "mein",
    "है": "hai",
    "हैं": "hain",
    "हूँ": "hoon",
    "हो": "ho",
    "नहीं": "nahin",
    "हाँ": "haan",
    "हिंदी": "hindi",
    "हिन्दी": "hindi",
    "नमस्ते": "namaste",
    "नमस्कार": "namaskar",
    "धन्यवाद": "dhanyavaad",
    "शुक्रिया": "shukriya",
    "क्या": "kya",
    "आप": "aap",
    "तुम": "tum",
    "मेरा": "mera",
    "मेरी": "meri",
    "मेरे": "mere",
    "मुझे": "mujhe",
    "हम": "hum",
    "वह": "vah",
    "यह": "yah",
    "पानी": "paani",
    "खाना": "khaana",
    "भारत": "bharat",
    "कैसे": "kaise",
    "कहाँ": "kahan",
    "यहाँ": "yahan",
    "वहाँ": "wahan",
    "क्यों": "kyon",
    "ठीक": "theek",
    "अच्छा": "achha",
    "बहुत": "bahut",
    "कृपया": "kripya",
    "माफ़": "maaf",
    "चाहिए": "chahiye",
    "चाय": "chai",
    "दोस्त": "dost",
    "घर": "ghar",
    "और": "aur",
    "का": "ka",
    "की": "ki",
    "के": "ke",
    "को": "ko",
    "से": "se",
    "पर": "par",
    "ने": "ne",
}

# Devanagari -> Roman character tables
DEV_INDEPENDENT_VOWELS: dict[str, str] = {
    "अ": "a",
    "आ": "aa",
    "इ": "i",
    "ई": "ee",
    "उ": "u",
    "ऊ": "oo",
    "ऋ": "ri",
    "ए": "e",
    "ऐ": "ai",
    "ओ": "o",
    "औ": "au",
    "ऑ": "o",
}

DEV_MATRAS: dict[str, str] = {
    "ा": "aa",
    "ि": "i",
    "ी": "ee",
    "ु": "u",
    "ू": "oo",
    "ृ": "ri",
    "े": "e",
    "ै": "ai",
    "ो": "o",
    "ौ": "au",
    "ॉ": "o",
}

DEV_CONSONANTS: dict[str, str] = {
    "क": "k",
    "ख": "kh",
    "ग": "g",
    "घ": "gh",
    "ङ": "ng",
    "च": "ch",
    "छ": "chh",
    "ज": "j",
    "झ": "jh",
    "ञ": "ny",
    "ट": "t",
    "ठ": "th",
    "ड": "d",
    "ढ": "dh",
    "ण": "n",
    "त": "t",
    "थ": "th",
    "द": "d",
    "ध": "dh",
    "न": "n",
    "प": "p",
    "फ": "ph",
    "ब": "b",
    "भ": "bh",
    "म": "m",
    "य": "y",
    "र": "r",
    "ल": "l",
    "ळ": "l",
    "व": "v",
    "श": "sh",
    "ष": "sh",
    "स": "s",
    "ह": "h",
}

DEV_NUKTA_CONSONANTS: dict[str, str] = {
    "क़": "q",
    "ख़": "kh",
    "ग़": "gh",
    "ज़": "z",
    "ड़": "r",
    "ढ़": "rh",
    "फ़": "f",
    "य़": "y",
    # Precomposed NFC forms
    "क़": "q",
    "ख़": "kh",
    "ग़": "gh",
    "ज़": "z",
    "ड़": "r",
    "ढ़": "rh",
    "फ़": "f",
    "य़": "y",
}

DEV_DIGITS: dict[str, str] = {
    "०": "0",
    "१": "1",
    "२": "2",
    "३": "3",
    "४": "4",
    "५": "5",
    "६": "6",
    "७": "7",
    "८": "8",
    "९": "9",
}


def detect_script(text: str) -> str:
    """Detect whether `text` is predominantly 'devanagari', 'latin', or 'mixed'."""
    has_dev = False
    has_lat = False
    for ch in text:
        code = ord(ch)
        if 0x0900 <= code <= 0x097F:
            has_dev = True
        elif ch.isalpha():
            name = unicodedata.name(ch, "")
            if "LATIN" in name:
                has_lat = True
        if has_dev and has_lat:
            return "mixed"
    if has_dev:
        return "devanagari"
    return "latin"


def _match_prefix(word: str, pos: int, keys: list[str]) -> str | None:
    """Match longest key from `keys` at `word[pos:]`. Exact case first, then lowercase."""
    for key in keys:
        if word.startswith(key, pos):
            return key
    lower_sub = word[pos:].lower()
    for key in keys:
        if key == key.lower() and lower_sub.startswith(key):
            return key
    return None


def _split_devanagari_aksharas(word: str) -> list[str]:
    """Split a Devanagari word into orthographic syllables (aksharas)."""
    aksharas: list[str] = []
    i = 0
    n = len(word)
    while i < n:
        ch = word[i]
        # Start of an akshara
        buf = ch
        i += 1
        # Absorb nukta
        if i < n and word[i] == NUKTA:
            buf += word[i]
            i += 1
        # Absorb halant + following consonant clusters
        while i < n and word[i] == HALANT:
            buf += word[i]
            i += 1
            if i < n and (word[i] in DEV_CONSONANTS or word[i] in DEV_NUKTA_CONSONANTS):
                buf += word[i]
                i += 1
                if i < n and word[i] == NUKTA:
                    buf += word[i]
                    i += 1
            else:
                break
        # Absorb matras, anusvara, chandrabindu, visarga
        while i < n and (
            word[i] in DEV_MATRAS or word[i] in (ANUSVARA, CHANDRABINDU, VISARGA)
        ):
            buf += word[i]
            i += 1
        aksharas.append(buf)
    return aksharas


def _syllable_hint_from_devanagari(akshara: str) -> str:
    """Generate a concise phonetic hint for a single Devanagari akshara."""
    if HALANT in akshara:
        return f"conjunct syllable ({devanagari_to_roman(akshara)})"
    if CHANDRABINDU in akshara or ANUSVARA in akshara:
        return f"nasalized syllable ({devanagari_to_roman(akshara)})"
    if any(m in akshara for m in DEV_MATRAS):
        return f"consonant + vowel sign ({devanagari_to_roman(akshara)})"
    if akshara and akshara[0] in DEV_INDEPENDENT_VOWELS:
        return f"independent vowel ({devanagari_to_roman(akshara)})"
    return f"consonant ({devanagari_to_roman(akshara)})"


def _transliterate_roman_word(word: str) -> tuple[str, list[dict[str, str]]]:
    """Transliterate a single Romanized word to Devanagari + syllable breakdown."""
    lower = word.lower()

    # Handle standalone punctuation / digits
    if not any(ch.isalpha() for ch in word):
        if word == ".":
            return DANDA, [{"roman": word, "devanagari": DANDA, "hint": "Devanagari sentence stop (purna viram)"}]
        return word, [{"roman": word, "devanagari": word, "hint": "literal"}]

    # Check common phonetic word overrides
    if lower in COMMON_ROMAN_WORDS:
        dev_word = COMMON_ROMAN_WORDS[lower]
        aksharas = _split_devanagari_aksharas(dev_word)
        syllables: list[dict[str, str]] = []
        if len(aksharas) == 1:
            syllables.append(
                {
                    "roman": word,
                    "devanagari": dev_word,
                    "hint": f"common word ({_syllable_hint_from_devanagari(dev_word)})",
                }
            )
        else:
            for idx, ak in enumerate(aksharas):
                rom_piece = _devanagari_akshara_to_roman(ak, is_word_final=(idx == len(aksharas) - 1))
                syllables.append(
                    {
                        "roman": rom_piece,
                        "devanagari": ak,
                        "hint": _syllable_hint_from_devanagari(ak),
                    }
                )
        return dev_word, syllables

    # Algorithmic phonetic parser
    dev_parts: list[str] = []
    syllables = []
    i = 0
    n = len(word)

    while i < n:
        # 1) Check independent vowel
        v_key = _match_prefix(word, i, VOWEL_KEYS_SORTED)
        if v_key is not None:
            dev_v, hint = VOWELS_INDEPENDENT[v_key]
            rom_chunk = word[i : i + len(v_key)]
            i += len(v_key)
            # Check trailing nasal 'n' or 'm' before consonant or word end?
            # Keep it clean: 'n' followed by consonant stays consonant/anusvara only in common words or explicit 'M'
            dev_parts.append(dev_v)
            syllables.append({"roman": rom_chunk, "devanagari": dev_v, "hint": hint})
            continue

        # 2) Check consonant cluster (one or more consonants followed by optional vowel)
        c_key = _match_prefix(word, i, CONSONANT_KEYS_SORTED)
        if c_key is not None:
            cluster_dev: list[str] = []
            cluster_rom: list[str] = []
            cluster_hints: list[str] = []

            while i < n:
                ck = _match_prefix(word, i, CONSONANT_KEYS_SORTED)
                if ck is None:
                    break
                # Special case: 'n' before another consonant (like 'hindi', 'mandi', 'shanti', 'sang')
                # Use anusvara on previous syllable if we already have one and cluster is empty
                dev_c, c_hint = CONSONANTS[ck]
                cluster_dev.append(dev_c)
                cluster_rom.append(word[i : i + len(ck)])
                cluster_hints.append(c_hint)
                i += len(ck)

                # Stop cluster if a vowel follows
                if i < n and _match_prefix(word, i, VOWEL_KEYS_SORTED) is not None:
                    break

            # Join consonants in cluster with HALANT
            if len(cluster_dev) > 1:
                dev_cluster = HALANT.join(cluster_dev)
                hint_base = " + ".join(cluster_hints) + " (halant conjunct)"
            else:
                dev_cluster = cluster_dev[0]
                hint_base = cluster_hints[0]

            # Check for following vowel matra
            if i < n:
                vk = _match_prefix(word, i, VOWEL_KEYS_SORTED)
            else:
                vk = None

            if vk is not None:
                rom_v = word[i : i + len(vk)]
                i += len(vk)
                is_word_end = i == n

                # Natural Hinglish rule: word-final single 'a' after a consonant is almost always long 'ा' (mera -> मेरा, kya -> क्या)
                if is_word_end and vk == "a":
                    matra, v_hint = "ा", "word-final long 'aa' matra"
                # Natural Hinglish rule: word-final single 'i' after a consonant is almost always long 'ी' (pani -> पानी, meri -> मेरी)
                elif is_word_end and vk == "i":
                    matra, v_hint = "ी", "word-final long 'ee' matra"
                else:
                    matra, v_hint = VOWELS_MATRA[vk]

                full_dev = dev_cluster + matra
                full_rom = "".join(cluster_rom) + rom_v
                full_hint = f"{hint_base} + {v_hint}"
            else:
                # Word-final consonant (or end of cluster with no vowel):
                # Hindi schwa deletion applies — NO trailing halant at word end!
                full_dev = dev_cluster
                full_rom = "".join(cluster_rom)
                full_hint = f"{hint_base} (word-final schwa deleted)"

            dev_parts.append(full_dev)
            syllables.append({"roman": full_rom, "devanagari": full_dev, "hint": full_hint})
            continue

        # 3) Fallback for unrecognized characters (digits, hyphens, etc.)
        ch = word[i]
        dev_parts.append(ch)
        syllables.append({"roman": ch, "devanagari": ch, "hint": "literal"})
        i += 1

    return "".join(dev_parts), syllables


def roman_to_devanagari(text: str) -> dict[str, Any]:
    """Convert phonetic Romanized Hindi text into Devanagari with syllable breakdown.

    Returns:
        {"devanagari": str, "syllables": [{"roman": str, "devanagari": str, "hint": str}]}
    """
    if not text:
        return {"devanagari": "", "syllables": []}

    # Tokenize preserving whitespace and punctuation
    tokens = re.findall(r"[A-Za-z]+|\s+|[^A-Za-z\s]+", text)
    out_parts: list[str] = []
    all_syllables: list[dict[str, str]] = []

    for tok in tokens:
        if tok.isspace():
            out_parts.append(tok)
            continue
        if any(ch.isalpha() for ch in tok):
            dev_tok, syls = _transliterate_roman_word(tok)
            out_parts.append(dev_tok)
            all_syllables.extend(syls)
        else:
            # Punctuation or digits
            if tok == ".":
                out_parts.append(DANDA)
            else:
                out_parts.append(tok)

    return {
        "devanagari": "".join(out_parts),
        "syllables": all_syllables,
    }


def _devanagari_akshara_to_roman(akshara: str, is_word_final: bool = False) -> str:
    """Convert a single Devanagari akshara to readable phonetic Roman."""
    out: list[str] = []
    i = 0
    n = len(akshara)

    while i < n:
        ch = akshara[i]

        # Check nukta consonant (2-char decomposed or 1-char precomposed)
        if i + 1 < n and akshara[i + 1] == NUKTA and (ch + NUKTA) in DEV_NUKTA_CONSONANTS:
            cons = DEV_NUKTA_CONSONANTS[ch + NUKTA]
            i += 2
        elif ch in DEV_NUKTA_CONSONANTS:
            cons = DEV_NUKTA_CONSONANTS[ch]
            i += 1
        elif ch in DEV_CONSONANTS:
            cons = DEV_CONSONANTS[ch]
            i += 1
        elif ch in DEV_INDEPENDENT_VOWELS:
            out.append(DEV_INDEPENDENT_VOWELS[ch])
            i += 1
            continue
        elif ch in (ANUSVARA, CHANDRABINDU):
            out.append("n")
            i += 1
            continue
        elif ch == VISARGA:
            out.append("h")
            i += 1
            continue
        elif ch in DEV_DIGITS:
            out.append(DEV_DIGITS[ch])
            i += 1
            continue
        elif ch == DANDA:
            out.append(".")
            i += 1
            continue
        else:
            out.append(ch)
            i += 1
            continue

        # We just consumed a consonant `cons`. Look ahead for halant or matra.
        if i < n and akshara[i] == HALANT:
            out.append(cons)
            i += 1
        elif i < n and akshara[i] in DEV_MATRAS:
            matra = akshara[i]
            i += 1
            # Natural readability: word-final 'ा' -> 'a', word-final 'ी' -> 'i'
            at_end = is_word_final and (i == n or all(c in (ANUSVARA, CHANDRABINDU) for c in akshara[i:]))
            if at_end and matra == "ा":
                out.append(cons + "a")
            elif at_end and matra == "ी":
                out.append(cons + "i")
            else:
                out.append(cons + DEV_MATRAS[matra])
        else:
            # Inherent schwa: delete at word end!
            at_end = is_word_final and i == n
            if at_end:
                out.append(cons)
            else:
                out.append(cons + "a")

    return "".join(out)


def _devanagari_word_to_roman(word: str) -> str:
    """Convert a single Devanagari word to readable phonetic Romanization."""
    norm = unicodedata.normalize("NFC", word)
    if norm in COMMON_DEVANAGARI_WORDS:
        return COMMON_DEVANAGARI_WORDS[norm]

    aksharas = _split_devanagari_aksharas(norm)
    if not aksharas:
        return word

    parts: list[str] = []
    last_idx = len(aksharas) - 1
    for idx, ak in enumerate(aksharas):
        # Single-letter consonant words like 'न' -> 'na' should keep schwa
        is_final = idx == last_idx and len(aksharas) > 1
        parts.append(_devanagari_akshara_to_roman(ak, is_word_final=is_final))
    return "".join(parts)


def devanagari_to_roman(text: str) -> str:
    """Convert Devanagari text into readable phonetic Romanization with word-final schwa deletion."""
    if not text:
        return ""

    tokens = re.findall(r"[\u0900-\u097F]+|\s+|[^\u0900-\u097F\s]+", text)
    out: list[str] = []
    for tok in tokens:
        if tok.isspace():
            out.append(tok)
        elif "\u0900" <= tok[0] <= "\u097F":
            if tok == DANDA:
                out.append(".")
            else:
                out.append(_devanagari_word_to_roman(tok))
        else:
            out.append(tok)
    return "".join(out)
