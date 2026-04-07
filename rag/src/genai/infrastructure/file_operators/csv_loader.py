import csv
from typing import List
from src.genai.application.interfaces.document_loader import IDocumentLoader
from src.genai.domain.entities.content import Document

class OptimizedCSVLoader(IDocumentLoader):
    """
    Optimizada para RAG: 
    Implementa la técnica "Rich Metadata & Semantic Chunking Separation".
    Extrae las columnas de texto largo como principal fuente semántica y 
    empaca el resto como metadatos para optimizar la búsqueda y preservar el contexto.
    """
    
    def load(self, source_path: str) -> List[Document]:
        documents = []
        
        # Enfoque resiliente para detectar la codificación (UTF-8, Latin-1, o UTF-8-SIG para Excel)
        working_encoding = 'utf-8'
        encodings_to_try = ['utf-8', 'latin-1', 'utf-8-sig', 'cp1252']
        
        for enc in encodings_to_try:
            try:
                with open(source_path, mode='r', encoding=enc) as f:
                    f.read(8000) # Intenta leer un pedazo considerable
                    working_encoding = enc
                    break
            except UnicodeDecodeError:
                continue

        # Lectura real del archivo separando Contenido de Metadatos
        with open(source_path, mode='r', encoding=working_encoding) as csvfile:
            # Puedes usar csv.Sniffer() si tuvieras delimitadores variables, pero asumimos ',' (estándar dictreader)
            # En caso de fallar con comas, pandas podría ser una opción más fuerte, pero esto es más rápido.
            sample = csvfile.read(2048)
            csvfile.seek(0)
            
            try:
                dialect = csv.Sniffer().sniff(sample)
                reader = csv.DictReader(csvfile, dialect=dialect)
            except csv.Error:
                # Si Sniffer falla, revertimos al default
                reader = csv.DictReader(csvfile)

            for i, row in enumerate(reader):
                # 1. Contenido Fuerte Semánticamente (Text Chunking)
                # Las columnas ricas en texto se usan para generar el vector (embeddings)
                title = row.get("Title", "").strip()
                description = row.get("Description_clean", "").strip()
                
                # Evitar documentos completamente vacíos
                if not title and not description:
                    continue
                    
                page_content = f"Title: {title}\nDescription: {description}"
                
                # 2. Enriquecimiento de Metadatos (Metadata Enrichment Technique)
                # Esto permite que guarden integridad estructurada sin ensuciar la similitud de vectores
                metadata = {
                    "year": row.get("Year", "").strip(),
                    "country": row.get("Country", "").strip(),
                    "form_of_violence": row.get("Form of Violence", "").strip(),
                    "type_of_measure": row.get("Type of Measure", "").strip(),
                    "measure_category": row.get("Measure_Category", "").strip(),
                    "source": row.get("Source", "").strip(),
                    "url": row.get("URL", "").strip(),
                    "row_index": i
                }
                
                # Limpiar metadatos vacíos para optimizar memoria en BD vectorial
                metadata = {k: v for k, v in metadata.items() if v}
                
                documents.append(Document(page_content=page_content, metadata=metadata))
                
        return documents
