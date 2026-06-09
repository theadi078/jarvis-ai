"""
============================================================
Aditya AI — AI Provider
Unified interface for Ollama (local) and OpenAI.
Seamlessly switch between providers from settings.
============================================================
"""

from loguru import logger
import config


class AIProvider:
    """
    Unified AI interface supporting:
    - Ollama (local, default)
    - OpenAI (cloud, optional)
    """

    def __init__(self):
        self.current_provider = config.DEFAULT_AI_PROVIDER
        self._ollama_client = None
        self._openai_client = None
        self._init_providers()

    def _init_providers(self):
        """Initialize available AI providers."""
        # Try Ollama
        try:
            import ollama
            self._ollama_module = ollama
            # Quick connectivity check
            models = ollama.list()
            model_names = [m["name"] for m in models.get("models", [])]
            logger.info(f"Ollama connected. Models: {model_names}")
            if config.OLLAMA_MODEL not in [m.split(":")[0] for m in model_names]:
                logger.warning(
                    f"Model '{config.OLLAMA_MODEL}' not found. "
                    f"Available: {model_names}. "
                    f"Run: ollama pull {config.OLLAMA_MODEL}"
                )
        except Exception as e:
            logger.warning(f"Ollama not available: {e}")
            self._ollama_module = None
            if self.current_provider == "ollama":
                logger.info("Falling back to OpenAI...")
                self.current_provider = "openai"

        # Try OpenAI
        try:
            if config.OPENAI_API_KEY:
                from openai import OpenAI
                self._openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
                logger.info("OpenAI client initialized.")
            else:
                logger.info("OpenAI API key not set. OpenAI disabled.")
        except Exception as e:
            logger.warning(f"OpenAI init failed: {e}")
            self._openai_client = None

    def chat(self, messages: list[dict]) -> str:
        """
        Send messages to the active AI provider.

        Args:
            messages: List of {role, content} dicts including system prompt.

        Returns:
            AI response text.
        """
        if self.current_provider == "ollama":
            return self._chat_ollama(messages)
        elif self.current_provider == "openai":
            return self._chat_openai(messages)
        else:
            return "No AI provider configured. Please check settings."

    def _chat_ollama(self, messages: list[dict]) -> str:
        """Chat using local Ollama."""
        if not self._ollama_module:
            return "Ollama is not running. Please start Ollama and try again."
        try:
            response = self._ollama_module.chat(
                model=config.OLLAMA_MODEL,
                messages=messages,
                options={
                    "temperature": 0.7,
                    "num_predict": 1024,
                },
            )
            return response["message"]["content"].strip()
        except Exception as e:
            logger.error(f"Ollama chat error: {e}")
            return f"Ollama error: {e}. Is Ollama running? Try: ollama serve"

    def _chat_openai(self, messages: list[dict]) -> str:
        """Chat using OpenAI API."""
        if not self._openai_client:
            return "OpenAI is not configured. Please add your API key in settings."
        try:
            response = self._openai_client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=messages,
                max_tokens=1024,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI chat error: {e}")
            return f"OpenAI error: {e}"

    def analyze_image(self, image_path: str, prompt: str) -> str:
        """
        Analyze an image using vision model.
        Used for screenshot analysis and screen awareness.
        """
        import base64
        from pathlib import Path

        try:
            image_data = base64.b64encode(Path(image_path).read_bytes()).decode()
        except Exception as e:
            return f"Could not read image: {e}"

        if self.current_provider == "ollama":
            return self._vision_ollama(image_data, prompt)
        elif self.current_provider == "openai":
            return self._vision_openai(image_data, prompt)
        return "Vision not available."

    def _vision_ollama(self, image_data: str, prompt: str) -> str:
        """Vision analysis via Ollama llava model."""
        if not self._ollama_module:
            return "Ollama not available."
        try:
            response = self._ollama_module.chat(
                model=config.OLLAMA_VISION_MODEL,
                messages=[{
                    "role": "user",
                    "content": prompt,
                    "images": [image_data],
                }],
            )
            return response["message"]["content"].strip()
        except Exception as e:
            logger.error(f"Ollama vision error: {e}")
            return f"Vision analysis failed: {e}"

    def _vision_openai(self, image_data: str, prompt: str) -> str:
        """Vision analysis via OpenAI GPT-4V."""
        if not self._openai_client:
            return "OpenAI not configured."
        try:
            response = self._openai_client.chat.completions.create(
                model=config.OPENAI_VISION_MODEL,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {
                            "url": f"data:image/png;base64,{image_data}"
                        }},
                    ],
                }],
                max_tokens=1024,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"OpenAI vision error: {e}")
            return f"Vision analysis failed: {e}"

    def set_provider(self, provider: str):
        """Switch the active AI provider."""
        if provider in ("ollama", "openai"):
            self.current_provider = provider
            logger.info(f"AI provider set to: {provider}")
        else:
            logger.warning(f"Unknown provider: {provider}")

    def get_available_models(self) -> list[str]:
        """Return list of available Ollama models."""
        if not self._ollama_module:
            return []
        try:
            models = self._ollama_module.list()
            return [m["name"] for m in models.get("models", [])]
        except Exception:
            return []
