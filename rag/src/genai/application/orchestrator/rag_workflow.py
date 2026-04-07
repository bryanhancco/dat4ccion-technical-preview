from src.genai.application.interfaces.document_loader import IDocumentLoader
from src.genai.application.interfaces.vector_store import IVectorStore
from src.genai.application.nodes.document_analyzer import DocumentAnalyzer
from src.genai.application.nodes.answer_generator import AnswerGenerator
from src.genai.domain.entities.content import Query, Answer

class RAGOrchestrator:
    """Main Orchestrator workflow for RAG operations."""
    def __init__(
        self,
        loader: IDocumentLoader,
        document_analyzer: DocumentAnalyzer,
        vector_store: IVectorStore,
        answer_generator: AnswerGenerator
    ):
        self.loader = loader
        self.document_analyzer = document_analyzer
        self.vector_store = vector_store
        self.answer_generator = answer_generator

    def ingest_data(self, source_path: str) -> None:
        """Pipeline to load, chunk, and embed documents."""
        print(f"Loading data from {source_path}...")
        raw_documents = self.loader.load(source_path)
        
        print("Analyzing and splitting documents...")
        chunks = self.document_analyzer.process(raw_documents)
        
        print(f"Storing {len(chunks)} chunks in vector store...")
        self.vector_store.add_documents(chunks)
        print("Data ingestion complete.")

    def run_query(self, query_text: str) -> Answer:
        """Pipeline to retrieve context and generate an answer."""
        query = Query(text=query_text)
        
        # 1. Retrieve Context
        print(f"Searching context for query: {query.text}...")
        context_docs = self.vector_store.search(query)
        
        # 2. Generate Answer
        print("Generating answer based on retrieved context...")
        answer = self.answer_generator.generate(query, context_docs)
        
        return answer
