from llama_index.core import SimpleDirectoryReader, Document
from llama_index.readers.file import PDFReader
from typing import List
import logging
import os

logger = logging.getLogger(__name__)


class DocumentLoader:
    """
    Document loader supporting multiple formats
    
    Currently supports:
    - PDF files (with page-level tracking)
    - Text files
    - Markdown files
    """
    
    def __init__(self):
        self.pdf_reader = PDFReader()
    
    def load_pdf(self, file_path: str) -> List[Document]:
        """
        Load PDF with page-level tracking
        
        Each page becomes a separate document with metadata containing:
        - source: file path
        - page: page number
        - type: 'pdf'
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"File not found: {file_path}")
            
            documents = self.pdf_reader.load_data(file=file_path)
            
            # Add metadata to each page
            for i, doc in enumerate(documents):
                doc.metadata.update({
                    "source": os.path.basename(file_path),
                    "full_path": file_path,
                    "page": i + 1,
                    "type": "pdf"
                })
            
            logger.info(f"Loaded {len(documents)} pages from {os.path.basename(file_path)}")
            return documents
            
        except Exception as e:
            logger.error(f"Failed to load PDF {file_path}: {e}")
            raise
    
    def load_text(self, file_path: str) -> List[Document]:
        """Load text file as a single document"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            doc = Document(
                text=content,
                metadata={
                    "source": os.path.basename(file_path),
                    "full_path": file_path,
                    "type": "text"
                }
            )
            
            logger.info(f"Loaded text file: {os.path.basename(file_path)}")
            return [doc]
            
        except Exception as e:
            logger.error(f"Failed to load text file {file_path}: {e}")
            raise
    
    def load_directory(self, directory: str) -> List[Document]:
        """Load all supported documents from a directory"""
        try:
            reader = SimpleDirectoryReader(
                input_dir=directory,
                recursive=True,
                required_exts=[".pdf", ".txt", ".md"]
            )
            documents = reader.load_data()
            
            logger.info(f"Loaded {len(documents)} documents from {directory}")
            return documents
            
        except Exception as e:
            logger.error(f"Failed to load directory {directory}: {e}")
            raise


# Global document loader instance
document_loader = DocumentLoader()
