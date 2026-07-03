# services/vector_db/factory.py
from django.conf import settings
from .faiss_service import FAISSService
from .chroma_service import ChromaDBService

def get_vector_db_service():
    """Factory method to instantiate the configured Vector DB."""
    backend = settings.VECTOR_DB_BACKEND.lower()
    
    if backend == 'faiss':
        return FAISSService(index_path=settings.FAISS_INDEX_PATH)
    elif backend == 'chroma':
        return ChromaDBService(persist_dir=settings.CHROMA_PERSIST_DIR)
    else:
        raise ValueError(f"Unsupported Vector DB backend: {backend}")