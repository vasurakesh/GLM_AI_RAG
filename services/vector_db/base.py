# services/vector_db/base.py
from abc import ABC, abstractmethod

class VectorDBInterface(ABC):
    @abstractmethod
    def add_vectors(self, ids: list, embeddings: list, metadatas: list):
        pass

    @abstractmethod
    def search(self, query_vector: list, top_k: int = 5) -> dict:
        """Should return: {'ids': [], 'distances': [], 'metadatas': []}"""
        pass

    @abstractmethod
    def save(self):
        pass