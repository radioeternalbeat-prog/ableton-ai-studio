"""AI Engine supporting two interchangeable providers:

1. Ollama (local, free, requires macOS 11+ / Windows / Linux)
2. OpenRouter (cloud, free tier, works on ANY operating system - including old Macs)

The provider is selected via AI_PROVIDER in .env ("ollama" or "openrouter").
Use OpenRouter if your machine can't run Ollama (e.g. old macOS, low RAM).

OpenRouter free models (no credit card required):
- meta-llama/llama-3.1-8b-instruct:free
- google/gemma-2-9b-it:free
- mistralai/mistral-7b-instruct:free
Get a free key at https://openrouter.ai/keys
"""
import json
import httpx
from typing import AsyncGenerator, Dict, List, Optional
from loguru import logger

from app.config import settings
from app.prompts.system_prompts import get_system_prompt


class AIEngine:
    """AI Engine that transparently routes to Ollama (local) or OpenRouter (cloud).

    Benefits:
    - Works even on machines that can't run Ollama (old macOS, low RAM, etc.)
    - Same interface regardless of provider - modules don't need to know which one is active
    - OpenRouter free tier requires no credit card
    """

    def __init__(self):
        self.provider = settings.ai_provider.lower().strip()

        # Ollama config
        self.ollama_base_url = settings.ollama_host
        self.ollama_model = settings.ollama_model

        # OpenRouter config
        self.openrouter_api_key = settings.openrouter_api_key
        self.openrouter_model = settings.openrouter_model
        self.openrouter_base_url = "https://openrouter.ai/api/v1"

        self._client = httpx.AsyncClient(timeout=120.0)

    @property
    def model(self) -> str:
        """Return the active model name for status display."""
        return self.openrouter_model if self.provider == "openrouter" else self.ollama_model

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
        system_prompt = get_system_prompt(context)
        full_messages = [{"role": "system", "content": system_prompt}] + messages

        if self.provider == "openrouter":
            return await self._chat_openrouter(full_messages, temperature, max_tokens)
        return await self._chat_ollama(full_messages, temperature, max_tokens)

    async def _chat_ollama(
        self, full_messages: List[Dict[str, str]], temperature: float, max_tokens: int
    ) -> str:
        try:
            response = await self._client.post(
                f"{self.ollama_base_url}/api/chat",
                json={
                    "model": self.ollama_model,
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
                "1. Instala Ollama: https://ollama.ai (requiere macOS 11+)\n"
                "2. Descarga el modelo: `ollama pull mistral`\n"
                "3. Inicia Ollama: `ollama serve`\n\n"
                "💡 Si tu Mac es antiguo y no puede correr Ollama, cambia "
                "`AI_PROVIDER=openrouter` en tu archivo .env para usar la nube gratis."
            )
        except Exception as e:
            logger.error(f"AI Engine (Ollama) error: {e}")
            return f"⚠️ Error en el motor de IA (Ollama): {str(e)}"

    async def _chat_openrouter(
        self, full_messages: List[Dict[str, str]], temperature: float, max_tokens: int
    ) -> str:
        if not self.openrouter_api_key:
            return (
                "⚠️ Falta la API key de OpenRouter.\n\n"
                "1. Crea una cuenta gratis en https://openrouter.ai (sin tarjeta de crédito)\n"
                "2. Genera una key en https://openrouter.ai/keys\n"
                "3. Ponla en tu archivo .env como: OPENROUTER_API_KEY=tu-key-aqui"
            )
        try:
            response = await self._client.post(
                f"{self.openrouter_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openrouter_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.openrouter_model,
                    "messages": full_messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except httpx.HTTPStatusError as e:
            logger.error(f"OpenRouter HTTP error: {e.response.text}")
            return f"⚠️ Error de OpenRouter ({e.response.status_code}): {e.response.text[:200]}"
        except Exception as e:
            logger.error(f"AI Engine (OpenRouter) error: {e}")
            return f"⚠️ Error en el motor de IA (OpenRouter): {str(e)}"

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

        if self.provider == "openrouter":
            async for token in self._chat_stream_openrouter(full_messages, temperature):
                yield token
            return

        async for token in self._chat_stream_ollama(full_messages, temperature):
            yield token

    async def _chat_stream_ollama(
        self, full_messages: List[Dict[str, str]], temperature: float
    ) -> AsyncGenerator[str, None]:
        try:
            async with self._client.stream(
                "POST",
                f"{self.ollama_base_url}/api/chat",
                json={
                    "model": self.ollama_model,
                    "messages": full_messages,
                    "stream": True,
                    "options": {"temperature": temperature},
                },
            ) as response:
                async for line in response.aiter_lines():
                    if line:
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

    async def _chat_stream_openrouter(
        self, full_messages: List[Dict[str, str]], temperature: float
    ) -> AsyncGenerator[str, None]:
        if not self.openrouter_api_key:
            yield "⚠️ Falta configurar OPENROUTER_API_KEY en tu archivo .env"
            return
        try:
            async with self._client.stream(
                "POST",
                f"{self.openrouter_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openrouter_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.openrouter_model,
                    "messages": full_messages,
                    "temperature": temperature,
                    "stream": True,
                },
            ) as response:
                async for line in response.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    payload = line[len("data: "):]
                    if payload.strip() == "[DONE]":
                        break
                    try:
                        data = json.loads(payload)
                        delta = data["choices"][0]["delta"].get("content", "")
                        if delta:
                            yield delta
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
        except Exception as e:
            yield f"⚠️ Error de OpenRouter: {str(e)}"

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
        """Check if the active AI provider is reachable and ready."""
        if self.provider == "openrouter":
            return bool(self.openrouter_api_key)
        try:
            response = await self._client.get(f"{self.ollama_base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "").split(":")[0] for m in models]
                return self.ollama_model.split(":")[0] in model_names
            return False
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        """List available models for the active provider."""
        if self.provider == "openrouter":
            return [self.openrouter_model]
        try:
            response = await self._client.get(f"{self.ollama_base_url}/api/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [m.get("name", "") for m in models]
            return []
        except Exception:
            return []


# Singleton instance
ai_engine = AIEngine()
