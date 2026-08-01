import logging
from typing import Dict, List
from fastapi import WebSocket
from datetime import datetime, timezone
from app.database.connection import get_database

logger = logging.getLogger("nammachat.websocket")

class ConnectionManager:
    def __init__(self):
        # Map username -> List of WebSocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, username: str, websocket: WebSocket):
        await websocket.accept()
        username_clean = username.strip().lower()
        if username_clean not in self.active_connections:
            self.active_connections[username_clean] = []
        self.active_connections[username_clean].append(websocket)
        logger.info(f"[WS CONNECT] User: {username_clean} | Connected Sockets Dict: {list(self.active_connections.keys())}")

        # Update database presence
        db = get_database()
        if db is not None:
            await db.users.update_one(
                {"username": username_clean},
                {"$set": {"is_online": True, "last_seen": datetime.now(timezone.utc).isoformat()}}
            )

        # Notify mutual active users that user is online
        await self.broadcast_presence_event(username_clean, "online")

    async def disconnect(self, username: str, websocket: WebSocket):
        username_clean = username.strip().lower()
        if username_clean in self.active_connections:
            if websocket in self.active_connections[username_clean]:
                self.active_connections[username_clean].remove(websocket)
            if not self.active_connections[username_clean]:
                del self.active_connections[username_clean]
                
                # Update database presence
                db = get_database()
                if db is not None:
                    now_str = datetime.now(timezone.utc).isoformat()
                    await db.users.update_one(
                        {"username": username_clean},
                        {"$set": {"is_online": False, "last_seen": now_str}}
                    )

                # Broadcast offline status
                await self.broadcast_presence_event(username_clean, "offline")

        logger.info(f"[WS DISCONNECT] User: {username_clean} | Connected Sockets Dict: {list(self.active_connections.keys())}")

    def is_user_online(self, username: str) -> bool:
        return username.strip().lower() in self.active_connections

    async def send_personal_json(self, data: dict, username: str) -> bool:
        username_clean = username.strip().lower()
        if username_clean in self.active_connections:
            connections = list(self.active_connections[username_clean])
            sent = False
            dead_sockets = []
            for ws in connections:
                try:
                    await ws.send_json(data)
                    sent = True
                except Exception as e:
                    logger.warning(f"Error sending WS message to user '{username_clean}': {e}")
                    dead_sockets.append(ws)

            # Prune dead sockets
            for dead in dead_sockets:
                if dead in self.active_connections[username_clean]:
                    self.active_connections[username_clean].remove(dead)
            if not self.active_connections[username_clean]:
                del self.active_connections[username_clean]

            return sent
        return False

    async def broadcast_presence_event(self, username: str, event_type: str):
        now_str = datetime.now(timezone.utc).isoformat()
        payload = {
            "type": event_type,
            "username": username,
            "timestamp": now_str
        }
        # Send presence event to all connected users
        for active_user, connections in list(self.active_connections.items()):
            if active_user != username:
                for ws in connections:
                    try:
                        await ws.send_json(payload)
                    except Exception:
                        pass

manager = ConnectionManager()
