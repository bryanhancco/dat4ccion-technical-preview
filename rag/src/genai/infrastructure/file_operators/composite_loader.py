import os
from typing import List
from src.genai.application.interfaces.document_loader import IDocumentLoader
from src.genai.domain.entities.content import Document
from src.genai.infrastructure.file_operators.pdf_loader import LangchainPDFLoader
from src.genai.infrastructure.file_operators.csv_loader import OptimizedCSVLoader

class CompositeDocumentLoader(IDocumentLoader):
    """A loader that routes to the appropriate specific loader based on file extension."""
    
    def __init__(self):
        self.loaders = {
            ".pdf": LangchainPDFLoader(),
            ".csv": OptimizedCSVLoader()
        }

    def load(self, source_path: str) -> List[Document]:
        _, ext = os.path.splitext(source_path)
        ext = ext.lower()
        
        loader = self.loaders.get(ext)
        if not loader:
            raise ValueError(f"Unsupported file extension: {ext}")
            
        return loader.load(source_path)
