from llama_index.core import VectorStoreIndex, StorageContext, load_index_from_storage
from llama_index.core.node_parser import SentenceSplitter
from llama_index.vector_stores.faiss import FaissVectorStore
from llama_index.core import Settings
from typing import List
import faiss
import os
import logging

from app.rag.embeddings import embedding_manager
from app.rag.loaders import document_loader
from app.config import settings as app_settings

logger = logging.getLogger(__name__)


class RAGIndexer:
    """
    Vector store indexer using LlamaIndex and FAISS
    
    Features:
    - Semantic chunking with overlap
    - FAISS vector store for fast similarity search
    - Persistent storage
    - Incremental indexing
    """
    
    def __init__(self):
        self.vector_store_path = app_settings.vector_store_path
        self.index = None
        
        # Configure LlamaIndex global settings
        Settings.embed_model = embedding_manager.get_embed_model()
        Settings.chunk_size = 512
        Settings.chunk_overlap = 50
        
        logger.info(f"Configured LlamaIndex: chunk_size={Settings.chunk_size}, overlap={Settings.chunk_overlap}")
        
        # Initialize or load index
        self._initialize_index()
    
    def _initialize_index(self):
        """Initialize or load existing vector store"""
        os.makedirs(self.vector_store_path, exist_ok=True)
        
        try:
            # Try to load existing index
            storage_context = StorageContext.from_defaults(
                persist_dir=self.vector_store_path
            )
            self.index = load_index_from_storage(storage_context)
            logger.info(f"Loaded existing vector store from {self.vector_store_path}")
            
        except Exception as e:
            logger.info(f"No existing index found, creating new one: {e}")
            
            # Create new FAISS index
            # OpenAI embeddings are 1536 dimensional
            dimension = 1536
            faiss_index = faiss.IndexFlatL2(dimension)
            
            vector_store = FaissVectorStore(faiss_index=faiss_index)
            storage_context = StorageContext.from_defaults(vector_store=vector_store)
            
            # Create empty index
            self.index = VectorStoreIndex(
                [],
                storage_context=storage_context
            )
            
            logger.info(f"Created new FAISS vector store (dimension={dimension})")
    
    async def index_documents(self, file_paths: List[str]) -> int:
        """
        Index documents and return number of chunks created
        
        Args:
            file_paths: List of file paths to index
            
        Returns:
            Number of document chunks created
        """
        all_documents = []
        
        for file_path in file_paths:
            try:
                if file_path.endswith('.pdf'):
                    docs = document_loader.load_pdf(file_path)
                    all_documents.extend(docs)
                elif file_path.endswith(('.txt', '.md')):
                    docs = document_loader.load_text(file_path)
                    all_documents.extend(docs)
                else:
                    logger.warning(f"Unsupported file type: {file_path}")
                    
            except Exception as e:
                logger.error(f"Failed to load {file_path}: {e}")
                continue
        
        if not all_documents:
            logger.warning("No documents to index")
            return 0
        
        # Add documents to index
        logger.info(f"Indexing {len(all_documents)} documents...")
        
        for doc in all_documents:
            self.index.insert(doc)
        
        # Persist to disk
        self.index.storage_context.persist(persist_dir=self.vector_store_path)
        
        logger.info(f"Successfully indexed {len(all_documents)} chunks and persisted to {self.vector_store_path}")
        return len(all_documents)
    
    def get_index(self):
        """Get the vector store index"""
        return self.index


# Global RAG indexer instance
rag_indexer = RAGIndexer()
