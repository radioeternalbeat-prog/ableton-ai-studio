"""Arrangement Module - Song structure and arrangement tools.

Provides AI-powered arrangement templates and guidance for electronic music.
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine

router = APIRouter()


class ArrangementRequest(BaseModel):
    genre: str = "techno"
    tempo: int = 128
    duration_minutes: float = 6.0
    mood: str = "dark"
    elements: List[str] = []  # Elements available: kick, bass, hats, synth, etc.


@router.post("/generate")
async def generate_arrangement(req: ArrangementRequest):
    """Generate a full arrangement template for the specified genre."""
    elements_str = ", ".join(req.elements) if req.elements else "kick, bass, hats, clap, synth lead, pad, fx"

    prompt = (
        f"Crea un arreglo completo para un track de {req.genre} a {req.tempo} BPM.\n"
        f"Duración objetivo: {req.duration_minutes} minutos\n"
        f"Mood: {req.mood}\n"
        f"Elementos disponibles: {elements_str}\n\n"
        f"Necesito:\n"
        f"1. Estructura sección por sección (en BARS)\n"
        f"2. Qué elementos entran/salen en cada sección\n"
        f"3. Automatizaciones clave (filtros, volumen, efectos)\n"
        f"4. Transiciones entre secciones\n"
        f"5. Curva de energía (1-10 por sección)\n"
        f"6. Tips para que sea DJ-friendly (intros/outros)\n\n"
        f"Formato: tabla con sección, bars, elementos, energía, notas"
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="arrangement",
    )

    return {"arrangement": response, "genre": req.genre, "tempo": req.tempo}


@router.get("/templates/{genre}")
async def get_genre_template(genre: str):
    """Get pre-built arrangement templates by genre."""
    templates = {
        "techno": {
            "name": "Techno Standard",
            "tempo": "128-135 BPM",
            "total_bars": 192,
            "sections": [
                {"name": "Intro", "bars": 32, "energy": 3, "desc": "Kick + atmospherics, gradual build"},
                {"name": "Build 1", "bars": 16, "energy": 5, "desc": "Add hats, bass teaser, riser"},
                {"name": "Drop 1", "bars": 32, "energy": 8, "desc": "Full groove, all elements"},
                {"name": "Break", "bars": 16, "energy": 4, "desc": "Remove kick, atmospheric, tension"},
                {"name": "Build 2", "bars": 8, "energy": 6, "desc": "Snare roll, riser, filter open"},
                {"name": "Drop 2", "bars": 32, "energy": 9, "desc": "Main drop, maximum energy"},
                {"name": "Breakdown", "bars": 16, "energy": 5, "desc": "Reduce, new element introduced"},
                {"name": "Drop 3", "bars": 24, "energy": 10, "desc": "Peak energy, all layers"},
                {"name": "Outro", "bars": 16, "energy": 3, "desc": "Strip elements, DJ-friendly exit"},
            ],
        },
        "house": {
            "name": "House Standard",
            "tempo": "122-126 BPM",
            "total_bars": 160,
            "sections": [
                {"name": "Intro", "bars": 16, "energy": 3, "desc": "Drums + groove foundation"},
                {"name": "Verse 1", "bars": 16, "energy": 5, "desc": "Bass + chord stabs"},
                {"name": "Chorus 1", "bars": 16, "energy": 7, "desc": "Vocal/hook + full groove"},
                {"name": "Verse 2", "bars": 16, "energy": 5, "desc": "Variation, new element"},
                {"name": "Break", "bars": 16, "energy": 3, "desc": "Stripped, vocal only or pads"},
                {"name": "Build", "bars": 8, "energy": 6, "desc": "Filter sweep, snare build"},
                {"name": "Chorus 2", "bars": 32, "energy": 9, "desc": "Full energy, all elements"},
                {"name": "Breakdown", "bars": 8, "energy": 4, "desc": "Quick strip"},
                {"name": "Chorus 3", "bars": 16, "energy": 8, "desc": "Final chorus, variation"},
                {"name": "Outro", "bars": 16, "energy": 3, "desc": "Drums only, DJ exit"},
            ],
        },
        "trance": {
            "name": "Trance Standard",
            "tempo": "132-140 BPM",
            "total_bars": 224,
            "sections": [
                {"name": "Intro", "bars": 32, "energy": 2, "desc": "Atmospheric, minimal drums"},
                {"name": "Breakdown 1", "bars": 16, "energy": 4, "desc": "Melody introduced, building"},
                {"name": "Build 1", "bars": 16, "energy": 6, "desc": "Riser, snare roll, tension"},
                {"name": "Drop 1", "bars": 32, "energy": 8, "desc": "Main melody + full energy"},
                {"name": "Break", "bars": 32, "energy": 3, "desc": "Emotional breakdown, piano/pad"},
                {"name": "Build 2", "bars": 16, "energy": 7, "desc": "Epic build, longest riser"},
                {"name": "Drop 2", "bars": 32, "energy": 10, "desc": "Peak, melody variation, max energy"},
                {"name": "Outro", "bars": 32, "energy": 3, "desc": "Gradual exit, atmosphere"},
            ],
        },
    }

    template = templates.get(genre)
    if not template:
        return {"error": f"Genre '{genre}' not found", "available": list(templates.keys())}
    return template
