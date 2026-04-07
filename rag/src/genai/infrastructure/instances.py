import os
from dotenv import load_dotenv

# Load all environment variables (like API keys) at startup
load_dotenv()

from langchain_openai import OpenAIEmbeddings

# File Operators
from src.genai.infrastructure.file_operators.composite_loader import CompositeDocumentLoader
from src.genai.infrastructure.file_operators.text_splitter_impl import RecursiveTextSplitterImpl

# Memory
from src.genai.infrastructure.memory.chroma_memory import ChromaMemoryStore

# Models
from src.genai.infrastructure.models.openai_agent import OpenAILlmImpl

# Application dependencies
from src.genai.application.nodes.document_analyzer import DocumentAnalyzer
from src.genai.application.nodes.answer_generator import AnswerGenerator
from src.genai.application.orchestrator.rag_workflow import RAGOrchestrator

from src.genai.domain.prompts.rag_prompts import MICAELA_SYSTEM_PROMPT, RAG_SYSTEM_PROMPT

class AppBuilder:
    """Builder class responsible for managing instances and building the workflow orchestrator."""
    
    @staticmethod
    def _build_orchestrator(system_prompt: str) -> RAGOrchestrator:
        # Ensure OpenAI key is explicitly available
        api_key = os.getenv("OPENAI_API_KEY")
        
        # 1. Initialize Infrastructure Components
        loader = CompositeDocumentLoader()
        text_splitter = RecursiveTextSplitterImpl(chunk_size=1000, chunk_overlap=200)
        
        # Use embeddings for VectorStore (Memory)
        embeddings = OpenAIEmbeddings(api_key=api_key) if api_key else OpenAIEmbeddings()
        vector_store = ChromaMemoryStore(embeddings=embeddings, persist_directory="./chroma_db")
        
        # Initialize Large Language Model with the specific prompt
        llm = OpenAILlmImpl(model_name="gpt-4o-mini", system_prompt=system_prompt)
        
        # 2. Map infrastructure instances to Application Nodes
        document_analyzer = DocumentAnalyzer(splitter=text_splitter)
        answer_generator = AnswerGenerator(llm=llm)
        
        # 3. Assemble and Return Orchestrator
        return RAGOrchestrator(
            loader=loader,
            document_analyzer=document_analyzer,
            vector_store=vector_store,
            answer_generator=answer_generator
        )

    @staticmethod
    def build_rag_orchestrator() -> RAGOrchestrator:
        return AppBuilder._build_orchestrator(system_prompt=RAG_SYSTEM_PROMPT)

    @staticmethod
    def build_micaela_orchestrator() -> RAGOrchestrator:
        return AppBuilder._build_orchestrator(system_prompt=MICAELA_SYSTEM_PROMPT)
