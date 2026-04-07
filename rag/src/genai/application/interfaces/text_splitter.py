from abc import ABC, abstractmethod
from typing import List
from src.genai.domain.entities.content import Document

class ITextSplitter(ABC):
    @abstractmethod
    def split(self, documents: List[Document]) -> List[Document]:
        pass
