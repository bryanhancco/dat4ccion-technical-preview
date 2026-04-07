import os
from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.genai.application.interfaces.llm import ILlm
from src.genai.domain.entities.content import Query, Document, Answer
from src.genai.domain.prompts.rag_prompts import RAG_SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

class OpenAILlmImpl(ILlm):
    """Infrastructure implementation of ILlm using OpenAI."""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo", system_prompt: str = RAG_SYSTEM_PROMPT):
        # Make sure OPENAI_API_KEY is available in the environment
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is missing from environment variables.")
            
        self.system_prompt = system_prompt
        self.llm = ChatOpenAI(model=model_name, temperature=0, api_key=api_key)
        
    def generate_answer(self, query: Query, context: List[Document]) -> Answer:
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", self.system_prompt),
            ("human", "{question}")
        ])
        
        chain = prompt_template | self.llm
        
        # Format context injecting metadata properly for LLM consumption
        context_parts = []
        for i, doc in enumerate(context):
            meta_str = " | ".join([f"{k}: {v}" for k, v in doc.metadata.items() if v])
            context_parts.append(f"--- Documento {i+1} ---\nMETADATA: {meta_str}\nCONTENT:\n{doc.page_content}")
            
        context_str = "\n\n".join(context_parts)
        
        response = chain.invoke({
            "context": context_str,
            "question": query.text
        })
        
        return Answer(text=response.content, source_documents=context)
