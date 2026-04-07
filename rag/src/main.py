import os
import re
import time
import unicodedata
import shutil
import pathlib
import requests
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

# Directory where generated audio files are saved (served by Next.js as /audio/*)
AUDIO_DIR = pathlib.Path(__file__).parent.parent.parent / "front" / "public" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

from src.genai.infrastructure.instances import AppBuilder

app = FastAPI(title="RAG Application API", version="1.0.0", description="API para interactuar con nuestro RAG")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup App Dependency
# It attempts to build the Orchestrator on startup
try:
    orchestrator = AppBuilder.build_rag_orchestrator()
    micaela_orchestrator = AppBuilder.build_micaela_orchestrator()
except Exception as e:
    orchestrator = None
    micaela_orchestrator = None
    print(f"Warning: RAG system could not be initialized. Details: {e}")

class QueryRequest(BaseModel):
    query: str

class DocumentSource(BaseModel):
    page_content: str
    metadata: Dict[str, Any]

class ApplyFilters(BaseModel):
    countries: List[str] = []
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    violence_types: List[str] = []
    measure_categories: List[str] = []

class AnswerResponse(BaseModel):
    answer: str
    sources: List[DocumentSource]
    apply_filters: Optional[ApplyFilters] = None

class TtsRequest(BaseModel):
    text: str

class TtsResponse(BaseModel):
    audio_url: str


def _norm(text: str) -> str:
    """Lowercase and strip diacritics for accent-insensitive matching."""
    return unicodedata.normalize("NFD", text.lower()).encode("ascii", "ignore").decode()


# Alias → canonical name (as used in the CSV dataset).
# Keys are the Spanish/English variants that may appear in a query.
# Sorted by length DESC at use-time so "Costa Rica" matches before "Rica".
_COUNTRY_ALIASES: Dict[str, str] = {
    # ── Americas ──────────────────────────────────────────────────────────────
    "argentina": "Argentina",
    "bolivia": "Bolivia",
    "brasil": "Brazil", "brazil": "Brazil",
    "chile": "Chile",
    "colombia": "Colombia",
    "costa rica": "Costa Rica",
    "cuba": "Cuba",
    "republica dominicana": "Dominican Republic",
    "rep dominicana": "Dominican Republic",
    "dominicana": "Dominican Republic",
    "dominican republic": "Dominican Republic",
    "ecuador": "Ecuador",
    "el salvador": "El Salvador",
    "guatemala": "Guatemala",
    "haiti": "Haiti", "haití": "Haiti",
    "honduras": "Honduras",
    "jamaica": "Jamaica",
    "mexico": "Mexico", "méxico": "Mexico",
    "nicaragua": "Nicaragua",
    "panama": "Panama", "panamá": "Panama",
    "paraguay": "Paraguay",
    "peru": "Peru", "perú": "Peru",
    "trinidad y tobago": "Trinidad and Tobago",
    "trinidad and tobago": "Trinidad and Tobago",
    "trinidad": "Trinidad and Tobago",
    "uruguay": "Uruguay",
    "venezuela": "Venezuela",
    "canada": "Canada", "canadá": "Canada",
    "estados unidos": "United States",
    "united states": "United States",
    "guyana": "Guyana",
    "suriname": "Suriname", "surinam": "Suriname",
    "belize": "Belize", "belice": "Belize",
    # ── Europe ───────────────────────────────────────────────────────────────
    "spain": "Spain", "españa": "Spain",
    "france": "France", "francia": "France",
    "germany": "Germany", "alemania": "Germany",
    "italy": "Italy", "italia": "Italy",
    "portugal": "Portugal",
    "united kingdom": "United Kingdom", "reino unido": "United Kingdom",
    "sweden": "Sweden", "suecia": "Sweden",
    "norway": "Norway", "noruega": "Norway",
    "denmark": "Denmark", "dinamarca": "Denmark",
    "finland": "Finland", "finlandia": "Finland",
    "austria": "Austria",
    "switzerland": "Switzerland", "suiza": "Switzerland",
    "poland": "Poland", "polonia": "Poland",
    "turkey": "Turkey", "turquia": "Turkey",
    "ukraine": "Ukraine", "ucrania": "Ukraine",
    "russia": "Russia", "rusia": "Russia",
    "greece": "Greece", "grecia": "Greece",
    # ── Africa ───────────────────────────────────────────────────────────────
    "nigeria": "Nigeria",
    "kenya": "Kenya", "kenia": "Kenya",
    "ethiopia": "Ethiopia", "etiopia": "Ethiopia",
    "south africa": "South Africa", "sudafrica": "South Africa",
    "ghana": "Ghana",
    "tanzania": "Tanzania",
    "uganda": "Uganda",
    "rwanda": "Rwanda", "ruanda": "Rwanda",
    "senegal": "Senegal",
    "morocco": "Morocco", "marruecos": "Morocco",
    "egypt": "Egypt", "egipto": "Egypt",
    # ── Asia ─────────────────────────────────────────────────────────────────
    "india": "India",
    "china": "China",
    "japan": "Japan", "japon": "Japan",
    "south korea": "South Korea", "corea del sur": "South Korea",
    "indonesia": "Indonesia",
    "philippines": "Philippines", "filipinas": "Philippines",
    "thailand": "Thailand", "tailandia": "Thailand",
    "vietnam": "Vietnam", "viet nam": "Viet Nam",
    "bangladesh": "Bangladesh",
    "pakistan": "Pakistan", "pakista": "Pakistan",
    "nepal": "Nepal",
    "iran": "Iran", "irán": "Iran",
    "iraq": "Iraq", "irak": "Iraq",
    "saudi arabia": "Saudi Arabia", "arabia saudita": "Saudi Arabia",
    "jordan": "Jordan", "jordania": "Jordan",
    "israel": "Israel",
    "palestine": "Palestine", "palestina": "Palestine",
    "syria": "Syria", "siria": "Syria",
    "yemen": "Yemen",
    "afghanistan": "Afghanistan", "afganistan": "Afghanistan",
    # ── Oceania ───────────────────────────────────────────────────────────────
    "australia": "Australia",
    "new zealand": "New Zealand", "nueva zelanda": "New Zealand",
}


