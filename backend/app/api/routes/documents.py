from fastapi import APIRouter, UploadFile, File, HTTPException
from app.api.models import DocumentUploadResponse
from typing import List
import os
import shutil
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

UPLOAD_DIR = "./data/documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Upload and index documents into the vector store
    
    Supports PDF files for now. Documents are chunked, embedded,
    and stored for retrieval during research queries.
    """
    try:
        uploaded_paths = []
        
        # Save files to disk
        for file in files:
            # Validate file type
            if not file.filename.endswith('.pdf'):
                raise HTTPException(
                    status_code=400, 
                    detail=f"Unsupported file type: {file.filename}. Only PDF files are supported."
                )
            
            file_path = os.path.join(UPLOAD_DIR, file.filename)
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            uploaded_paths.append(file_path)
            logger.info(f"Saved file: {file.filename}")
        
        # Index documents
        from app.rag.indexer import rag_indexer
        chunks_created = await rag_indexer.index_documents(uploaded_paths)
        
        return DocumentUploadResponse(
            document_id=files[0].filename,
            filename=files[0].filename,
            status="indexed",
            chunks_created=chunks_created
        )
        
    except Exception as e:
        logger.error(f"Error uploading documents: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents():
    """List all uploaded documents"""
    try:
        files = os.listdir(UPLOAD_DIR) if os.path.exists(UPLOAD_DIR) else []
        return {
            "documents": files,
            "count": len(files)
        }
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/documents/{filename}")
async def delete_document(filename: str):
    """Delete a document from the system"""
    try:
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail=f"Document not found: {filename}")
        
        os.remove(file_path)
        logger.info(f"Deleted document: {filename}")
        
        return {"status": "deleted", "filename": filename}
        
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))
