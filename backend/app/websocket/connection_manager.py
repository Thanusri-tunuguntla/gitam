from collections import defaultdict
from typing import Any, Dict, Set
from uuid import UUID
from fastapi import WebSocket


class ConnectionManager:
    """Manages active WebSocket connections for private/group chats and user notifications."""

    def __init__(self) -> None:
        self._conversation_rooms: Dict[UUID, Set[WebSocket]] = defaultdict(set)
        self._user_sockets: Dict[UUID, Set[WebSocket]] = defaultdict(set)

    async def connect_to_conversation(self, conversation_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        self._conversation_rooms[conversation_id].add(websocket)

    def disconnect_from_conversation(self, conversation_id: UUID, websocket: WebSocket) -> None:
        room = self._conversation_rooms.get(conversation_id)
        if not room:
            return
        room.discard(websocket)
        if not room:
            self._conversation_rooms.pop(conversation_id, None)

    async def broadcast_to_conversation(
        self, conversation_id: UUID, payload: Dict[str, Any]
    ) -> None:
        """Broadcast a JSON event to all connected participants in a conversation."""
        stale: list[WebSocket] = []
        for ws in list(self._conversation_rooms.get(conversation_id, set())):
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect_from_conversation(conversation_id, ws)

    async def connect_user_notifications(self, user_id: UUID, websocket: WebSocket) -> None:
        await websocket.accept()
        self._user_sockets[user_id].add(websocket)

    def disconnect_user_notifications(self, user_id: UUID, websocket: WebSocket) -> None:
        sockets = self._user_sockets.get(user_id)
        if not sockets:
            return
        sockets.discard(websocket)
        if not sockets:
            self._user_sockets.pop(user_id, None)

    async def push_to_user(self, user_id: UUID, payload: Dict[str, Any]) -> None:
        """Push a real-time notification event to a user's active sockets, if any."""
        stale: list[WebSocket] = []
        for ws in list(self._user_sockets.get(user_id, set())):
            try:
                await ws.send_json(payload)
            except Exception:
                stale.append(ws)
        for ws in stale:
            self.disconnect_user_notifications(user_id, ws)


manager = ConnectionManager()
