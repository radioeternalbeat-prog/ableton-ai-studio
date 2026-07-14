"""WebSocket connection manager for real-time frontend communication."""
import asyncio
import json
from typing import Any, Dict, List, Set
from fastapi import WebSocket
from loguru import logger


class WebSocketManager:
    """Manages WebSocket connections for real-time updates to the frontend.

    Supports:
    - Broadcasting Ableton state changes to all connected clients
    - Handling multiple simultaneous connections
    - Message routing by topic (mixer, transport, clip, etc.)
    """

    def __init__(self):
        self._connections: Set[WebSocket] = set()
        self._subscriptions: Dict[str, Set[WebSocket]] = {}

    @property
    def active_connections_count(self) -> int:
        return len(self._connections)

    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self._connections.add(websocket)
        logger.info(f"🔌 WebSocket connected. Total: {self.active_connections_count}")

    async def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self._connections.discard(websocket)
        # Remove from all subscriptions
        for topic in self._subscriptions:
            self._subscriptions[topic].discard(websocket)
        logger.info(f"🔌 WebSocket disconnected. Total: {self.active_connections_count}")

    async def subscribe(self, websocket: WebSocket, topic: str):
        """Subscribe a connection to a topic."""
        if topic not in self._subscriptions:
            self._subscriptions[topic] = set()
        self._subscriptions[topic].add(websocket)

    async def unsubscribe(self, websocket: WebSocket, topic: str):
        """Unsubscribe a connection from a topic."""
        if topic in self._subscriptions:
            self._subscriptions[topic].discard(websocket)

    async def send_personal(self, websocket: WebSocket, data: Dict[str, Any]):
        """Send message to a specific client."""
        try:
            await websocket.send_json(data)
        except Exception as e:
            logger.error(f"Error sending to client: {e}")
            await self.disconnect(websocket)

    async def broadcast(self, data: Dict[str, Any]):
        """Broadcast message to all connected clients."""
        disconnected = set()
        for connection in self._connections.copy():
            try:
                await connection.send_json(data)
            except Exception:
                disconnected.add(connection)

        # Clean up disconnected
        for conn in disconnected:
            await self.disconnect(conn)

    async def broadcast_to_topic(self, topic: str, data: Dict[str, Any]):
        """Broadcast message to all subscribers of a topic."""
        if topic not in self._subscriptions:
            return

        message = {"topic": topic, "data": data}
        disconnected = set()

        for connection in self._subscriptions[topic].copy():
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)

        for conn in disconnected:
            await self.disconnect(conn)

    async def handle_message(self, websocket: WebSocket, message: str) -> Dict:
        """Process incoming WebSocket message from client.

        Message format:
        {
            "type": "subscribe" | "unsubscribe" | "command",
            "topic": "mixer" | "transport" | "clip" | ...,
            "payload": { ... }
        }
        """
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            topic = data.get("topic")

            if msg_type == "subscribe" and topic:
                await self.subscribe(websocket, topic)
                return {"status": "subscribed", "topic": topic}
            elif msg_type == "unsubscribe" and topic:
                await self.unsubscribe(websocket, topic)
                return {"status": "unsubscribed", "topic": topic}
            elif msg_type == "command":
                return {"status": "received", "payload": data.get("payload")}
            else:
                return {"status": "error", "message": "Unknown message type"}
        except json.JSONDecodeError:
            return {"status": "error", "message": "Invalid JSON"}
