#!/usr/bin/env python3
"""
Safely downloads and installs official open-source Argos Translate offline models.
Default language pairs: en -> hi and hi -> en.
Usage:
    .venv/bin/python scripts/install_models.py
    .venv/bin/python scripts/install_models.py --pairs en-hi hi-en es-en
"""

from __future__ import annotations

import argparse
import sys

import argostranslate.package
import argostranslate.translate


def install_pair(from_code: str, to_code: str) -> bool:
    installed = argostranslate.package.get_installed_packages()
    if any(p.from_code == from_code and p.to_code == to_code for p in installed):
        print(f"[OK] Already installed: {from_code} -> {to_code}")
        return True

    available = argostranslate.package.get_available_packages()
    pkg = next(
        (p for p in available if p.from_code == from_code and p.to_code == to_code),
        None,
    )
    if pkg is None:
        print(f"[WARN] Package not found in Argos index: {from_code} -> {to_code}")
        return False

    print(f"[DL] Downloading open-source model: {from_code} -> {to_code} ...")
    download_path = pkg.download()
    print(f"[INSTALL] Installing {download_path} ...")
    argostranslate.package.install_from_path(download_path)
    print(f"[DONE] Installed: {from_code} -> {to_code}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Install offline Argos Translate models")
    parser.add_argument(
        "--pairs",
        nargs="+",
        default=["en-hi", "hi-en"],
        help="Language pairs in from-to format (default: en-hi hi-en)",
    )
    args = parser.parse_args()

    print("[INDEX] Updating Argos Translate package index...")
    argostranslate.package.update_package_index()

    ok = True
    for pair in args.pairs:
        if "-" not in pair:
            print(f"[ERR] Invalid pair format '{pair}'. Expected e.g. en-hi")
            ok = False
            continue
        src, tgt = pair.split("-", 1)
        if not install_pair(src.strip(), tgt.strip()):
            ok = False

    if ok:
        print("\n[VERIFY] Quick offline translation smoke test:")
        try:
            en_hi = argostranslate.translate.translate("Hello, how are you?", "en", "hi")
            hi_en = argostranslate.translate.translate("मैं हिंदी सीख रहा हूँ।", "hi", "en")
            print(f"  EN -> HI: {en_hi}")
            print(f"  HI -> EN: {hi_en}")
        except Exception as exc:
            print(f"  [WARN] Smoke test warning: {exc}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
