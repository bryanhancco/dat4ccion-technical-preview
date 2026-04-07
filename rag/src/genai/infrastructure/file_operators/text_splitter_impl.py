from typing import List
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.genai.application.interfaces.text_splitter import ITextSplitter
from src.genai.domain.entities.content import Document
from langchain_core.documents import Document as LCDocument

class RecursiveTextSplitterImpl(ITextSplitter):
    """Infrastructure implementation of ITextSplitter using LangChain."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

    def split(self, documents: List[Document]) -> List[Document]:
        # Convert Domain Entity to LangChain Document format
        lc_docs = [LCDocument(page_content=doc.page_content, metadata=doc.metadata) for doc in documents]
        
        # Split using Langchain's robust text splitter
        split_lc_docs = self.splitter.split_documents(lc_docs)
        
        # Convert back to Domain Entity
        return [Document(page_content=doc.page_content, metadata=doc.metadata) for doc in split_lc_docs]
