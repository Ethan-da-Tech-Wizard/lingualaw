"""Pydantic models for the LinguaLaw deterministic grammar engine and sentence builder."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class TokenInfo(BaseModel):
    """Morphological and grammatical metadata for a single token."""

    index: int = Field(..., description="0-based position of the token in the sentence.")
    surface: str = Field(..., description="Original token surface text.")
    normalized: str = Field(..., description="Normalized form of the token.")
    pos: str = Field(
        default="unknown",
        description=(
            "Part of speech tag: pronoun, noun, verb, participle, progressive, "
            "copula, auxiliary, postposition, preposition, adjective, possessive, "
            "article, negation, question, adverb, punct, unknown."
        ),
    )
    lemma: str | None = Field(default=None, description="Base/dictionary lemma if known.")
    gloss_en: str | None = Field(default=None, description="Concise English gloss.")
    gloss_hi: str | None = Field(default=None, description="Concise Hindi gloss.")
    features: dict[str, Any] = Field(
        default_factory=dict,
        description="Grammatical features (person, number, gender, case, politeness, etc.).",
    )


class LawViolation(BaseModel):
    """A single deterministic grammar law violation detected in a sentence."""

    law_id: str = Field(..., description="Canonical law identifier (e.g. HI-LAW-02, EN-LAW-03).")
    severity: Literal["error", "warning", "info"] = Field(
        default="error",
        description="Severity of the grammar violation.",
    )
    message_en: str = Field(..., description="Human-readable explanation in English.")
    message_hi: str = Field(..., description="Human-readable explanation in Hindi.")
    suggestion: str = Field(..., description="Concrete localized fix snippet or replacement.")
    span_tokens: list[int] = Field(
        default_factory=list,
        description="0-based token indices involved in this violation.",
    )


class ValidationResult(BaseModel):
    """Complete deterministic validation output for a sentence."""

    lang: str = Field(..., description="ISO language code (e.g. 'hi', 'en').")
    input_text: str = Field(..., description="Raw text provided by the user.")
    normalized_text: str = Field(..., description="Normalized text analyzed by the engine.")
    valid: bool = Field(..., description="True iff no grammar violations were found.")
    score: int = Field(..., ge=0, le=100, description="Deterministic grammar accuracy score (0-100).")
    tokens: list[TokenInfo] = Field(default_factory=list, description="Token-by-token gloss and POS tags.")
    violations: list[LawViolation] = Field(default_factory=list, description="Detected grammar law violations.")
    corrected_sentence: str = Field(..., description="Sentence after applying all deterministic fixes.")
    applied_laws: list[str] = Field(
        default_factory=list,
        description="List of law IDs checked or actively demonstrated in this sentence.",
    )


class SentenceSlot(BaseModel):
    """A single structural slot in a constructed SOV or SVO sentence."""

    role: str = Field(..., description="Syntactic role (e.g. Subject, Object, Negation, Verb, Auxiliary, Question).")
    text: str = Field(..., description="Text for this slot in the target script.")
    roman: str | None = Field(default=None, description="Romanization (for Hindi slots).")
    gloss: str = Field(..., description="Meaning/grammatical note for this slot.")


class BuildSentenceRequest(BaseModel):
    """Structured semantic input for the deterministic bilingual sentence builder."""

    subject: Literal[
        "I",
        "you_informal",
        "you_formal",
        "he",
        "she",
        "we",
        "they",
    ] = Field(default="I", description="Semantic subject pronoun.")
    subject_gender: Literal["m", "f"] = Field(
        default="m",
        description="Grammatical gender of the subject ('m' masculine, 'f' feminine).",
    )
    verb: Literal[
        "eat",
        "drink",
        "learn",
        "speak",
        "read",
        "write",
        "go",
        "see",
        "like",
        "work",
    ] = Field(default="eat", description="Semantic verb key.")
    obj: Literal[
        "water",
        "food",
        "hindi",
        "english",
        "book",
        "apple",
        "tea",
        "home",
        "market",
    ] | None = Field(default=None, description="Optional semantic object key.")
    tense: Literal[
        "habitual_present",
        "continuous_present",
        "simple_future",
    ] = Field(default="habitual_present", description="Tense/aspect of the sentence.")
    polarity: Literal["affirmative", "negative"] = Field(
        default="affirmative",
        description="Sentence polarity.",
    )
    is_question: bool = Field(default=False, description="Whether to form a Yes/No question.")


class BuildSentenceResult(BaseModel):
    """Deterministic parallel Hindi (SOV) and English (SVO) sentence construction."""

    request: BuildSentenceRequest
    hindi_devanagari: str = Field(..., description="Grammatically accurate Hindi sentence in Devanagari.")
    hindi_roman: str = Field(..., description="Phonetic Romanized Hindi.")
    hindi_word_order: str = Field(default="SOV", description="Word order label for Hindi.")
    hindi_slots: list[SentenceSlot] = Field(default_factory=list, description="Slot-by-slot Hindi SOV breakdown.")
    hindi_applied_laws: list[str] = Field(default_factory=list, description="Hindi law IDs applied.")
    english_text: str = Field(..., description="Grammatically accurate English sentence.")
    english_word_order: str = Field(default="SVO", description="Word order label for English.")
    english_slots: list[SentenceSlot] = Field(default_factory=list, description="Slot-by-slot English SVO breakdown.")
    english_applied_laws: list[str] = Field(default_factory=list, description="English law IDs applied.")
