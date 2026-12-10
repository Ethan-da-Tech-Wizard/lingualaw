"""
One-Time-Key Ephemeral Encrypted Chat Room Manager.

Design & Safety Properties:
- Zero cloud, zero accounts, zero disk persistence.
- Each room generates a high-entropy 1-use invite code.
- Maximum 2 participants (host + 1 guest). Once the guest joins, the invite code
  is permanently marked consumed so no 3rd party can ever reuse it.
- Messages are end-to-end encrypted in the browser using WebCrypto PBKDF2 + AES-256-GCM
  with the shared one-time key. This relay only routes opaque ciphertext envelopes
  and never sees plaintext or stores message history.
- Rooms automatically expire after TTL or when both peers disconnect.
"""

from __future__ import annotations

import secrets
import time
from dataclasses import dataclass, field
from typing import Any

from fastapi import WebSocket

# Unambiguous Crockford-like alphabet (no 0/O/1/I/L confusion for accessibility)
_KEY_ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def _generate_one_time_key() -> str:
    """Generate a 16-character high-entropy key grouped for easy reading/typing."""
    groups = [
        "".join(secrets.choice(_KEY_ALPHABET) for _ in range(4))
        for _ in range(4)
    ]
    return "-".join(groups)


def _generate_room_id() -> str:
    return "".join(secrets.choice(_KEY_ALPHABET) for _ in range(8))


@dataclass
class EphemeralRoom:
    room_id: str
    invite_token_hash: str
    created_at: float
    ttl_seconds: int = 3600
    host_lang: str = "en"
    guest_lang: str | None = None
    invite_consumed: bool = False
    closed: bool = False
    sockets: dict[str, WebSocket] = field(default_factory=dict)  # role ("host"|"guest") -> ws

    def is_expired(self) -> bool:
        return self.closed or (time.time() - self.created_at > self.ttl_seconds)


class EphemeralRoomManager:
    def __init__(self) -> None:
        self._rooms: dict[str, EphemeralRoom] = {}

    def _prune(self) -> None:
        expired = [rid for rid, r in self._rooms.items() if r.is_expired()]
        for rid in expired:
            self._rooms.pop(rid, None)

    def create_room(self, host_lang: str = "en", ttl_seconds: int = 3600) -> dict[str, Any]:
        self._prune()
        room_id = _generate_room_id()
        one_time_key = _generate_one_time_key()
        # We store only a SHA-256 commitment of the invite key for join validation,
        # never using it to decrypt payloads (clients derive AES-GCM keys directly).
        import hashlib

        key_hash = hashlib.sha256(one_time_key.encode("utf-8")).hexdigest()
        room = EphemeralRoom(
            room_id=room_id,
            invite_token_hash=key_hash,
            created_at=time.time(),
            ttl_seconds=ttl_seconds,
            host_lang=host_lang,
        )
        self._rooms[room_id] = room
        return {
            "room_id": room_id,
            "one_time_key": one_time_key,
            "share_code": f"{room_id}:{one_time_key}",
            "host_lang": host_lang,
            "ttl_seconds": ttl_seconds,
            "max_participants": 2,
        }

    def verify_and_claim_slot(self, room_id: str, one_time_key: str, role: str, lang: str) -> tuple[bool, str]:
        self._prune()
        room = self._rooms.get(room_id)
        if room is None:
            return False, "Room not found or expired."
        if room.closed:
            return False, "Room has been closed."

        import hashlib

        provided_hash = hashlib.sha256(one_time_key.strip().upper().encode("utf-8")).hexdigest()
        if not secrets.compare_digest(provided_hash, room.invite_token_hash):
            return False, "Invalid one-time key."

        if role == "host":
            if "host" in room.sockets:
                return False, "Host slot is already connected."
            room.host_lang = lang
            return True, "ok"

        if role == "guest":
            if room.invite_consumed:
                return False, "One-time invite key has already been used."
            room.invite_consumed = True
            room.guest_lang = lang
            return True, "ok"

        return False, "Invalid role."

    def attach_socket(self, room_id: str, role: str, ws: WebSocket) -> None:
        room = self._rooms.get(room_id)
        if room:
            room.sockets[role] = ws

    def detach_socket(self, room_id: str, role: str) -> None:
        room = self._rooms.get(room_id)
        if not room:
            return
        room.sockets.pop(role, None)
        # Auto-destroy room once empty after guest joined or host leaves
        if not room.sockets and (room.invite_consumed or role == "host"):
            room.closed = True
            self._rooms.pop(room_id, None)

    def get_peer_socket(self, room_id: str, sender_role: str) -> WebSocket | None:
        room = self._rooms.get(room_id)
        if not room:
            return None
        peer_role = "guest" if sender_role == "host" else "host"
        return room.sockets.get(peer_role)

    def get_room_status(self, room_id: str) -> dict[str, Any] | None:
        self._prune()
        room = self._rooms.get(room_id)
        if not room:
            return None
        return {
            "room_id": room.room_id,
            "host_lang": room.host_lang,
            "guest_lang": room.guest_lang,
            "invite_consumed": room.invite_consumed,
            "connected_roles": list(room.sockets.keys()),
            "expires_in_seconds": max(0, int(room.ttl_seconds - (time.time() - room.created_at))),
        }

    def close_room(self, room_id: str) -> bool:
        room = self._rooms.pop(room_id, None)
        if room:
            room.closed = True
            return True
        return False


_manager_singleton: EphemeralRoomManager | None = None


def get_room_manager() -> EphemeralRoomManager:
    global _manager_singleton
    if _manager_singleton is None:
        _manager_singleton = EphemeralRoomManager()
    return _manager_singleton
