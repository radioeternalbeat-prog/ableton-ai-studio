"""Audio Analysis Module - Analyze reference tracks and session audio.

Uses librosa for spectral analysis, key detection, BPM estimation,
and provides AI-powered insights for mixing and production decisions.
"""
from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger
import os
import tempfile

from app.services.ai_engine import ai_engine

router = APIRouter()


class AnalysisResult(BaseModel):
    bpm: Optional[float] = None
    key: Optional[str] = None
    duration_seconds: Optional[float] = None
    loudness_lufs: Optional[float] = None
    spectral_centroid: Optional[float] = None
    dynamic_range: Optional[float] = None


@router.post("/analyze-file")
async def analyze_audio_file(file: UploadFile = File(...)):
    """Analyze an uploaded audio file.

    Returns:
    - BPM estimation
    - Key detection
    - Loudness metrics
    - Spectral analysis summary
    - AI recommendations
    """
    try:
        import librosa
        import numpy as np

        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # Load audio
        y, sr = librosa.load(tmp_path, sr=None)
        duration = librosa.get_duration(y=y, sr=sr)

        # BPM Detection
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        bpm = float(tempo[0]) if hasattr(tempo, '__len__') else float(tempo)

        # Key Detection (Chroma-based)
        chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
        chroma_avg = np.mean(chroma, axis=1)
        key_names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
        detected_key_idx = int(np.argmax(chroma_avg))
        detected_key = key_names[detected_key_idx]

        # Determine major/minor using profile correlation
        major_profile = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
        minor_profile = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]

        rotated_chroma = np.roll(chroma_avg, -detected_key_idx)
        major_corr = np.corrcoef(rotated_chroma, major_profile)[0, 1]
        minor_corr = np.corrcoef(rotated_chroma, minor_profile)[0, 1]

        if minor_corr > major_corr:
            detected_key += "m"

        # Spectral Centroid (brightness)
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)
        avg_centroid = float(np.mean(spectral_centroids))

        # RMS Energy (loudness estimate)
        rms = librosa.feature.rms(y=y)
        avg_rms = float(np.mean(rms))
        peak = float(np.max(np.abs(y)))
        estimated_lufs = 20 * np.log10(avg_rms + 1e-10) - 10  # Rough estimate

        # Dynamic Range
        rms_db = 20 * np.log10(rms + 1e-10)
        dynamic_range = float(np.max(rms_db) - np.min(rms_db[rms_db > -60]))

        # Clean up temp file
        os.unlink(tmp_path)

        analysis = {
            "filename": file.filename,
            "duration_seconds": round(duration, 2),
            "bpm": round(bpm, 1),
            "key": detected_key,
            "spectral_centroid_hz": round(avg_centroid, 1),
            "estimated_loudness_lufs": round(estimated_lufs, 1),
            "peak_db": round(20 * np.log10(peak + 1e-10), 1),
            "dynamic_range_db": round(dynamic_range, 1),
            "sample_rate": sr,
        }

        # Get AI insights
        prompt = (
            f"Analicé un track de referencia con estos resultados:\n"
            f"- BPM: {analysis['bpm']}\n"
            f"- Key: {analysis['key']}\n"
            f"- Loudness estimada: {analysis['estimated_loudness_lufs']} LUFS\n"
            f"- Peak: {analysis['peak_db']} dB\n"
            f"- Spectral Centroid: {analysis['spectral_centroid_hz']} Hz\n"
            f"- Rango Dinámico: {analysis['dynamic_range_db']} dB\n"
            f"- Duración: {analysis['duration_seconds']}s\n\n"
            f"Dame insights:\n"
            f"1. ¿Qué género podría ser basándose en BPM y key?\n"
            f"2. ¿El loudness es competitivo para release?\n"
            f"3. ¿El spectral centroid sugiere un track brillante u oscuro?\n"
            f"4. ¿El rango dinámico es saludable?\n"
            f"5. Recomendaciones para igualar estos niveles en mi producción"
        )

        ai_insights = await ai_engine.chat(
            messages=[{"role": "user", "content": prompt}],
            context="audio_analysis",
        )

        return {"analysis": analysis, "ai_insights": ai_insights}

    except ImportError:
        return {
            "error": "librosa no está instalado. Ejecuta: pip install librosa",
            "analysis": None,
        }
    except Exception as e:
        logger.error(f"Audio analysis error: {e}")
        return {"error": str(e), "analysis": None}


@router.post("/compare")
async def compare_with_reference(
    description: str,
    reference_bpm: float = 128,
    reference_key: str = "Am",
    reference_lufs: float = -6.0,
):
    """Compare your track characteristics with a reference."""
    prompt = (
        f"Estoy produciendo un track y quiero compararlo con esta referencia:\n"
        f"- Referencia BPM: {reference_bpm}\n"
        f"- Referencia Key: {reference_key}\n"
        f"- Referencia Loudness: {reference_lufs} LUFS\n\n"
        f"Mi track: {description}\n\n"
        f"Ayúdame a:\n"
        f"1. Ajustar mi mix para acercarme a la referencia\n"
        f"2. EQ targets para matching tonal\n"
        f"3. Compresión/limiting para matching loudness\n"
        f"4. Elementos que probablemente usa la referencia"
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="audio_analysis",
    )

    return {"comparison": response}
