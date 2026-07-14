# AbletonOSC Remote Script - Setup Guide

## Instalación

AbletonAI Studio se comunica con Ableton Live 12 mediante **AbletonOSC**, un Remote Script
que expone el Live Object Model (LOM) completo via OSC.

### Paso 1: Descargar AbletonOSC

```bash
git clone https://github.com/ideoforms/AbletonOSC.git
```

### Paso 2: Instalar el Remote Script

1. Copia la carpeta `AbletonOSC` a la carpeta de Remote Scripts de Ableton:

   **Windows:**
   ```
   C:\ProgramData\Ableton\Live 12\Resources\MIDI Remote Scripts\AbletonOSC
   ```

   **macOS:**
   ```
   /Applications/Ableton Live 12 Suite.app/Contents/App-Resources/MIDI Remote Scripts/AbletonOSC
   ```

2. Reinicia Ableton Live 12

### Paso 3: Activar el Control Surface

1. En Ableton: `Preferences` → `Link, Tempo & MIDI`
2. En la sección **Control Surface**, selecciona un slot vacío
3. Elige `AbletonOSC` del dropdown

### Paso 4: Verificar Conexión

El script escucha en:
- **Puerto de envío (a Ableton):** 11000
- **Puerto de recepción (desde Ableton):** 11001

Puedes verificar con:
```bash
# Enviar un test via OSC
python -c "
from pythonosc import udp_client
client = udp_client.SimpleUDPClient('127.0.0.1', 11000)
client.send_message('/live/test', [])
print('✅ Mensaje enviado a Ableton')
"
```

## Puertos por defecto

| Dirección | Puerto | Descripción |
|-----------|--------|-------------|
| App → Ableton | 11000 | Envío de comandos OSC |
| Ableton → App | 11001 | Recepción de respuestas |

## Comandos OSC disponibles

El API completo de AbletonOSC incluye:

- `/live/song/*` - Transport, tempo, scenes
- `/live/track/*` - Volume, pan, mute, solo, devices
- `/live/clip/*` - Fire, stop, add notes, get notes
- `/live/device/*` - Parameters, enable/disable
- `/live/clip_slot/*` - Create clips, delete clips

Documentación completa: https://github.com/ideoforms/AbletonOSC