def extract_filters(query: str) -> Optional[ApplyFilters]:
    """
    Derive dashboard filters purely from the query text.

    - Country  : detected via alias lookup (accent-insensitive, longest match first)
    - Year     : only explicit years in the query (e.g. "entre 2012 y 2016")
    - Violence : always [] → frontend treats empty as "all"
    - Measure  : always [] → frontend treats empty as "all"
    """
    q_norm = _norm(query)

    # ── 1. Country ────────────────────────────────────────────────────────────
    matched_countries: List[str] = []
    seen: set = set()
    for alias in sorted(_COUNTRY_ALIASES, key=len, reverse=True):  # longest first avoids partial matches
        canonical = _COUNTRY_ALIASES[alias]
        if canonical not in seen and _norm(alias) in q_norm:
            matched_countries.append(canonical)
            seen.add(canonical)

    # ── 2. Year range — from query text only ──────────────────────────────────
    query_years = sorted(int(y) for y in re.findall(r"\b(19|20)\d{2}\b", query))
    year_from: Optional[int] = query_years[0] if query_years else None
    year_to:   Optional[int] = query_years[-1] if len(query_years) > 1 else None

    # ── 3. Nothing useful → skip ──────────────────────────────────────────────
    if not matched_countries and year_from is None:
        return None

    return ApplyFilters(
        countries=matched_countries,
        year_from=year_from,
        year_to=year_to,
        violence_types=[],      # empty = show all
        measure_categories=[],  # empty = show all
    )

