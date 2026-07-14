"""AI Engine using Ollama for local, free, open-source inference.

Uses Mistral 7B as the default model - excellent balance of quality,
speed, and resource usage. Runs 100% locally with no API costs.

Alternatives:
- llama3:8b - Meta's latest, great general reasoning
- mixtral:8x7b - Higher quality, needs more RAM
- gemma2:9b - Google's efficient model
- codellama:13b - Better for technical/code tasks
"""
import httpx
from typing import AsyncGenerator, Dict, List, Optional
from loguru import logger

from app.config import settings
from app.prompts.system_prompts import get_system_prompt


class AIEngine:
    """AI Engine powered by Ollama (local inference).

    Benefits:
    - 100% FREE - no API costs
    - 100% PRIVATE - data never leaves your machine
    - Open-source models (Mistral, Llama, etc.)
    - No internet required after model download
    """

    def __init__(self):
        self.base_url = settings.ollama_host
        self.model = settings.ollama_model
        self._client = httpx.AsyncClient(timeout=120.0)

    async def chat(
        self,
        messages: List[Dict[str, str]],
        context: str = "general",
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        """Send a chat message and get a complete response.

        Args:
            messages: Chat history [{"role": "user/assistant/system", "content": "..."}]
            context: Module context for system prompt (mixer, composition, etc.)
            temperature: Creativity (0.0 = precise, 1.0 = creative)
            max_tokens: Maximum response length

        Returns:
            AI response text
        """
        # Add specialized system prompt
        system_prompt = get_system_prompt(context)
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        try:
            response = await self._client.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": full_messages,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("message", {}).get("content", "")
        except httpx.ConnectError:
            logger.error("❌ Cannot connect to Ollama. Is it running?")
            return (
                "⚠️ No puedo conectar con Ollama. Asegúrate de que esté ejecutándose:\n\n"
                "1. Instala Ollama: https://ollama.ai\n"
                "2. Descarga el modelo: `ollama pull mistral`\n"
                "3. Inicia Ollama: `ollama serve`"
            )
        except Exception as e:
            logger.error(f"AI Engine error: {e}")
            return f"⚠️ Error en el motor de IA: {str(e)}"

    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        context: str = "general",
        temperature: float = 0.7,
    ) -> AsyncGenerator[str, None]:
        """Stream a chat response token by token.

        Args:
            messages: Chat history
            context: Module context for system prompt
            temperature: Creativity level

        Yields:
            Individual tokens as they're generated
        """
        system_prompt = get_system_prompt(context)
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        try:
            async with self._client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": full_messages,
                    "stream": True,
                    "options": {
                        "temperature": temperature,
                    },
                },
            ) as response:
                async for line in response.aiter_lines():
                    if line:
                        import json
                        data = json.loads(line)
                        if "message" in data:
                            content = data["message"].get("content", "")
                            if content:
                                yield content
                        if data.get("done", False):
                            break
        except httpx.ConnectError:
            yield "⚠️ Ollama no está disponible. Ejecuta: `ollama serve`"
        except Exception as e:
            yield f"⚠️ Error: {str(e)}"

    async def analyze_with_context(
        self,
        prompt: str,
        ableton_state: Dict,
        context: str = "general",
    ) -> str:
        """Analyze with Ableton session context included.

        This enriches the AI prompt with real-time session data
        (tracks, devices, tempo, etc.) for more relevant responses.
        """
        state_description = self._format_session_state(ableton_state)

        messages = [
            {
                "role": "user",
                "content": (
                    f"## Estado actual de mi sesión en Ableton Live:\n"
                    f"{state_description}\n\n"
                    f"## Mi pregunta/solicitud:\n{prompt}"
                ),
            }
        ]

        return await self.chat(messages, context=context)

    def _format_session_state(self, state: Dict) -> str:
        """Format Ableton session state for AI context."""
        parts = []

        if state.get("tempo"):
            parts.append(f"- **Tempo:** {state['tempo']} BPM")

        if state.get("tracks"):
            parts.append(f"- **Tracks ({len(state['tracks'])}):**")
            for track in state["tracks"][:16]:
                vol_pct = round(track.get("volume", 0) * 100)
                parts.append(f"  - [{track['index']}] {track['name']} (Vol: {vol_pct}%)")

        return "\n".join(parts) if parts else "- No hay información de sesión disponible"

    async def check_health(self) -> bool:
        """Check if Ollama is reachable and model is available."""
        try:
            response = await self._client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "").split(":")[0] for m in models]
                return self.model.split(":")[0] in model_names
            return False
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        """List available Ollama models."""
        try:
            response = await self._client.get(f"{self.base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [m.get("name", "") for m in models]
            return []
        except Exception:
            return []


# Singleton instance
ai_engine = AIEngine()
