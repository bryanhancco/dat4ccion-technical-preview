import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

class GeminiLLM:
    """Implementación de la infraestructura para modelos Gemini de Google."""
    
    @staticmethod
    def get_client(model_name: str = "gemini-2.5-flash", temperature: float = 0.7) -> ChatGoogleGenerativeAI:
        """
        Retorna una instancia inicializada del modelo Gemini de LangChain.
        Soporta el método .with_structured_output() de forma nativa.
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY no encontrada en las variables de entorno.")
        
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=temperature
        )
