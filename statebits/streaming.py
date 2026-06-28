# statebits/streaming.py
"""
Real-time WebSocket streaming for state changes.
"""

import json
import asyncio
from typing import Any, Dict, List, Optional, Callable, Set
from dataclasses import dataclass

try:
    import websockets
    from websockets.server import WebSocketServerProtocol
    _has_websockets = True
except ImportError:
    _has_websockets = False

from .core import StateTransition
from .exceptions import StatebitError


class StreamingError(StatebitError):
    """WebSocket streaming errors"""
    pass


@dataclass
class ClientSession:
    """Represents a connected WebSocket client"""
    websocket: Any
    subscriptions: Set[str]
    authenticated: bool = False


class StatebitsWebSocketServer:
    """
    WebSocket server for real-time state streaming.
    
    Broadcasts state changes to subscribed clients in real-time.
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 8765,
        auth_handler: Optional[Callable[[str], bool]] = None,
        rate_limit: Optional[int] = None
    ):
        if not _has_websockets:
            raise ImportError("websockets is required. Install with: pip install websockets")
        
        self.host = host
        self.port = port
        self.auth_handler = auth_handler
        self.rate_limit = rate_limit
        self._clients: Dict[Any, ClientSession] = {}
        self._server = None
    
    async def start(self) -> None:
        """Start the WebSocket server"""
        self._server = await websockets.serve(
            self._handle_client,
            self.host,
            self.port
        )
    
    async def stop(self) -> None:
        """Stop the server gracefully"""
        if self._server:
            self._server.close()
            await self._server.wait_closed()
    
    async def broadcast(
        self,
        transition: StateTransition,
        identity: str,
        filter_func: Optional[Callable[[ClientSession], bool]] = None
    ) -> None:
        """Broadcast state change to subscribed clients"""
        message = {
            "type": "state_change",
            "identity": identity,
            "transition": {
                "from_value": transition.from_value,
                "to_value": transition.to_value,
                "reason": transition.reason,
                "timestamp": transition.timestamp,
                "confidence": transition.confidence,
                "tags": transition.tags,
            }
        }
        
        message_json = json.dumps(message, default=str)
        
        # Send to all subscribed clients
        for ws, session in list(self._clients.items()):
            if identity in session.subscriptions:
                if filter_func is None or filter_func(session):
                    try:
                        await ws.send(message_json)
                    except Exception:
                        pass  # Client disconnected
    
    async def _handle_client(
        self,
        websocket: WebSocketServerProtocol,
        path: str
    ) -> None:
        """Handle individual client connection"""
        session = ClientSession(websocket=websocket, subscriptions=set())
        self._clients[websocket] = session
        
        try:
            async for message in websocket:
                await self._process_message(websocket, session, message)
        finally:
            del self._clients[websocket]
    
    async def _process_message(
        self,
        websocket: Any,
        session: ClientSession,
        message: str
    ) -> None:
        """Process client message"""
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "subscribe":
                identity = data.get("identity")
                if identity:
                    session.subscriptions.add(identity)
                    # Send current state if available
                    await websocket.send(json.dumps({
                        "type": "subscribed",
                        "identity": identity
                    }))
            
            elif msg_type == "unsubscribe":
                identity = data.get("identity")
                if identity in session.subscriptions:
                    session.subscriptions.remove(identity)
        
        except json.JSONDecodeError:
            pass  # Invalid message


__all__ = ['StatebitsWebSocketServer', 'StreamingError']
