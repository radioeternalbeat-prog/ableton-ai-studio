# Guía para Mac Antiguo (macOS 10.13 High Sierra o similar)

Si tu Mac tiene **macOS 10.13 (High Sierra) o anterior**, no podrás instalar Ollama
(requiere macOS 11+) ni las últimas versiones de Node.js. Esta guía usa versiones
compatibles y un proveedor de IA en la nube gratuito en vez de Ollama local.

## Resumen de la solución

| Componente | Versión normal | Versión para Mac antiguo |
|------------|----------------|---------------------------|
| IA | Ollama (local) | **OpenRouter** (nube, gratis, sin tarjeta) |
| Python | Cualquiera reciente | **Python 3.9.13** (último con instalador universal2 amplio) |
| Node.js | 18+ | **Node.js 16.x** (última LTS compatible con High Sierra) |

---

## Paso 1 — Instalar Python 3.9

1. Descarga el instalador desde:
   https://www.python.org/ftp/python/3.9.13/python-3.9.13-macosx10.9.pkg
2. Ábrelo y sigue el instalador (doble clic en el `.pkg`)
3. Verifica en Terminal:
   ```bash
   python3 --version
   ```
   Debe mostrar `Python 3.9.13`

## Paso 2 — Instalar Node.js 16

1. Descarga el instalador LTS 16 desde:
   https://nodejs.org/dist/v16.20.2/node-v16.20.2.pkg
2. Ábrelo y sigue el instalador
3. Verifica en Terminal:
   ```bash
   node --version
   ```
   Debe mostrar `v16.20.2`

## Paso 3 — Crear cuenta gratuita en OpenRouter (reemplaza a Ollama)

Ollama NO funcionará en tu Mac. En su lugar usaremos OpenRouter, que ofrece
modelos de IA gratuitos a través de internet (no requiere tarjeta de crédito).

1. Ve a https://openrouter.ai y crea una cuenta gratis
2. Ve a https://openrouter.ai/keys y genera una API key
3. Copia esa key, la necesitarás en el paso 5

## Paso 4 — Instalar el backend

```bash
cd ~/Desktop/ableton-ai-studio/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Paso 5 — Configurar el .env para usar OpenRouter

Abre el archivo `.env` que se creó (usa `nano .env` o TextEdit) y cambia estas líneas:

```
AI_PROVIDER=openrouter
OPENROUTER_API_KEY=pega-aqui-tu-key-de-openrouter
OPENROUTER_MODEL=meta-llama/llama-3.1-8b-instruct:free
```

Guarda el archivo (en nano: `Ctrl+O`, Enter, `Ctrl+X`).

## Paso 6 — Instalar el frontend

```bash
cd ~/Desktop/ableton-ai-studio/frontend
npm install
cp .env.local.example .env.local
```

## Paso 7 — Ejecutar todo (2 terminales, ya NO necesitas Ollama)

**Terminal 1 — Backend:**
```bash
cd ~/Desktop/ableton-ai-studio/backend
source venv/bin/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 — Frontend:**
```bash
cd ~/Desktop/ableton-ai-studio/frontend
npm run dev
```

Abre http://localhost:3000 en tu navegador.

---

## Notas

- El resto del proyecto (mixer, composición, MIDI, OSC con Ableton) funciona
  exactamente igual, solo cambia de dónde viene la IA.
- Los modelos gratuitos de OpenRouter tienen límites de uso diario razonables
  para uso personal (decenas de peticiones por día).
- Si más adelante actualizas tu Mac o cambias de equipo, solo necesitas volver
  a poner `AI_PROVIDER=ollama` en el `.env`.
