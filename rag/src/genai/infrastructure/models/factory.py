from typing import Any
from src.genai.infrastructure.models.gemini import GeminiLLM
from src.genai.infrastructure.models.openai import OpenAILLM

class LLMFactory:
    """Factory para instanciar clientes de Modelos Fundacionales."""
    
    @staticmethod
    def get_client(provider: str = "gemini", model_name: str = None, temperature: float = 0.5) -> Any:
        provider = provider.lower()
        if provider == "gemini":
            name = model_name or "gemini-2.5-flash"
            return GeminiLLM.get_client(model_name=name, temperature=temperature)
        elif provider == "openai":
            name = model_name or "gpt-4o-mini"
            return OpenAILLM.get_client(model_name=name, temperature=temperature)
        else:
            raise ValueError(f"Proveedor de LLM '{provider}' no soportado. Usa 'gemini' u 'openai'.")
