from __future__ import annotations

from dataclasses import dataclass

from fastapi import WebSocket


@dataclass(frozen=True)
class RoomConnection:
    username: str
    websocket: WebSocket


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, list[RoomConnection]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, []).append(RoomConnection(username, websocket))
        await self.broadcast(
            room_id,
            {"type": "user_joined", "room_id": room_id, "username": username},
        )

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        connections = self.rooms.get(room_id, [])
        self.rooms[room_id] = [
            connection
            for connection in connections
            if not (connection.username == username and connection.websocket is websocket)
        ]
        if not self.rooms[room_id]:
            self.rooms.pop(room_id)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        for connection in list(self.rooms.get(room_id, [])):
            await connection.websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        users: list[str] = []
        for connection in self.rooms.get(room_id, []):
            if connection.username not in users:
                users.append(connection.username)
        return users

    def reset(self) -> None:
        self.rooms.clear()


manager = RoomManager()
