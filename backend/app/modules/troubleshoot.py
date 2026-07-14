"""Troubleshooting Module - Diagnose and fix Ableton issues.

AI-powered diagnostics for performance, audio, MIDI, and routing problems.
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine

router = APIRouter()


class TroubleshootRequest(BaseModel):
    issue_type: str  # "cpu", "audio", "midi", "latency", "routing", "plugin", "other"
    description: str
    severity: str = "medium"  # low, medium, high, critical


@router.post("/diagnose")
async def diagnose_issue(request: Request, req: TroubleshootRequest):
    """Diagnose an Ableton Live issue and get step-by-step fix."""
    osc = request.app.state.osc_bridge
    session_context = ""

    if osc and osc.is_connected:
        session = await osc.get_session_info()
        track_count = session.get("track_count", "desconocido")
        tempo = session.get("tempo", "desconocido")
        session_context = f"\nContexto de sesión: {track_count} tracks, {tempo} BPM"

    prompt = (
        f"Tengo un problema en Ableton Live 12.\n"
        f"Tipo: {req.issue_type}\n"
        f"Severidad: {req.severity}\n"
        f"Descripción: {req.description}\n"
        f"{session_context}\n\n"
        f"Necesito:\n"
        f"1. Diagnóstico: ¿Qué está causando el problema?\n"
        f"2. Solución principal: paso a paso\n"
        f"3. Solución alternativa (workaround)\n"
        f"4. Prevención: cómo evitarlo en el futuro\n"
        f"5. Settings recomendados relevantes"
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="troubleshoot",
    )

    return {"diagnosis": response, "issue_type": req.issue_type}


@router.get("/performance-tips")
async def get_performance_tips():
    """Get general performance optimization tips."""
    return {
        "tips": [
            {"category": "CPU", "tip": "Freeze tracks con synths pesados (Ctrl+Alt+F)", "priority": "high"},
            {"category": "CPU", "tip": "Desactiva plugins que no estés usando (Device Off)", "priority": "high"},
            {"category": "CPU", "tip": "Usa Simpler en vez de Sampler cuando sea posible", "priority": "medium"},
            {"category": "Audio", "tip": "Buffer 128 para producción, 256+ para mixing", "priority": "high"},
            {"category": "Audio", "tip": "Sample Rate 44.1kHz para la mayoría de proyectos", "priority": "medium"},
            {"category": "RAM", "tip": "Flatten MIDI a audio cuando termines de editar", "priority": "medium"},
            {"category": "Disk", "tip": "Usa SSD para tu librería de samples", "priority": "high"},
            {"category": "Disk", "tip": "Collect All and Save para consolidar proyecto", "priority": "low"},
            {"category": "General", "tip": "Cierra otros programas mientras produces", "priority": "medium"},
            {"category": "General", "tip": "Actualiza drivers de audio regularmente", "priority": "medium"},
        ]
    }
