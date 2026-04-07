from typing import List
from src.genai.domain.entities.content import Query, Document, Answer
from src.genai.application.interfaces.llm import ILlm

class AnswerGenerator:
    """Node responsible for generating an answer from retrieved context."""
    def __init__(self, llm: ILlm):
        self.llm = llm
        
    def generate(self, query: Query, context: List[Document]) -> Answer:
        """Generate answer using LLM."""
        return self.llm.generate_answer(query, context)
