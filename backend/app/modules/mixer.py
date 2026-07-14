"""Mixer & Mastering Module.

Real-time mixing control and AI-powered mix analysis.
Connects directly to Ableton Live mixer via OSC.
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine

router = APIRouter()


class TrackMixState(BaseModel):
    index: int
    name: str
    volume: float = 0.85
    panning: float = 0.0
    mute: bool = False
    solo: bool = False


class MixAnalysisRequest(BaseModel):
    description: str  # User's description of what they're working on
    genre: str = "techno"


class EQSuggestion(BaseModel):
    track_name: str
    action: str  # "cut" or "boost"
    frequency: float  # Hz
    gain: float  # dB
    q: float  # Bandwidth
    reason: str


@router.get("/tracks")
async def get_all_tracks(request: Request):
    """Get mixer state for all tracks."""
    osc = request.app.state.osc_bridge

    if not osc or not osc.is_connected:
        return {"error": "Ableton no conectado", "tracks": []}

    session = await osc.get_session_info()
    return {"tracks": session.get("tracks", []), "tempo": session.get("tempo")}


@router.post("/volume")
async def set_volume(request: Request, track_index: int, volume: float):
    """Set track volume (0.0 to 1.0)."""
    osc = request.app.state.osc_bridge
    if osc and osc.is_connected:
        await osc.set_track_volume(track_index, max(0.0, min(1.0, volume)))
        return {"success": True, "track": track_index, "volume": volume}
    return {"success": False, "error": "Ableton no conectado"}


@router.post("/pan")
async def set_pan(request: Request, track_index: int, pan: float):
    """Set track panning (-1.0 to 1.0)."""
    osc = request.app.state.osc_bridge
    if osc and osc.is_connected:
        await osc.set_track_panning(track_index, max(-1.0, min(1.0, pan)))
        return {"success": True, "track": track_index, "pan": pan}
    return {"success": False, "error": "Ableton no conectado"}


@router.post("/mute")
async def toggle_mute(request: Request, track_index: int, mute: bool):
    """Mute/unmute a track."""
    osc = request.app.state.osc_bridge
    if osc and osc.is_connected:
        await osc.set_track_mute(track_index, mute)
        return {"success": True, "track": track_index, "mute": mute}
    return {"success": False, "error": "Ableton no conectado"}


@router.post("/solo")
async def toggle_solo(request: Request, track_index: int, solo: bool):
    """Solo/unsolo a track."""
    osc = request.app.state.osc_bridge
    if osc and osc.is_connected:
        await osc.set_track_solo(track_index, solo)
        return {"success": True, "track": track_index, "solo": solo}
    return {"success": False, "error": "Ableton no conectado"}


@router.post("/analyze")
async def analyze_mix(request: Request, analysis_req: MixAnalysisRequest):
    """AI-powered mix analysis with suggestions.

    Analyzes the current mixer state and provides:
    - Volume balance suggestions
    - EQ recommendations
    - Compression settings
    - Panning suggestions
    - Frequency conflict detection
    """
    osc = request.app.state.osc_bridge
    ableton_state = {}

    if osc and osc.is_connected:
        ableton_state = await osc.get_session_info()

    prompt = (
        f"Analiza mi mezcla de {analysis_req.genre} y dame sugerencias específicas.\n"
        f"Descripción del proyecto: {analysis_req.description}\n\n"
        f"Necesito:\n"
        f"1. Sugerencias de balance de volumen entre los tracks\n"
        f"2. Recomendaciones de EQ (frecuencia exacta, ganancia, Q)\n"
        f"3. Settings de compresión por track\n"
        f"4. Sugerencias de panning\n"
        f"5. Posibles conflictos de frecuencia\n"
        f"6. Recomendaciones de sidechain\n"
        f"7. Procesamiento de bus/master"
    )

    response = await ai_engine.analyze_with_context(
        prompt=prompt,
        ableton_state=ableton_state,
        context="mixer",
    )

    return {
        "analysis": response,
        "session_state": ableton_state,
        "genre": analysis_req.genre,
    }


@router.post("/sidechain-setup")
async def suggest_sidechain(request: Request, source_track: int, target_track: int):
    """Get AI suggestion for sidechain compression setup."""
    osc = request.app.state.osc_bridge

    source_name = "Unknown"
    target_name = "Unknown"

    if osc and osc.is_connected:
        source_name = await osc.get_track_name(source_track) or "Unknown"
        target_name = await osc.get_track_name(target_track) or "Unknown"

    prompt = (
        f"Necesito configurar sidechain compression en Ableton Live 12.\n"
        f"Source (trigger): Track {source_track} - '{source_name}'\n"
        f"Target (ducking): Track {target_track} - '{target_name}'\n\n"
        f"Dame:\n"
        f"1. Paso a paso para configurarlo en Ableton\n"
        f"2. Settings del compressor (threshold, ratio, attack, release)\n"
        f"3. Alternativas (Auto Filter sidechain, Shaper, etc.)\n"
        f"4. Tips para que suene profesional"
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="mixer",
    )

    return {"suggestion": response, "source": source_name, "target": target_name}
