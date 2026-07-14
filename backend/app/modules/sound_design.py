"""Sound Design Module - Synthesis and effect chain guidance.

AI-powered sound design assistant for Ableton Live 12's instruments.
Provides patch recipes, effect chain suggestions, and parameter optimization.
"""
from fastapi import APIRouter, Request
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine

router = APIRouter()


class SoundDesignRequest(BaseModel):
    sound_type: str  # "bass", "lead", "pad", "pluck", "fx", "kick", "snare", "hihat"
    genre: str = "techno"
    character: str = ""  # e.g., "warm", "aggressive", "ethereal", "metallic"
    reference: str = ""  # Optional reference artist/track
    synth_preference: str = ""  # "", "operator", "wavetable", "analog", "drift"


class EffectChainRequest(BaseModel):
    sound_type: str
    genre: str = "techno"
    goal: str = ""  # e.g., "more width", "more punch", "darker", "bigger"


class PatchRecipe(BaseModel):
    synth: str
    description: str
    parameters: Dict
    effects_chain: List[Dict]
    modulations: List[str]
    tips: str


@router.post("/design")
async def design_sound(req: SoundDesignRequest):
    """Get a complete sound design recipe from AI.

    Returns:
    - Recommended synth and why
    - Full parameter settings
    - Effect chain with settings
    - Modulation routing
    - Tips and variations
    """
    synth_context = f" usando {req.synth_preference}" if req.synth_preference else ""
    reference_context = f"\nReferencia: {req.reference}" if req.reference else ""
    character_context = f" con carácter '{req.character}'" if req.character else ""

    prompt = (
        f"Diseña un sonido de {req.sound_type} para {req.genre}"
        f"{character_context}{synth_context}.\n"
        f"{reference_context}\n\n"
        f"Necesito una receta COMPLETA con:\n"
        f"1. **Sintetizador**: cuál usar y por qué\n"
        f"2. **Osciladores**: waveform, tuning, phase, sub\n"
        f"3. **Filtro**: tipo, cutoff, resonance, envelope\n"
        f"4. **Envelopes**: Amp (ADSR exacto), Filter (ADSR exacto)\n"
        f"5. **LFOs**: rate, shape, destino, amount\n"
        f"6. **Cadena de efectos** (en orden):\n"
        f"   - Cada efecto con TODOS sus parámetros\n"
        f"7. **Modulaciones**: qué modula qué, con qué cantidad\n"
        f"8. **Tips**: cómo hacer variaciones del sonido\n\n"
        f"Da valores EXACTOS para todos los parámetros."
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="sound_design",
    )

    return {
        "recipe": response,
        "sound_type": req.sound_type,
        "genre": req.genre,
        "character": req.character,
    }


@router.post("/effect-chain")
async def suggest_effect_chain(req: EffectChainRequest):
    """Get an optimized effect chain suggestion."""
    goal_context = f" para lograr: {req.goal}" if req.goal else ""

    prompt = (
        f"Sugiere una cadena de efectos optimizada para un {req.sound_type} "
        f"de {req.genre}{goal_context}.\n\n"
        f"Para CADA efecto en la cadena:\n"
        f"1. Nombre del plugin de Ableton\n"
        f"2. Por qué va en esa posición\n"
        f"3. TODOS los parámetros con valores exactos\n"
        f"4. Qué NO hacer (errores comunes)\n\n"
        f"Ordena la cadena de señal de principio a fin.\n"
        f"Incluye alternativas si las hay."
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="sound_design",
    )

    return {
        "chain": response,
        "sound_type": req.sound_type,
        "genre": req.genre,
        "goal": req.goal,
    }


@router.post("/apply-to-ableton")
async def apply_device_settings(
    request: Request,
    track_index: int,
    device_index: int,
    parameters: Dict[int, float],
):
    """Apply device parameter settings directly to Ableton.

    Args:
        track_index: Target track
        device_index: Device on the track
        parameters: Dict of param_index -> value
    """
    osc = request.app.state.osc_bridge

    if not osc or not osc.is_connected:
        return {"success": False, "error": "Ableton no conectado"}

    for param_idx, value in parameters.items():
        await osc.set_device_parameter(track_index, device_index, param_idx, value)

    return {
        "success": True,
        "track": track_index,
        "device": device_index,
        "params_set": len(parameters),
    }


@router.get("/presets/{sound_type}")
async def get_sound_presets(sound_type: str, genre: str = "techno"):
    """Get predefined sound design presets for quick access."""
    presets = {
        "bass": {
            "techno": [
                {"name": "Sub Bass Puro", "synth": "Operator", "desc": "Sub limpio para techno"},
                {"name": "Acid Bass", "synth": "Analog", "desc": "303-style acid line"},
                {"name": "Reese Bass", "synth": "Wavetable", "desc": "Detuned saw bass agresivo"},
            ],
            "house": [
                {"name": "Deep House Bass", "synth": "Analog", "desc": "Bajo cálido y profundo"},
                {"name": "Funky Bass", "synth": "Operator", "desc": "FM bass con movimiento"},
            ],
        },
        "lead": {
            "techno": [
                {"name": "Acid Lead", "synth": "Analog", "desc": "Screaming resonant lead"},
                {"name": "FM Stab", "synth": "Operator", "desc": "Stab metálico y cortante"},
            ],
            "trance": [
                {"name": "Supersaw Lead", "synth": "Wavetable", "desc": "Lead ancho y épico"},
                {"name": "Pluck Lead", "synth": "Drift", "desc": "Pluck melódico emocional"},
            ],
        },
        "pad": {
            "ambient": [
                {"name": "Evolving Pad", "synth": "Wavetable", "desc": "Pad con movimiento lento"},
                {"name": "Shimmer Pad", "synth": "Drift", "desc": "Pad brillante etéreo"},
            ],
            "techno": [
                {"name": "Dark Pad", "synth": "Analog", "desc": "Atmósfera oscura"},
                {"name": "Noise Pad", "synth": "Wavetable", "desc": "Textura industrial"},
            ],
        },
    }

    return {
        "presets": presets.get(sound_type, {}).get(genre, []),
        "sound_type": sound_type,
        "genre": genre,
    }
