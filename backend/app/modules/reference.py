"""Reference Module - Quick reference for shortcuts, workflows, and tips.

Provides a searchable database of Ableton Live 12 shortcuts, 
workflows, and production tips.
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Dict, List, Optional
from loguru import logger

from app.services.ai_engine import ai_engine

router = APIRouter()


class ReferenceQuery(BaseModel):
    query: str
    category: str = ""  # "shortcuts", "workflow", "tips", ""


SHORTCUTS_DB = {
    "transport": [
        {"keys": "Space", "action": "Play/Stop"},
        {"keys": "Shift+Space", "action": "Play from start of arrangement"},
        {"keys": "F9", "action": "Record"},
        {"keys": "Ctrl+Shift+M", "action": "Set loop start to selection"},
        {"keys": "Ctrl+Shift+L", "action": "Set loop to selection"},
    ],
    "editing": [
        {"keys": "Ctrl+D", "action": "Duplicar selección"},
        {"keys": "Ctrl+E", "action": "Split clip en el cursor"},
        {"keys": "Ctrl+Shift+D", "action": "Duplicar track"},
        {"keys": "Ctrl+R", "action": "Renombrar track/clip seleccionado"},
        {"keys": "Ctrl+G", "action": "Agrupar tracks"},
        {"keys": "Ctrl+J", "action": "Consolidar clips"},
        {"keys": "Tab", "action": "Cambiar Session ↔ Arrangement view"},
    ],
    "navigation": [
        {"keys": "Ctrl+F", "action": "Search/Find en browser"},
        {"keys": "Ctrl+Alt+B", "action": "Abrir/Cerrar Browser"},
        {"keys": "Ctrl+Alt+L", "action": "Abrir/Cerrar Detail View"},
        {"keys": "Ctrl+Alt+I", "action": "Abrir/Cerrar I/O section"},
        {"keys": "Ctrl+Alt+M", "action": "Abrir/Cerrar Mixer section"},
    ],
    "clip_editing": [
        {"keys": "Ctrl+Shift+M", "action": "Insert MIDI clip vacío"},
        {"keys": "B", "action": "Draw mode (lápiz)"},
        {"keys": "Ctrl+1/2/3/4", "action": "Grid: 1/8, 1/16, 1/32, off"},
        {"keys": "Ctrl+U", "action": "Quantize selected notes"},
        {"keys": "Shift+↑/↓", "action": "Transpose ±1 octava"},
        {"keys": "↑/↓", "action": "Transpose ±1 semitono"},
    ],
    "mixing": [
        {"keys": "Ctrl+Alt+F", "action": "Freeze track"},
        {"keys": "0", "action": "Deactivate/Activate selected device"},
        {"keys": "A", "action": "Automation mode toggle"},
        {"keys": "Ctrl+Click fader", "action": "Reset to default value"},
    ],
}


@router.post("/search")
async def search_reference(req: ReferenceQuery):
    """Search for shortcuts, tips, or workflows."""
    prompt = (
        f"Busco información sobre: {req.query}\n"
        f"{'Categoría: ' + req.category if req.category else ''}\n\n"
        f"Proporciona la respuesta más directa y accionable posible.\n"
        f"Incluye atajos de teclado relevantes (Mac y Windows).\n"
        f"Si aplica, incluye un mini-workflow paso a paso."
    )

    response = await ai_engine.chat(
        messages=[{"role": "user", "content": prompt}],
        context="reference",
    )

    return {"result": response, "query": req.query}


@router.get("/shortcuts")
async def get_all_shortcuts():
    """Get all keyboard shortcuts organized by category."""
    return {"shortcuts": SHORTCUTS_DB}


@router.get("/shortcuts/{category}")
async def get_shortcuts_by_category(category: str):
    """Get shortcuts for a specific category."""
    shortcuts = SHORTCUTS_DB.get(category)
    if not shortcuts:
        return {"error": f"Category '{category}' not found", "available": list(SHORTCUTS_DB.keys())}
    return {"category": category, "shortcuts": shortcuts}