def _strip_markdown(text: str) -> str:
    """Remove markdown syntax before sending text to a TTS engine."""
    text = re.sub(r"```[\s\S]*?```", " ", text)          # fenced code blocks
    text = re.sub(r"`[^`\n]+`", "", text)                # inline code
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)  # headings
    text = re.sub(r"\*{1,3}([^*\n]+)\*{1,3}", r"\1", text)     # bold/italic
    text = re.sub(r"_{1,3}([^_\n]+)_{1,3}", r"\1", text)       # underscores
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)       # links → text only
    text = re.sub(r"^[-*+]\s+", "", text, flags=re.MULTILINE)   # bullet lists
    text = re.sub(r"^\d+\.\s+", "", text, flags=re.MULTILINE)   # numbered lists
    text = re.sub(r"^>\s*", "", text, flags=re.MULTILINE)       # blockquotes
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Welcome to the RAG API. Send POST to /ask or /ask/micaela to query."}

@app.post("/ask", response_model=AnswerResponse, tags=["RAG"])
async def ask_question(request: QueryRequest):
    """Ask a question to the RAG system and retrieve the context-augmented AI answer."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="RAG system not initialized. Verifique su API Key.")
    try:
        answer = orchestrator.run_query(request.query)
        sources = [
            DocumentSource(page_content=doc.page_content, metadata=doc.metadata)
            for doc in answer.source_documents
        ]
        return AnswerResponse(
            answer=answer.text,
            sources=sources,
            apply_filters=extract_filters(request.query),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/ask/micaela", response_model=AnswerResponse, tags=["RAG (Micaela)"])
async def ask_micaela(request: QueryRequest):
    """Ask a question to Micaela, our specialized legal assistant for Latin America and the Caribbean."""
    if not micaela_orchestrator:
        raise HTTPException(status_code=503, detail="RAG system for Micaela not initialized. Verifique su API Key.")
    try:
        answer = micaela_orchestrator.run_query(request.query)
        sources = [
            DocumentSource(page_content=doc.page_content, metadata=doc.metadata)
            for doc in answer.source_documents
        ]
        return AnswerResponse(
            answer=answer.text,
            sources=sources,
            apply_filters=extract_filters(request.query),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/ingest", tags=["RAG"])
async def ingest_document(file: UploadFile = File(...)):
    """Upload and ingest a PDF document into our Chroma vector store memory."""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="RAG system not initialized.")
        
    if not (file.filename.lower().endswith('.pdf') or file.filename.lower().endswith('.csv')):
        raise HTTPException(status_code=400, detail="Solo se soportan archivos PDF y CSV.")
        
    # Create temp directory
    temp_dir = "./temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_file_path = os.path.join(temp_dir, file.filename)
    
    try:
        # Save file to disk because Langchain PyPDFLoader requires a file path
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Run orchestrated ingestion pipeline
        orchestrator.ingest_data(temp_file_path)
        
        return JSONResponse(status_code=200, content={"message": f"Successfully ingested {file.filename}"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error de ingestión: {str(e)}")
    finally:
        # Clean up the file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

@app.post("/tts", response_model=TtsResponse, tags=["Audio"])
async def text_to_speech(request: TtsRequest):
    """Convert text to speech via Deepgram and save the MP3 locally for the frontend."""
    api_key = os.environ.get("DEEPGRAM_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="DEEPGRAM_API_KEY not configured")

    clean = _strip_markdown(request.text)
    if not clean:
        raise HTTPException(status_code=400, detail="Empty text after markdown cleanup")

    # Purge audio files older than 1 hour to avoid filling public/audio/
    now = time.time()
    for old in AUDIO_DIR.glob("micaela_*.mp3"):
        if now - old.stat().st_mtime > 3600:
            old.unlink(missing_ok=True)

    filename = f"micaela_{int(now * 1000)}.mp3"
    filepath = AUDIO_DIR / filename

    resp = requests.post(
        "https://api.deepgram.com/v1/speak",
        params={"model": "aura-2-celeste-es", "encoding": "mp3"},
        headers={"Authorization": f"Token {api_key}", "Content-Type": "application/json"},
        json={"text": clean},
        timeout=30,
    )

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"Deepgram TTS error {resp.status_code}: {resp.text[:200]}")

    filepath.write_bytes(resp.content)
    return TtsResponse(audio_url=f"/audio/{filename}")
