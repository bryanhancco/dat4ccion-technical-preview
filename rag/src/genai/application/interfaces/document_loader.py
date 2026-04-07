from abc import ABC, abstractmethod
from typing import List
from src.genai.domain.entities.content import Document

class IDocumentLoader(ABC):
    @abstractmethod
    def load(self, source_path: str) -> List[Document]:
        pass
