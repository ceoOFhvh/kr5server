import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, status

from app.routers import admin, tasks, users
from app.schemas import RoomUsers
from app.websocket import manager


app = FastAPI(title="KR5 FastAPI")
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}


@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str, username: str | None = None) -> None:
    if username is None or username.strip() == "":
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    username = username.strip()
    await manager.connect(room_id, username, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            if payload.get("type") != "message":
                continue

            text = str(payload.get("text", ""))
            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue

            await manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        manager.disconnect(room_id, username, websocket)


@app.get("/rooms/{room_id}/users", response_model=RoomUsers)
def room_users(room_id: str) -> dict:
    return {"room_id": room_id, "users": manager.get_users(room_id)}
