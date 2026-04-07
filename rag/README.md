# LangChain RAG Application

This project implements a Retrieval-Augmented Generation (RAG) system adhering to a strict Clean Architecture / Domain-Driven Design (DDD) pattern. The architecture ensures that the core application logic is decoupled from external infrastructure such as large language models (LLMs), databases, or file systems.

## 🏗 Architecture Overview

The codebase is organized into four main layers (located in `src/genai/`):

1. **Domain (`domain/`)**: The core of our system. It contains fundamental data structures (`entities`) such as `Document`, `Query`, and `Answer`, alongside the core system `prompts` used for generation.
2. **Application (`application/`)**: Defines the *what* and the workflow rules without knowing *how* it's done under the hood. 
   - **Interfaces**: Contracts (`ILlm`, `IDocumentLoader`, `IVectorStore`) that dictate how the application communicates with external providers.
   - **Nodes**: Logical execution steps (e.g., `DocumentAnalyzer`, `AnswerGenerator`).
   - **Orchestrator**: The `RAGOrchestrator` orchestrates the flow of data across the steps for ingestion and querying.
3. **Infrastructure (`infrastructure/`)**: The *how*. It houses the concrete implementations of the interfaces defined in the application layer.
   - **File Operators**: `LangchainPDFLoader` and `RecursiveTextSplitterImpl`.
   - **Memory**: Local persistence with `ChromaMemoryStore`.
   - **Model**: `OpenAILlmImpl` leveraging `langchain_openai`.
   - **Instances/Builder**: Factory that wires up infrastructure to application interfaces seamlessly.
4. **Presentation / Serving Interfaces (`presentation/`)**: Exposure layers for consumers. Provides both a **CLI** entry point and a **FastAPI** web service.

## 🛠 Prerequisites

- Python 3.9+
- The dependencies listed in `requirements.txt`

## ⚙️ Setup Instructions

1. **Environment Setup**:
   Create a `.env` file in the root of the project (you can copy `.env.example`). Add your OpenAI API Key:
   ```env
   OPENAI_API_KEY=your_actual_key_here
   ```

2. **Install Dependencies**:
   If not already done, make sure to install all the required libraries:
   ```bash
   pip install -r requirements.txt
   ```
   *(For the API interface, make sure `fastapi` and `uvicorn` are also installed).*

## 🚀 Usage

### Command Line Interface (CLI)

The CLI provides an easy way to interact with your local Vector Store and LLM.

**1. Ingesting Data:**
Load and chunk a PDF document into our ChromaDB memory.
```bash
python -m src.genai.presentation.cli.commands ingest path/to/your/file.pdf
```

**2. Querying:**
Ask the RAG system a question based on your indexed documents.
```bash
python -m src.genai.presentation.cli.commands ask "What is the summary of the provided text?"
```

### FastAPI Web Server

You can also run the application as a RESTful web service.

**1. Start the Server:**
```bash
uvicorn src.main:app --reload
```

**2. API Request:**
Send a POST request to `/ask`.
```bash
curl -X 'POST' \
  'http://localhost:8000/ask' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
  "query": "What is the summary of the provided text?"
}'
```

*(You can also use the interactive swagger UI by navigating to `http://localhost:8000/docs` in your browser).*
