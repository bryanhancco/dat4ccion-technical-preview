from typing import List
import os
from langchain_community.vectorstores import Chroma
from langchain_core.embeddings import Embeddings
from langchain_core.documents import Document as LCDocument
from src.genai.application.interfaces.vector_store import IVectorStore
from src.genai.domain.entities.content import Document, Query

class ChromaMemoryStore(IVectorStore):
    """Infrastructure implementation of IVectorStore using ChromaDB."""
    
    def __init__(self, embeddings: Embeddings, persist_directory: str = "./chroma_db"):
        self.embeddings = embeddings
        self.persist_directory = persist_directory
        self.vectorstore = Chroma(
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )

    def add_documents(self, documents: List[Document]) -> None:
        # Map to Langchain Document
        lc_docs = [LCDocument(page_content=doc.page_content, metadata=doc.metadata) for doc in documents]
        
        # Insert and persist
        self.vectorstore.add_documents(lc_docs)

    def search(self, query: Query, k: int = 4) -> List[Document]:
        # Search similarities
        results = self.vectorstore.similarity_search(query.text, k=k)
        
        # Map back to Domain Entity
        return [Document(page_content=doc.page_content, metadata=doc.metadata) for doc in results]
