"""Dynamic language pack and course registry for LinguaLaw."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Return a deep merge of two dicts without mutating inputs."""
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


class LanguageRegistry:
    """Discovers and serves language packs (`packs/langs/*`) and courses (`packs/courses/*`)."""

    def __init__(self, packs_dir: Path | str | None = None) -> None:
        if packs_dir is None:
            self.packs_dir = Path(__file__).resolve().parents[2] / "packs"
        else:
            self.packs_dir = Path(packs_dir)

        self._langs: dict[str, dict[str, Any]] = {}
        self._ui: dict[str, dict[str, Any]] = {}
        self._laws: dict[str, Any] = {}
        self._courses: dict[str, dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        """Scan `packs/langs/*` and `packs/courses/*` and load all pack assets."""
        self._langs.clear()
        self._ui.clear()
        self._laws.clear()
        self._courses.clear()

        langs_dir = self.packs_dir / "langs"
        if langs_dir.is_dir():
            for entry in sorted(langs_dir.iterdir()):
                if not entry.is_dir():
                    continue
                meta_path = entry / "meta.json"
                if not meta_path.is_file():
                    continue
                meta = _read_json(meta_path)
                code = str(meta.get("code") or entry.name).strip().lower()
                meta["code"] = code
                self._langs[code] = meta

                ui_path = entry / "ui.json"
                if ui_path.is_file():
                    self._ui[code] = _read_json(ui_path)

                laws_path = entry / "laws.json"
                if laws_path.is_file():
                    self._laws[code] = _read_json(laws_path)

        courses_dir = self.packs_dir / "courses"
        if courses_dir.is_dir():
            for entry in sorted(courses_dir.iterdir()):
                if not entry.is_dir():
                    continue
                course_data = self._load_course_dir(entry)
                if course_data is not None:
                    course_id = str(course_data.get("id") or entry.name)
                    course_data["id"] = course_id
                    self._courses[course_id] = course_data

    def _load_course_dir(self, course_dir: Path) -> dict[str, Any] | None:
        """Load a course definition from `course.json` or `meta.json` + module JSONs."""
        course_json = course_dir / "course.json"
        if course_json.is_file():
            data = _read_json(course_json)
            if isinstance(data, dict):
                return data

        meta_json = course_dir / "meta.json"
        if meta_json.is_file():
            data = _read_json(meta_json)
            if isinstance(data, dict):
                modules_dir = course_dir / "modules"
                if modules_dir.is_dir() and "modules" not in data:
                    modules = []
                    for mod_file in sorted(modules_dir.glob("*.json")):
                        modules.append(_read_json(mod_file))
                    data["modules"] = modules
                return data

        # Fallback: single JSON file inside course directory
        json_files = sorted(course_dir.glob("*.json"))
        if len(json_files) == 1:
            data = _read_json(json_files[0])
            if isinstance(data, dict):
                return data

        return None

    def has_language(self, code: str) -> bool:
        return code.strip().lower() in self._langs

    def list_languages(self) -> list[dict[str, Any]]:
        """Return metadata for all discovered language packs."""
        return [copy.deepcopy(meta) for meta in self._langs.values()]

    def get_language(self, code: str) -> dict[str, Any] | None:
        """Return metadata for a single language code, or None if not found."""
        meta = self._langs.get(code.strip().lower())
        return copy.deepcopy(meta) if meta is not None else None

    def get_ui(self, code: str, fallback: str = "en") -> dict[str, Any]:
        """Return UI strings for `code`, deep-merged over `fallback` (default `en`)."""
        norm_code = code.strip().lower()
        norm_fallback = fallback.strip().lower()
        base = self._ui.get(norm_fallback, {})
        target = self._ui.get(norm_code)
        if target is None:
            return copy.deepcopy(base)
        if norm_code == norm_fallback:
            return copy.deepcopy(target)
        return _deep_merge(base, target)

    def get_laws(self, code: str) -> list[dict[str, Any]]:
        """Return grammar laws for `code` as a list of law dicts."""
        norm_code = code.strip().lower()
        raw = self._laws.get(norm_code)
        if raw is None:
            return []
        if isinstance(raw, list):
            return copy.deepcopy(raw)
        if isinstance(raw, dict):
            laws = raw.get("laws")
            if isinstance(laws, list):
                return copy.deepcopy(laws)
        return []

    def get_laws_pack(self, code: str) -> dict[str, Any]:
        """Return the full parsed `laws.json` structure for `code`."""
        norm_code = code.strip().lower()
        raw = self._laws.get(norm_code)
        if raw is None:
            return {"language": norm_code, "laws": []}
        if isinstance(raw, list):
            return {"language": norm_code, "laws": copy.deepcopy(raw)}
        return copy.deepcopy(raw)

    def list_courses(
        self,
        source_lang: str | None = None,
        target_lang: str | None = None,
    ) -> list[dict[str, Any]]:
        """Return all discovered courses, optionally filtered by source/target language."""
        results: list[dict[str, Any]] = []
        src_norm = source_lang.strip().lower() if source_lang else None
        tgt_norm = target_lang.strip().lower() if target_lang else None

        for course in self._courses.values():
            c_src = str(course.get("source_lang", "")).strip().lower()
            c_tgt = str(course.get("target_lang", "")).strip().lower()
            if src_norm and c_src != src_norm:
                continue
            if tgt_norm and c_tgt != tgt_norm:
                continue
            results.append(copy.deepcopy(course))
        return results

    def get_course(self, course_id: str) -> dict[str, Any] | None:
        """Return a single course definition by ID."""
        course = self._courses.get(course_id)
        return copy.deepcopy(course) if course is not None else None
