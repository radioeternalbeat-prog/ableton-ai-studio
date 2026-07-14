#!/bin/bash
# AbletonAI Studio - Installation Script

echo "🎵 AbletonAI Studio - Instalación"
echo "=================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no encontrado. Instálalo desde python.org"
    exit 1
fi
echo "✅ Python 3 encontrado: $(python3 --version)"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js no encontrado. Instálalo desde nodejs.org"
    exit 1
fi
echo "✅ Node.js encontrado: $(node --version)"

# Check Ollama
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama no encontrado."
    echo "   Instálalo desde: https://ollama.ai"
    echo "   Luego ejecuta: ollama pull mistral"
else
    echo "✅ Ollama encontrado"
fi

echo ""
echo "📦 Instalando dependencias del backend..."
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..

echo ""
echo "📦 Instalando dependencias del frontend..."
cd frontend
npm install
cd ..

echo ""
echo "✅ Instalación completada!"
echo ""
echo "Próximos pasos:"
echo "  1. Instala Ollama: https://ollama.ai"
echo "  2. Descarga el modelo: ollama pull mistral"
echo "  3. Instala AbletonOSC en Ableton Live 12"
echo "  4. Ejecuta: ./scripts/start.sh"
