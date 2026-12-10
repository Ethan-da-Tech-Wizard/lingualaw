"""
LinguaLaw FastAPI Application — 100% Offline-First REST & WebSocket API.
"""

from __future__ import annotations

import json
import socket
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from lingualaw.chat.rooms import get_room_manager
from lingualaw.core.registry import LanguageRegistry
from lingualaw.dictionary.db import DictionaryDB
from lingualaw.grammar.builder import build_sentence, get_builder_options
from lingualaw.grammar.models import BuildSentenceRequest
from lingualaw.grammar.registry import default_registry as grammar_registry
from lingualaw.translate.service import get_translator
from lingualaw.transliterate.devanagari import (
    detect_script,
    devanagari_to_roman,
    roman_to_devanagari,
)

ROOT_DIR = Path(__file__).resolve().parents[2]
WEB_DIR = ROOT_DIR / "web" / "static"

app = FastAPI(
    title="LinguaLaw",
    version="0.1.0",
    description="Offline-first universal language learning, indexed dictionary, deterministic grammar law engine, and encrypted bilingual chat.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

registry = LanguageRegistry(ROOT_DIR / "packs")
dictionary_db = DictionaryDB(ROOT_DIR / "data" / "dictionary.db")
translator = get_translator()
room_manager = get_room_manager()


# ── Pydantic Request Schemas ───────────────────────────────────────────────

class TransliterateRequest(BaseModel):
    text: str
    direction: str = Field(default="auto", description="auto | to_devanagari | to_roman")


class TranslateRequest(BaseModel):
    text: str
    source_lang: str = "en"
    target_lang: str = "hi"


class ValidateGrammarRequest(BaseModel):
    lang: str = "hi"
    text: str


class CreateRoomRequest(BaseModel):
    host_lang: str = "en"
    ttl_seconds: int = Field(default=3600, ge=300, le=14400)


# ── System & Language Pack Endpoints ───────────────────────────────────────

def _get_local_lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    return {
        "status": "ok",
        "offline_ready": True,
        "dictionary": dictionary_db.stats(),
        "translation_pairs": translator.installed_pairs(),
        "languages": [m["code"] for m in registry.list_languages()],
        "courses": [c["id"] for c in registry.list_courses()],
        "lan_ip": _get_local_lan_ip(),
    }


@app.get("/api/languages")
def api_languages() -> dict[str, Any]:
    return {
        "languages": registry.list_languages(),
        "courses": registry.list_courses(),
    }


@app.get("/api/ui/{lang}")
def api_ui(lang: str) -> dict[str, Any]:
    return {
        "lang": lang,
        "strings": registry.get_ui(lang),
        "meta": registry.get_language(lang),
    }


@app.get("/api/courses/{course_id}")
def api_course(course_id: str) -> dict[str, Any]:
    course = registry.get_course(course_id)
    if course is None:
        raise HTTPException(status_code=404, detail=f"Course '{course_id}' not found")
    return course


# ── Transliteration & Typing Lab ───────────────────────────────────────────

@app.post("/api/transliterate")
def api_transliterate(req: TransliterateRequest) -> dict[str, Any]:
    script = detect_script(req.text)
    direction = req.direction
    if direction == "auto":
        direction = "to_roman" if script == "devanagari" else "to_devanagari"

    if direction == "to_roman":
        roman = devanagari_to_roman(req.text)
        return {
            "direction": "to_roman",
            "script_detected": script,
            "input": req.text,
            "output": roman,
            "devanagari": req.text,
            "roman": roman,
            "syllables": [],
        }

    res = roman_to_devanagari(req.text)
    return {
        "direction": "to_devanagari",
        "script_detected": script,
        "input": req.text,
        "output": res["devanagari"],
        "devanagari": res["devanagari"],
        "roman": req.text,
        "syllables": res.get("syllables", []),
    }


# ── Indexed Offline Dictionary ─────────────────────────────────────────────

@app.get("/api/dictionary/search")
def api_dictionary_search(
    q: str = Query(..., min_length=1),
    source_lang: str = Query(default="any"),
    limit: int = Query(default=25, ge=1, le=100),
) -> dict[str, Any]:
    results = dictionary_db.search(q, source_lang=source_lang, limit=limit)
    return {
        "query": q,
        "script_detected": detect_script(q),
        "count": len(results),
        "results": results,
    }


@app.get("/api/dictionary/stats")
def api_dictionary_stats() -> dict[str, Any]:
    return dictionary_db.stats()


# ── Bilingual Language Laws & Deterministic Grammar Engine ─────────────────

@app.get("/api/laws/{lang}")
def api_laws(lang: str) -> dict[str, Any]:
    laws = registry.get_laws(lang)
    return {
        "lang": lang,
        "count": len(laws),
        "laws": laws,
    }


@app.post("/api/grammar/validate")
def api_grammar_validate(req: ValidateGrammarRequest) -> dict[str, Any]:
    if req.lang not in grammar_registry.supported_languages():
        raise HTTPException(
            status_code=400,
            detail=f"Grammar engine not yet registered for '{req.lang}'. Supported: {grammar_registry.supported_languages()}",
        )
    result = grammar_registry.validate(req.lang, req.text)
    return result.model_dump()


@app.get("/api/grammar/builder/options")
def api_builder_options() -> dict[str, Any]:
    return get_builder_options()


@app.post("/api/grammar/builder/build")
def api_builder_build(req: BuildSentenceRequest) -> dict[str, Any]:
    result = build_sentence(req)
    return result.model_dump()


# ── Offline Neural Translation ─────────────────────────────────────────────

@app.post("/api/translate")
def api_translate(req: TranslateRequest) -> dict[str, Any]:
    out = translator.translate(req.text, req.source_lang, req.target_lang)
    return out.to_dict()


# ── One-Time-Key Encrypted Stranger Chat (Local/LAN, Zero Cloud) ───────────

@app.post("/api/chat/rooms")
def api_create_room(req: CreateRoomRequest) -> dict[str, Any]:
    info = room_manager.create_room(host_lang=req.host_lang, ttl_seconds=req.ttl_seconds)
    info["lan_ip"] = _get_local_lan_ip()
    return info


@app.get("/api/chat/rooms/{room_id}")
def api_room_status(room_id: str) -> dict[str, Any]:
    status = room_manager.get_room_status(room_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Room not found or expired")
    return status


@app.delete("/api/chat/rooms/{room_id}")
def api_close_room(room_id: str) -> dict[str, Any]:
    closed = room_manager.close_room(room_id)
    return {"closed": closed}


@app.websocket("/ws/chat/{room_id}")
async def ws_chat(
    websocket: WebSocket,
    room_id: str,
    key: str = Query(...),
    role: str = Query(default="guest"),
    lang: str = Query(default="hi"),
) -> None:
    ok, reason = room_manager.verify_and_claim_slot(room_id, key, role, lang)
    if not ok:
        await websocket.close(code=4403, reason=reason)
        return

    await websocket.accept()
    room_manager.attach_socket(room_id, role, websocket)

    # Notify peer of join
    peer = room_manager.get_peer_socket(room_id, role)
    if peer is not None:
        try:
            await peer.send_json({"type": "peer_joined", "role": role, "lang": lang})
        except Exception:
            pass

    await websocket.send_json({
        "type": "connected",
        "room_id": room_id,
        "role": role,
        "lang": lang,
        "peer_present": peer is not None,
    })

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                envelope = json.loads(raw)
            except Exception:
                continue

            # Relay ONLY opaque encrypted envelope (server never decrypts)
            peer = room_manager.get_peer_socket(room_id, role)
            if peer is not None:
                await peer.send_json({
                    "type": "cipher_message",
                    "sender_role": role,
                    "sender_lang": envelope.get("sender_lang", lang),
                    "iv": envelope.get("iv", ""),
                    "ciphertext": envelope.get("ciphertext", ""),
                    "ts": envelope.get("ts", 0),
                })
    except WebSocketDisconnect:
        pass
    finally:
        peer = room_manager.get_peer_socket(room_id, role)
        room_manager.detach_socket(room_id, role)
        if peer is not None:
            try:
                await peer.send_json({"type": "peer_left", "role": role})
            except Exception:
                pass


# ── Static Offline Web Frontend ────────────────────────────────────────────

if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")
