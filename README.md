# AbletonAI Studio

**Asistente de producción musical con IA para Ableton Live 12**

Un asistente completo, gratuito y de código abierto para producción de música electrónica.
Conecta directamente con Ableton Live 12 vía OSC para control en tiempo real,
y usa Ollama (local) para IA sin costos.

---

## Características

| Módulo | Descripción |
|--------|-------------|
| **Chat AI** | Asistente conversacional experto en producción electrónica |
| **Mezcla & Mastering** | Control de mixer en tiempo real + análisis AI de mezcla |
| **Composición** | Generación de progresiones y melodías por género/mood |
| **Sound Design** | Recetas completas de síntesis para instrumentos de Ableton |
| **Arreglos** | Templates y generación de estructura por género |
| **Generador MIDI** | Patrones de drums, bass, arpegios directos a Ableton |
| **Análisis Audio** | BPM, Key, Loudness, espectro de tracks de referencia |
| **Troubleshooting** | Diagnóstico AI de problemas de rendimiento y audio |
| **Referencia** | Shortcuts, workflows y tips de Ableton Live 12 |

---

## Stack Tecnológico

- **Frontend:** Next.js 14 + TypeScript + Tailwind CSS + Zustand
- **Backend:** Python + FastAPI + WebSocket
- **IA:** Ollama + Mistral 7B (100% local, 100% gratuito)
- **Comunicación:** OSC via AbletonOSC Remote Script
- **Audio:** librosa (análisis), mido (MIDI)

---

## Requisitos

- **Python 3.10+**
- **Node.js 18+**
- **Ollama** (https://ollama.ai)
- **Ableton Live 12** (Suite o Standard)
- **AbletonOSC** Remote Script (https://github.com/ideoforms/AbletonOSC)

---

## Instalación Paso a Paso

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/ableton-ai-studio.git
cd ableton-ai-studio
```

### 2. Instalar Ollama (IA local gratuita)

```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: descargar desde https://ollama.ai/download
```

Descargar el modelo Mistral (4.1 GB):
```bash
ollama pull mistral
```

### 3. Instalar Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate       # Linux/Mac
# venv\Scripts\activate       # Windows

pip install -r requirements.txt
cp .env.example .env
cd ..
```

### 4. Instalar Frontend

```bash
cd frontend
npm install
cp .env.local.example .env.local
cd ..
```

### 5. Instalar AbletonOSC en Ableton Live 12

```bash
git clone https://github.com/ideoforms/AbletonOSC.git
```

Copiar la carpeta `AbletonOSC` a:
- **macOS:** `/Applications/Ableton Live 12 Suite.app/Contents/App-Resources/MIDI Remote Scripts/`
- **Windows:** `C:\ProgramData\Ableton\Live 12\Resources\MIDI Remote Scripts\`

En Ableton:
1. `Preferences` → `Link, Tempo & MIDI`
2. Control Surface → Seleccionar `AbletonOSC`

---

## Uso

### Inicio rápido (todo en un comando)

```bash
chmod +x scripts/start.sh
./scripts/start.sh
```

### Inicio manual

Terminal 1 - Ollama:
```bash
ollama serve
```

Terminal 2 - Backend:
```bash
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 3 - Frontend:
```bash
cd frontend
npm run dev
```

### Acceder

- **App Web:** http://localhost:3000
- **API Docs:** http://localhost:8000/docs
- **API Status:** http://localhost:8000/api/status

---

## Modelos de IA Soportados (todos gratuitos)

| Modelo | RAM | Velocidad | Calidad | Recomendado para |
|--------|-----|-----------|---------|-----------------|
| `mistral` | 4 GB | Rápido | Excelente | **Default - mejor balance** |
| `llama3:8b` | 5 GB | Rápido | Excelente | Alternativa principal |
| `gemma2:9b` | 6 GB | Medio | Muy buena | Respuestas más detalladas |
| `mixtral:8x7b` | 26 GB | Lento | Superior | Si tienes mucha RAM |

Cambiar modelo en `.env`:
```
OLLAMA_MODEL=llama3
```

---

## Arquitectura

```
┌─── Frontend (Next.js :3000) ───┐
│  Chat │ Mixer │ Composition    │
│  MIDI │ Sound │ Arrangement    │
└──────────────┬─────────────────┘
               │ HTTP + WebSocket
┌──────────────▼─────────────────┐
│   Backend (FastAPI :8000)       │
│  AI Engine │ Music Theory       │
│  MIDI Gen  │ Audio Analysis     │
└──────────────┬─────────────────┘
               │ OSC (UDP)
┌──────────────▼─────────────────┐
│     Ableton Live 12             │
│     AbletonOSC Remote Script    │
└─────────────────────────────────┘
```

---

## API Endpoints

| Módulo | Endpoint | Método |
|--------|----------|--------|
| Chat | `/api/chat/message` | POST |
| Chat | `/api/chat/ws` | WebSocket |
| Mixer | `/api/mixer/tracks` | GET |
| Mixer | `/api/mixer/analyze` | POST |
| Composición | `/api/composition/chord-progression` | POST |
| Composición | `/api/composition/melody` | POST |
| Sound Design | `/api/sound-design/design` | POST |
| Arreglos | `/api/arrangement/generate` | POST |
| MIDI | `/api/midi/drums` | POST |
| MIDI | `/api/midi/send-to-ableton` | POST |
| Audio | `/api/audio-analysis/analyze-file` | POST |
| Troubleshoot | `/api/troubleshoot/diagnose` | POST |
| Referencia | `/api/reference/search` | POST |

---

## Costo Total: $0

- Ollama: **Gratuito** (código abierto)
- Mistral 7B: **Gratuito** (licencia Apache 2.0)
- AbletonOSC: **Gratuito** (MIT License)
- FastAPI: **Gratuito** (MIT License)
- Next.js: **Gratuito** (MIT License)

Solo necesitas tu copia de Ableton Live 12.

---

## Licencia

MIT License - Código abierto y libre.
