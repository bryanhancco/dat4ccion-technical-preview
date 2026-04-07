from abc import ABC, abstractmethod
from typing import List
from src.genai.domain.entities.content import Document, Query, Answer

class ILlm(ABC):
    @abstractmethod
    def generate_answer(self, query: Query, context: List[Document]) -> Answer:
        pass
