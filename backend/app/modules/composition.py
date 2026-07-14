"""Composition Module - Harmony, melody, and chord progression generation.

Provides AI-powered composition tools specialized in electronic music genres.
Can generate MIDI data and send it directly to Ableton Live.
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine
from app.utils.music_theory import MusicTheoryEngine

router = APIRouter()
theory = MusicTheoryEngine()


class ChordProgressionRequest(BaseModel):
    key: str = "Am"  # Root note + quality (Am, C, F#m, Bb)
    scale: str = "natural_minor"  # Scale type
    genre: str = "techno"
    length_bars: int = 8
    complexity: str = "medium"  # simple, medium, complex
    mood: str = "dark"  # dark, euphoric, melancholic, energetic, dreamy


class MelodyRequest(BaseModel):
    key: str = "Am"
    scale: str = "natural_minor"
    genre: str = "techno"
    type: str = "lead"  # lead, arpeggio, bass, hook
    length_bars: int = 4
    tempo: int = 128
    note_density: str = "medium"  # sparse, medium, dense


class ScaleInfoRequest(BaseModel):
    root: str = "A"
    scale_type: str = "natural_minor"


@router.post("/chord-progression")
async def generate_chord_progression(req: ChordProgressionRequest):
    """Generate a chord progression for electronic music.

    Returns chord data with:
    - Chord names and roman numeral analysis
    - MIDI note data (ready to send to Ableton)
    - Voicing suggestions
    - Rhythm pattern
    """
    # Generate using music theory engine
    progression = theory.generate_progression(
        key=req.key,
        scale=req.scale,
        genre=req.genre,
        length_bars=req.length_bars,
        mood=req.mood,
    )

    # Get AI enhancement with context-specific advice
    prompt = (
        f"He generado esta progresión de acordes para {req.genre} en {req.key} ({req.mood}):\n"
        f"Acordes: {[c['name'] for c in progression['chords']]}\n\n"
        f"Dame:\n"
        f"1. Análisis armónico (grados, función de cada acorde)\n"
        f"2. Voicings recomendados para electrónica\n"
        f"3. Ritmo armónico sugerido (cuándo tocar cada acorde)\n"
        f"4. Sugerencias de bajo que complemente esta progresión\n"
        f"5. Variaciones posibles manteniendo el mood"
    )

    ai_advice = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="composition",
    )

    return {
        "progression": progression,
        "ai_advice": ai_advice,
        "key": req.key,
        "scale": req.scale,
        "genre": req.genre,
        "mood": req.mood,
    }


@router.post("/melody")
async def generate_melody(req: MelodyRequest):
    """Generate a melody pattern for electronic music."""
    melody = theory.generate_melody(
        key=req.key,
        scale=req.scale,
        melody_type=req.type,
        length_bars=req.length_bars,
        density=req.note_density,
    )

    prompt = (
        f"He generado esta melodía de tipo '{req.type}' para {req.genre} "
        f"en {req.key} a {req.tempo} BPM:\n"
        f"Notas: {[n['note_name'] for n in melody['notes'][:16]]}\n\n"
        f"Evalúa y sugiere:\n"
        f"1. ¿Funciona para el género?\n"
        f"2. Mejoras melódicas posibles\n"
        f"3. Sintetizador recomendado en Ableton\n"
        f"4. Procesamiento de efectos sugerido\n"
        f"5. Variaciones rítmicas"
    )

    ai_advice = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="composition",
    )

    return {
        "melody": melody,
        "ai_advice": ai_advice,
        "type": req.type,
        "key": req.key,
    }


@router.post("/melody-to-ableton")
async def send_melody_to_ableton(
    request: Request,
    track_index: int,
    clip_slot: int,
    notes: List[Dict],
    clip_length: float = 4.0,
):
    """Send generated melody/chords directly to Ableton as MIDI clip."""
    osc = request.app.state.osc_bridge

    if not osc or not osc.is_connected:
        return {"success": False, "error": "Ableton no conectado"}

    # Create clip
    await osc.create_midi_clip(track_index, clip_slot, clip_length)

    # Add notes
    await osc.add_notes_to_clip(track_index, clip_slot, notes)

    return {
        "success": True,
        "track": track_index,
        "clip_slot": clip_slot,
        "notes_added": len(notes),
    }


@router.get("/scales")
async def get_scales():
    """Get all available scales with their notes."""
    return {"scales": theory.get_all_scales()}


@router.post("/scale-info")
async def get_scale_info(req: ScaleInfoRequest):
    """Get detailed information about a specific scale."""
    info = theory.get_scale_info(req.root, req.scale_type)
    return info


@router.get("/genre-presets")
async def get_genre_presets():
    """Get composition presets for electronic genres."""
    return {
        "techno": {
            "tempo_range": "125-135 BPM",
            "keys": ["Am", "Cm", "Dm", "Em", "Gm"],
            "scales": ["natural_minor", "phrygian", "dorian"],
            "moods": ["dark", "hypnotic", "driving"],
            "chord_complexity": "simple to medium",
        },
        "house": {
            "tempo_range": "120-128 BPM",
            "keys": ["Am", "Cm", "Fm", "Gm", "Dm"],
            "scales": ["natural_minor", "dorian", "mixolydian"],
            "moods": ["groovy", "euphoric", "soulful"],
            "chord_complexity": "medium to complex",
        },
        "trance": {
            "tempo_range": "128-140 BPM",
            "keys": ["Am", "Dm", "Em", "Cm", "Bm"],
            "scales": ["natural_minor", "harmonic_minor", "phrygian_dominant"],
            "moods": ["euphoric", "epic", "emotional"],
            "chord_complexity": "medium",
        },
        "drum_and_bass": {
            "tempo_range": "170-180 BPM",
            "keys": ["Am", "Em", "Dm", "Cm", "Gm"],
            "scales": ["natural_minor", "dorian", "phrygian"],
            "moods": ["dark", "liquid", "energetic"],
            "chord_complexity": "simple to complex",
        },
        "ambient": {
            "tempo_range": "60-100 BPM",
            "keys": ["C", "Am", "Em", "F", "Dm"],
            "scales": ["major", "natural_minor", "lydian", "mixolydian"],
            "moods": ["dreamy", "ethereal", "meditative"],
            "chord_complexity": "complex (extended chords)",
        },
    }
