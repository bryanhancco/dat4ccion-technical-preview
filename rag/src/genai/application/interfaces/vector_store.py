from abc import ABC, abstractmethod
from typing import List
from src.genai.domain.entities.content import Document, Query

class IVectorStore(ABC):
    @abstractmethod
    def add_documents(self, documents: List[Document]) -> None:
        pass

    @abstractmethod
    def search(self, query: Query, k: int = 4) -> List[Document]:
        pass
