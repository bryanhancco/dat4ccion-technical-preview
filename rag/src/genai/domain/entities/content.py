from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class Document:
    page_content: str
    metadata: Dict[str, Any]

@dataclass
class Query:
    text: str
    
@dataclass
class Answer:
    text: str
    source_documents: List[Document]
