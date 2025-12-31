from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
import sys

from app.config import settings
from app.api.routes import query, documents, health

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle manager"""
    # Startup
    logger.info("=" * 50)
    logger.info("Starting AutoResearch Copilot API...")
    logger.info(f"Primary LLM: {settings.primary_llm}")
    logger.info(f"Embedding Model: {settings.embedding_model}")
    logger.info(f"Vector Store: {settings.vector_store_type}")
    logger.info("=" * 50)
    
    yield
    
    # Shutdown
    logger.info("Shutting down AutoResearch Copilot API...")


app = FastAPI(
    title="AutoResearch Copilot API",
    description="""
    AI-powered research assistant with RAG and multi-agent reasoning.
    
    ## Features
    - **Multi-Agent System**: 5 specialized agents (Planner, Retriever, Reasoner, Critic, Final Answer)
    - **RAG Pipeline**: Document indexing and retrieval with LlamaIndex
    - **Citation Support**: Every answer includes source citations
    - **Confidence Scoring**: Hallucination detection and verification
    - **Follow-up Questions**: Intelligent question generation
    
    ## Tech Stack
    - FastAPI, LlamaIndex, LangChain, LangGraph
    - OpenAI GPT-4, HuggingFace embeddings
    - FAISS vector store
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(query.router, prefix="/api/v1", tags=["Research"])
app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "AutoResearch Copilot API",
        "version": "1.0.0",
        "description": "AI-powered research assistant with RAG and multi-agent reasoning",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True,
        log_level="info"
    )
