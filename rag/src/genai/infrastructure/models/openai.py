import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

class OpenAILLM:
    """Implementación de la infraestructura para modelos OpenAI (ChatGPT)."""
    
    @staticmethod
    def get_client(model_name: str = "gpt-4o-mini", temperature: float = 0.7) -> ChatOpenAI:
        """
        Retorna una instancia inicializada del modelo OpenAI de LangChain.
        Soporta el método .with_structured_output() de forma nativa.
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY no encontrada en las variables de entorno.")
        
        return ChatOpenAI(
            model=model_name,
            api_key=api_key,
            temperature=temperature
        )
