"""
Offline-first neural translation service powered by open-source Argos Translate,
with automatic Romanized-Hindi detection, Devanagari Romanization, and
graceful dictionary fallback when neural models are not installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

try:
    import argostranslate.package as _argos_pkg
    import argostranslate.translate as _argos_translate

    _ARGOS_AVAILABLE = True
except Exception:
    _argos_pkg = None
    _argos_translate = None
    _ARGOS_AVAILABLE = False


@dataclass
class TranslationOutput:
    source_lang: str
    target_lang: str
    source_text: str
    normalized_source: str
    translated_text: str
    romanization: str
    engine: str
    script_detected: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "source_text": self.source_text,
            "normalized_source": self.normalized_source,
            "translated_text": self.translated_text,
            "romanization": self.romanization,
            "engine": self.engine,
            "script_detected": self.script_detected,
        }


class OfflineTranslator:
    """Bidirectional offline translator extensible to all Argos language packs."""

    def installed_pairs(self) -> list[dict[str, str]]:
        if not _ARGOS_AVAILABLE or _argos_pkg is None:
            return []
        try:
            pkgs = _argos_pkg.get_installed_packages()
            return [{"from": p.from_code, "to": p.to_code} for p in pkgs]
        except Exception:
            return []

    def has_pair(self, source_lang: str, target_lang: str) -> bool:
        return any(
            p["from"] == source_lang and p["to"] == target_lang
            for p in self.installed_pairs()
        )

    def _safe_transliterate_to_devanagari(self, text: str) -> str:
        try:
            from lingualaw.transliterate.devanagari import roman_to_devanagari

            res = roman_to_devanagari(text)
            return res["devanagari"] if isinstance(res, dict) else str(res)
        except Exception:
            return text

    def _safe_devanagari_to_roman(self, text: str) -> str:
        try:
            from lingualaw.transliterate.devanagari import devanagari_to_roman

            return devanagari_to_roman(text)
        except Exception:
            return ""

    def _detect_script(self, text: str) -> str:
        try:
            from lingualaw.transliterate.devanagari import detect_script

            return detect_script(text)
        except Exception:
            has_dev = any("\u0900" <= ch <= "\u097f" for ch in text)
            has_lat = any("a" <= ch.lower() <= "z" for ch in text)
            if has_dev and has_lat:
                return "mixed"
            if has_dev:
                return "devanagari"
            return "latin"

    def _dictionary_fallback(self, text: str, source_lang: str, target_lang: str) -> str:
        """Word-by-word offline dictionary fallback if Argos models aren't installed."""
        try:
            from lingualaw.dictionary.db import DictionaryDB

            db = DictionaryDB()
            tokens = text.strip().split()
            out: list[str] = []
            for tok in tokens:
                clean = tok.strip(".,!?;:।")
                if not clean:
                    continue
                hits = db.search(clean, limit=1)
                if hits:
                    hit = hits[0]
                    if target_lang == "hi":
                        out.append(hit.get("word", clean))
                    else:
                        glosses = hit.get("glosses") or []
                        out.append(glosses[0] if glosses else clean)
                else:
                    out.append(clean)
            return " ".join(out) if out else text
        except Exception:
            return text

    def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> TranslationOutput:
        raw = text.strip()
        if not raw:
            return TranslationOutput(
                source_lang=source_lang,
                target_lang=target_lang,
                source_text="",
                normalized_source="",
                translated_text="",
                romanization="",
                engine="none",
                script_detected="none",
            )

        script = self._detect_script(raw)
        normalized = raw

        # If user is translating FROM Hindi but typed phonetically in Latin/Hinglish,
        # convert to Devanagari first so the neural model understands it accurately.
        if source_lang == "hi" and script == "latin":
            normalized = self._safe_transliterate_to_devanagari(raw)

        if source_lang == target_lang:
            roman = self._safe_devanagari_to_roman(normalized) if target_lang == "hi" else ""
            return TranslationOutput(
                source_lang=source_lang,
                target_lang=target_lang,
                source_text=raw,
                normalized_source=normalized,
                translated_text=normalized,
                romanization=roman,
                engine="identity",
                script_detected=script,
            )

        translated = ""
        engine = "dictionary-fallback"

        if _ARGOS_AVAILABLE and _argos_translate is not None and self.has_pair(source_lang, target_lang):
            try:
                translated = _argos_translate.translate(normalized, source_lang, target_lang)
                engine = "argos-offline"
            except Exception:
                translated = self._dictionary_fallback(normalized, source_lang, target_lang)
        else:
            translated = self._dictionary_fallback(normalized, source_lang, target_lang)

        roman = ""
        if target_lang == "hi" and translated:
            roman = self._safe_devanagari_to_roman(translated)

        return TranslationOutput(
            source_lang=source_lang,
            target_lang=target_lang,
            source_text=raw,
            normalized_source=normalized,
            translated_text=translated,
            romanization=roman,
            engine=engine,
            script_detected=script,
        )


_translator_singleton: OfflineTranslator | None = None


def get_translator() -> OfflineTranslator:
    global _translator_singleton
    if _translator_singleton is None:
        _translator_singleton = OfflineTranslator()
    return _translator_singleton
