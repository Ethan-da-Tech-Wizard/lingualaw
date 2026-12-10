#!/usr/bin/env python3
"""
Lightweight stdio bridge for offline Argos Translate neural models.
Invoked directly in-process by the native Rust desktop app — zero localhost/HTTP.
"""

from __future__ import annotations

import json
import sys

import argostranslate.translate as argos_translate


def main() -> int:
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        text = str(payload.get("text", "")).strip()
        src = str(payload.get("source_lang", "en"))
        tgt = str(payload.get("target_lang", "hi"))
        if not text:
            print(json.dumps({"translated_text": "", "engine": "none"}))
            return 0
        if src == tgt:
            print(json.dumps({"translated_text": text, "engine": "identity"}))
            return 0
        out = argos_translate.translate(text, src, tgt)
        print(json.dumps({"translated_text": out, "engine": "argos-offline"}, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(json.dumps({"error": str(exc), "engine": "error"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
