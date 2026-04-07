from typing import List
from langchain_community.document_loaders import PyPDFLoader
from src.genai.application.interfaces.document_loader import IDocumentLoader
from src.genai.domain.entities.content import Document

class LangchainPDFLoader(IDocumentLoader):
    """Infrastructure implementation of IDocumentLoader using LangChain's PyPDFLoader."""
    
    def load(self, source_path: str) -> List[Document]:
        loader = PyPDFLoader(source_path)
        lc_docs = loader.load()
        # Map to Domain Entity
        return [Document(page_content=doc.page_content, metadata=doc.metadata) for doc in lc_docs]
