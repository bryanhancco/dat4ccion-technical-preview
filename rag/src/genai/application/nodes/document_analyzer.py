from typing import List
from src.genai.domain.entities.content import Document
from src.genai.application.interfaces.text_splitter import ITextSplitter

class DocumentAnalyzer:
    """Node responsible for analyzing and chunking documents."""
    def __init__(self, splitter: ITextSplitter):
        self.splitter = splitter
        
    def process(self, documents: List[Document]) -> List[Document]:
        """Analyze and split documents into manageable chunks."""
        return self.splitter.split(documents)
