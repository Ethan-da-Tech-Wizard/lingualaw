"""CLI launcher: python -m lingualaw"""

from __future__ import annotations

import argparse
import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="Run LinguaLaw offline server")
    parser.add_argument("--host", default="0.0.0.0", help="Bind host (0.0.0.0 enables LAN/hotspot stranger chat)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    args = parser.parse_args()
    uvicorn.run("lingualaw.api.app:app", host=args.host, port=args.port, reload=False)


if __name__ == "__main__":
    main()
