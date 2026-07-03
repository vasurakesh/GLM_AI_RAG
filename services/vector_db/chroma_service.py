# services/vector_db/chroma_service.py
import chromadb
import os
from .base import VectorDBInterface

class ChromaDBService(VectorDBInterface):
    def __init__(self, persist_dir: str):
        self.persist_dir = persist_dir
        os.makedirs(persist_dir, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=persist_dir)
        # nomic-embed-text is 768 dimensions
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            metadata={"hnsw:space": "cosine"}
        )

    def add_vectors(self, ids: list, embeddings: list, metadatas: list):
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def search(self, query_vector: list, top_k: int = 5) -> dict:
        results = self.collection.query(
            query_embeddings=[query_vector],
            n_results=top_k
        )
        return {
            'ids': results['ids'][0],
            'distances': results['distances'][0],
            'metadatas': results['metadatas'][0]
        }

    def save(self):
        # ChromaDB auto-saves with PersistentClient
        pass