"""Chat AI Module - Main conversational interface.

Provides the central chat endpoint with context-aware AI responses.
Integrates real-time Ableton session state for personalized advice.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Request
from pydantic import BaseModel
from typing import List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine
from app.config import settings

router = APIRouter()


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    context: str = "general"  # Module context for specialized responses
    include_session: bool = True  # Include Ableton session state
    temperature: float = 0.7


class ChatResponse(BaseModel):
    response: str
    context_used: str
    ableton_connected: bool


@router.post("/message", response_model=ChatResponse)
async def send_message(request: Request, chat_req: ChatRequest):
    """Send a message to the AI and get a response.

    The AI response is contextual based on:
    1. The module context (mixer, composition, etc.)
    2. The current Ableton session state (if connected)
    3. Chat history for continuity
    """
    osc_bridge = request.app.state.osc_bridge
    ableton_connected = osc_bridge.is_connected if osc_bridge else False

    # Build message list
    messages = [{"role": m.role, "content": m.content} for m in chat_req.messages]

    # If Ableton is connected and session context requested, enrich the prompt
    if chat_req.include_session and ableton_connected:
        session_info = await osc_bridge.get_session_info()
        response = await ai_engine.analyze_with_context(
            prompt=chat_req.messages[-1].content,
            ableton_state=session_info,
            context=chat_req.context,
        )
    else:
        response = await ai_engine.chat(
            messages=messages,
            context=chat_req.context,
            temperature=chat_req.temperature,
        )

    return ChatResponse(
        response=response,
        context_used=chat_req.context,
        ableton_connected=ableton_connected,
    )


@router.websocket("/ws")
async def chat_websocket(websocket: WebSocket):
    """WebSocket endpoint for streaming chat responses.

    Enables real-time token-by-token streaming of AI responses
    for a more responsive chat experience.
    """
    await websocket.accept()
    logger.info("💬 Chat WebSocket connected")

    try:
        while True:
            data = await websocket.receive_json()

            messages = data.get("messages", [])
            context = data.get("context", "general")

            # Stream response tokens
            async for token in ai_engine.chat_stream(messages=messages, context=context):
                await websocket.send_json({"type": "token", "content": token})

            # Signal completion
            await websocket.send_json({"type": "done"})

    except WebSocketDisconnect:
        logger.info("💬 Chat WebSocket disconnected")
    except Exception as e:
        logger.error(f"Chat WebSocket error: {e}")


@router.get("/health")
async def check_ai_health():
    """Check AI engine health and available models."""
    healthy = await ai_engine.check_health()
    models = await ai_engine.list_models()

    return {
        "status": "healthy" if healthy else "unavailable",
        "current_model": ai_engine.model,
        "available_models": models,
        "provider": settings.ai_provider,
        "cost": "FREE (local)" if settings.ai_provider == "ollama" else "FREE (cloud tier)",
    }
