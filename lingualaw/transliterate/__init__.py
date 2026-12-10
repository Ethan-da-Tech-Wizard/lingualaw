"""Phonetic transliteration engines (Roman <-> Devanagari)."""

from lingualaw.transliterate.devanagari import (
    detect_script,
    devanagari_to_roman,
    roman_to_devanagari,
)

__all__ = [
    "detect_script",
    "devanagari_to_roman",
    "roman_to_devanagari",
]
