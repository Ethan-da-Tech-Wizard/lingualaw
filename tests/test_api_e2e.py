"""End-to-end tests for the LinguaLaw FastAPI REST & WebSocket API."""

from __future__ import annotations

from fastapi.testclient import TestClient

from lingualaw.api.app import app

client = TestClient(app)


def test_health_and_languages():
    r = client.get("/api/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["offline_ready"] is True
    assert "en" in data["languages"]
    assert "hi" in data["languages"]
    assert data["dictionary"]["total_entries"] >= 150

    ui_hi = client.get("/api/ui/hi")
    assert ui_hi.status_code == 200
    assert ui_hi.json()["lang"] == "hi"
    assert "nav" in ui_hi.json()["strings"]


def test_crash_course_endpoint():
    r = client.get("/api/courses/en-to-hi-crash-60")
    assert r.status_code == 200
    course = r.json()
    assert course["source_lang"] == "en"
    assert course["target_lang"] == "hi"
    assert course["duration_minutes"] == 60
    assert len(course["modules"]) == 6


def test_dictionary_bidirectional_search():
    for q in ("water", "पानी", "paani"):
        r = client.get("/api/dictionary/search", params={"q": q, "limit": 5})
        assert r.status_code == 200
        body = r.json()
        assert body["count"] >= 1, f"Expected results for {q}"


def test_transliterate_endpoints():
    r1 = client.post("/api/transliterate", json={"text": "namaste", "direction": "to_devanagari"})
    assert r1.status_code == 200
    assert r1.json()["devanagari"] == "नमस्ते"

    r2 = client.post("/api/transliterate", json={"text": "नमस्ते", "direction": "to_roman"})
    assert r2.status_code == 200
    assert "namaste" in r2.json()["roman"].lower()


def test_bilingual_laws_have_both_languages():
    for lang in ("hi", "en"):
        r = client.get(f"/api/laws/{lang}")
        assert r.status_code == 200
        laws = r.json()["laws"]
        assert len(laws) >= 10
        for law in laws:
            assert law["title"]["en"]
            assert law["title"]["hi"]
            assert law["explanation"]["en"]
            assert law["explanation"]["hi"]


def test_deterministic_grammar_validate_and_builder():
    # Hindi copula violation
    r1 = client.post("/api/grammar/validate", json={"lang": "hi", "text": "मैं खुश है"})
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["valid"] is False
    assert any(v["law_id"] == "HI-LAW-02" for v in d1["violations"])
    assert "हूँ" in d1["corrected_sentence"]

    # English article violation
    r2 = client.post("/api/grammar/validate", json={"lang": "en", "text": "I eat a apple"})
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["valid"] is False
    assert "an apple" in d2["corrected_sentence"].lower()

    # Bilingual builder
    r3 = client.post(
        "/api/grammar/builder/build",
        json={
            "subject": "I",
            "subject_gender": "m",
            "verb": "drink",
            "obj": "water",
            "tense": "habitual_present",
            "polarity": "affirmative",
            "is_question": False,
        },
    )
    assert r3.status_code == 200
    b = r3.json()
    assert "पानी" in b["hindi_devanagari"]
    assert "water" in b["english_text"].lower()


def test_offline_translation_and_hinglish_normalization():
    r1 = client.post(
        "/api/translate",
        json={"text": "Hello, how are you?", "source_lang": "en", "target_lang": "hi"},
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["translated_text"]
    assert d1["romanization"]

    # Romanized Hindi -> Devanagari -> English
    r2 = client.post(
        "/api/translate",
        json={"text": "main hindi seekh raha hoon", "source_lang": "hi", "target_lang": "en"},
    )
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["normalized_source"] != d2["source_text"]
    assert d2["translated_text"]


def test_one_time_key_e2ee_chat_relay_and_lockout():
    room_res = client.post("/api/chat/rooms", json={"host_lang": "en"})
    assert room_res.status_code == 200
    room = room_res.json()
    rid = room["room_id"]
    key = room["one_time_key"]

    with client.websocket_connect(f"/ws/chat/{rid}?key={key}&role=host&lang=en") as ws_host:
        msg_h = ws_host.receive_json()
        assert msg_h["type"] == "connected"

        with client.websocket_connect(f"/ws/chat/{rid}?key={key}&role=guest&lang=hi") as ws_guest:
            msg_g = ws_guest.receive_json()
            assert msg_g["type"] == "connected"
            assert msg_g["peer_present"] is True

            # Host receives peer_joined
            joined = ws_host.receive_json()
            assert joined["type"] == "peer_joined"

            # 3rd party trying to reuse the 1-use key MUST be rejected!
            try:
                with client.websocket_connect(f"/ws/chat/{rid}?key={key}&role=guest&lang=en"):
                    assert False, "1-use key should have rejected second guest"
            except Exception:
                pass

            # Host sends opaque encrypted envelope; guest receives it untouched
            ws_host.send_json({"sender_lang": "en", "iv": "dGVzdGl2", "ciphertext": "ZW5jcnlwdGVk", "ts": 123})
            relayed = ws_guest.receive_json()
            assert relayed["type"] == "cipher_message"
            assert relayed["ciphertext"] == "ZW5jcnlwdGVk"
            assert relayed["iv"] == "dGVzdGl2"
