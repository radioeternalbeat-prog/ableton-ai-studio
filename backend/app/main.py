"""AbletonAI Studio - Main FastAPI Application."""
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.config import settings
from app.services.osc_bridge import AbletonOSCBridge
from app.services.websocket_manager import WebSocketManager
from app.services.ai_engine import ai_engine
from app.modules.chat import router as chat_router
from app.modules.mixer import router as mixer_router
from app.modules.composition import router as composition_router
from app.modules.sound_design import router as sound_design_router
from app.modules.arrangement import router as arrangement_router
from app.modules.troubleshoot import router as troubleshoot_router
from app.modules.reference import router as reference_router
from app.modules.midi_generator import router as midi_router
from app.modules.audio_analysis import router as audio_analysis_router


# Global service instances
osc_bridge: AbletonOSCBridge = None
ws_manager: WebSocketManager = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    global osc_bridge, ws_manager

    logger.info("🎵 Starting AbletonAI Studio...")

    # Initialize OSC Bridge to Ableton
    osc_bridge = AbletonOSCBridge(
        host=settings.ableton_osc_host,
        send_port=settings.ableton_osc_send_port,
        receive_port=settings.ableton_osc_receive_port,
    )

    # Initialize WebSocket Manager
    ws_manager = WebSocketManager()

    # Start OSC listener
    await osc_bridge.start()

    logger.info("✅ AbletonAI Studio ready!")
    logger.info(f"🌐 Frontend: {settings.frontend_url}")
    logger.info(f"🎹 Ableton OSC: {settings.ableton_osc_host}:{settings.ableton_osc_send_port}")
    logger.info(f"🤖 AI Provider: {settings.ai_provider} | Model: {ai_engine.model}")

    # Store in app state for access in routes
    app.state.osc_bridge = osc_bridge
    app.state.ws_manager = ws_manager

    yield

    # Shutdown
    logger.info("🛑 Shutting down AbletonAI Studio...")
    await osc_bridge.stop()


# Create FastAPI app
app = FastAPI(
    title="AbletonAI Studio",
    description="AI-powered music production assistant for Ableton Live 12",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(chat_router, prefix="/api/chat", tags=["Chat AI"])
app.include_router(mixer_router, prefix="/api/mixer", tags=["Mezcla & Mastering"])
app.include_router(composition_router, prefix="/api/composition", tags=["Composición"])
app.include_router(sound_design_router, prefix="/api/sound-design", tags=["Sound Design"])
app.include_router(arrangement_router, prefix="/api/arrangement", tags=["Arreglos"])
app.include_router(troubleshoot_router, prefix="/api/troubleshoot", tags=["Troubleshooting"])
app.include_router(reference_router, prefix="/api/reference", tags=["Referencia"])
app.include_router(midi_router, prefix="/api/midi", tags=["Generación MIDI"])
app.include_router(audio_analysis_router, prefix="/api/audio-analysis", tags=["Análisis Audio"])


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "app": "AbletonAI Studio",
        "version": "1.0.0",
        "ai_model": ai_engine.model,
        "ai_provider": settings.ai_provider,
        "ableton_connected": osc_bridge.is_connected if osc_bridge else False,
    }


@app.get("/api/status")
async def get_status():
    """Get detailed system status."""
    return {
        "server": "online",
        "ableton": {
            "connected": osc_bridge.is_connected if osc_bridge else False,
            "host": settings.ableton_osc_host,
            "port": settings.ableton_osc_send_port,
        },
        "ai": {
            "provider": settings.ai_provider,
            "model": ai_engine.model,
            "host": settings.ollama_host if settings.ai_provider == "ollama" else "https://openrouter.ai",
        },
        "websocket_clients": ws_manager.active_connections_count if ws_manager else 0,
    }
