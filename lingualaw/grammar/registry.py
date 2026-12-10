"""Pluggable Grammar Engine Registry for multi-language deterministic validation."""

from __future__ import annotations

from typing import Protocol

from lingualaw.grammar.english_engine import EnglishGrammarEngine
from lingualaw.grammar.hindi_engine import HindiGrammarEngine
from lingualaw.grammar.models import ValidationResult


class GrammarEngine(Protocol):
    """Protocol implemented by all language-specific deterministic grammar engines."""

    lang: str

    def validate(self, text: str) -> ValidationResult:
        """Validate a sentence and return structured violations and deterministic fixes."""
        ...


class GrammarEngineRegistry:
    """Extensible registry mapping ISO language codes to deterministic grammar engines."""

    def __init__(self, register_defaults: bool = True) -> None:
        self._engines: dict[str, GrammarEngine] = {}
        if register_defaults:
            self.register("hi", HindiGrammarEngine())
            self.register("en", EnglishGrammarEngine())

    def register(self, lang: str, engine: GrammarEngine) -> None:
        """Register or replace a grammar engine for a language code."""
        code = lang.strip().lower()
        if not code:
            raise ValueError("Language code must be non-empty.")
        self._engines[code] = engine

    def get(self, lang: str) -> GrammarEngine:
        """Return the registered engine for `lang`, raising ValueError if unsupported."""
        code = lang.strip().lower()
        if code not in self._engines:
            supported = ", ".join(sorted(self._engines))
            raise ValueError(f"Unsupported grammar engine language '{lang}'. Supported: {supported}")
        return self._engines[code]

    def supported_languages(self) -> list[str]:
        """Return sorted list of ISO language codes with registered grammar engines."""
        return sorted(self._engines)

    def validate(self, lang: str, text: str) -> ValidationResult:
        """Dispatch sentence validation to the registered engine for `lang`."""
        return self.get(lang).validate(text)


default_registry = GrammarEngineRegistry(register_defaults=True)


def validate_sentence(lang: str, text: str) -> ValidationResult:
    """Convenience function using the default grammar engine registry."""
    return default_registry.validate(lang, text)
