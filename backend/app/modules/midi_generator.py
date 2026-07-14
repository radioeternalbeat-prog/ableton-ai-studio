"""MIDI Generator Module - Create patterns and send to Ableton.

Generates MIDI patterns (drums, bass, melodies, arpeggios) optimized
for electronic music and sends them directly to Ableton Live clips.
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine
from app.utils.music_theory import MusicTheoryEngine
from app.utils.midi_patterns import MIDIPatternGenerator

router = APIRouter()
theory = MusicTheoryEngine()
patterns = MIDIPatternGenerator()


class DrumPatternRequest(BaseModel):
    genre: str = "techno"
    variation: str = "standard"  # standard, fill, intro, build, minimal
    swing: float = 0.0  # 0.0 to 1.0
    length_bars: int = 2


class BassPatternRequest(BaseModel):
    key: str = "A"
    scale: str = "natural_minor"
    genre: str = "techno"
    type: str = "sub"  # sub, acid, rolling, offbeat
    length_bars: int = 2
    octave: int = 1


class ArpeggioRequest(BaseModel):
    chord: str = "Am7"
    pattern: str = "up"  # up, down, up_down, random, played
    rate: str = "1/16"  # 1/4, 1/8, 1/16, 1/32
    octave_range: int = 2
    length_bars: int = 2


@router.post("/drums")
async def generate_drum_pattern(req: DrumPatternRequest):
    """Generate a drum pattern for the specified genre."""
    pattern = patterns.generate_drums(
        genre=req.genre,
        variation=req.variation,
        swing=req.swing,
        length_bars=req.length_bars,
    )

    return {
        "pattern": pattern,
        "genre": req.genre,
        "variation": req.variation,
        "total_notes": len(pattern["notes"]),
    }


@router.post("/bass")
async def generate_bass_pattern(req: BassPatternRequest):
    """Generate a bass pattern."""
    pattern = patterns.generate_bass(
        key=req.key,
        scale=req.scale,
        genre=req.genre,
        bass_type=req.type,
        length_bars=req.length_bars,
        octave=req.octave,
    )

    return {
        "pattern": pattern,
        "key": req.key,
        "genre": req.genre,
        "type": req.type,
    }


@router.post("/arpeggio")
async def generate_arpeggio(req: ArpeggioRequest):
    """Generate an arpeggio pattern from a chord."""
    pattern = patterns.generate_arpeggio(
        chord=req.chord,
        direction=req.pattern,
        rate=req.rate,
        octave_range=req.octave_range,
        length_bars=req.length_bars,
    )

    return {
        "pattern": pattern,
        "chord": req.chord,
        "direction": req.pattern,
        "rate": req.rate,
    }


@router.post("/send-to-ableton")
async def send_pattern_to_ableton(
    request: Request,
    track_index: int,
    clip_slot: int,
    notes: List[Dict],
    clip_length: float = 4.0,
):
    """Send a generated MIDI pattern directly to Ableton Live."""
    osc = request.app.state.osc_bridge

    if not osc or not osc.is_connected:
        return {"success": False, "error": "Ableton no conectado"}

    # Create the clip
    await osc.create_midi_clip(track_index, clip_slot, clip_length)

    # Add all notes
    await osc.add_notes_to_clip(track_index, clip_slot, notes)

    return {
        "success": True,
        "track": track_index,
        "clip_slot": clip_slot,
        "notes_sent": len(notes),
        "clip_length_beats": clip_length,
    }


@router.post("/ai-pattern")
async def generate_ai_pattern(
    genre: str = "techno",
    element: str = "full_beat",
    description: str = "",
):
    """Use AI to generate a custom MIDI pattern based on description."""
    prompt = (
        f"Genera un patrón MIDI de '{element}' para {genre}.\n"
        f"{'Descripción adicional: ' + description if description else ''}\n\n"
        f"Necesito los datos en formato preciso:\n"
        f"Para CADA nota indica:\n"
        f"- pitch: número MIDI (ej: 36=kick, 38=snare, 42=hihat cerrado, 46=hihat abierto)\n"
        f"- start_time: posición en beats (0.0 = inicio)\n"
        f"- duration: duración en beats\n"
        f"- velocity: intensidad 0-127\n\n"
        f"Clip length: 4 beats (1 bar a 4/4)\n"
        f"Dame el patrón como lista de notas con esos 4 valores."
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="midi_generator",
    )

    return {"ai_pattern": response, "genre": genre, "element": element}
