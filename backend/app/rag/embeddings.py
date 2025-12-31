from llama_index.embeddings.openai import OpenAIEmbedding
# from llama_index.embeddings.huggingface import HuggingFaceEmbedding  # Disabled due to Windows PyTorch DLL issues
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """
    Manages embedding models with fallback support
    
    Primary: OpenAI embeddings (text-embedding-3-small)
    Fallback: Disabled on Windows due to PyTorch DLL compatibility issues
    """
    
    def __init__(self):
        # Primary embedding model
        try:
            self.primary_embed = OpenAIEmbedding(
                model=settings.embedding_model,
                api_key=settings.openai_api_key
            )
            logger.info(f"Initialized OpenAI embeddings: {settings.embedding_model}")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI embeddings: {e}")
            raise
        
        # Fallback embedding model - DISABLED on Windows
        self.fallback_embed = None
        logger.info("HuggingFace fallback embeddings disabled (Windows compatibility)")
        
        # Uncomment below if on Linux/Mac and want HuggingFace fallback:
        # if settings.huggingface_api_key:
        #     try:
        #         self.fallback_embed = HuggingFaceEmbedding(
        #             model_name="BAAI/bge-small-en-v1.5"
        #         )
        #         logger.info("Initialized HuggingFace fallback embeddings")
        #     except Exception as e:
        #         logger.warning(f"Failed to initialize HuggingFace embeddings: {e}")
    
    async def get_embedding(self, text: str):
        """Get embedding for text with fallback support"""
        try:
            return await self.primary_embed.aget_embedding(text)
        except Exception as e:
            logger.warning(f"Primary embedding failed: {e}")
            if self.fallback_embed:
                logger.info("Using fallback embeddings")
                return await self.fallback_embed.aget_embedding(text)
            raise
    
    def get_embed_model(self):
        """Get the primary embedding model instance"""
        return self.primary_embed


# Global embedding manager instance
embedding_manager = EmbeddingManager()
