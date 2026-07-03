# services/vector_db/faiss_service.py
import faiss
import numpy as np
import os
from .base import VectorDBInterface

class FAISSService(VectorDBInterface):
    def __init__(self, index_path: str):
        self.index_path = str(index_path)
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        
        self.id_map = [] 
        self.metadata_map = [] 
        
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            self._rebuild_maps_from_db()
        else:
            self.index = faiss.IndexFlatL2(768)

    def _rebuild_maps_from_db(self):
        from embeddings.models import DocumentChunk
        chunks = DocumentChunk.objects.filter(vector_db_id__isnull=False).order_by('vector_db_id')
        
        for chunk in chunks:
            try:
                idx = int(chunk.vector_db_id)
                # Ensure list is long enough to hold the index
                while len(self.id_map) <= idx:
                    self.id_map.append(None)
                    self.metadata_map.append(None)
                
                self.id_map[idx] = str(chunk.id)
                self.metadata_map[idx] = {
                    "doc_id": str(chunk.document.id),
                    "file_name": chunk.document.file_name,
                    "chunk_index": chunk.chunk_index
                }
            except ValueError:
                pass # Ignore if vector_db_id isn't an integer

    def add_vectors(self, ids: list, embeddings: list, metadatas: list):
        vectors = np.array(embeddings).astype('float32')
        faiss.normalize_L2(vectors)
        self.index.add(vectors)
        
        self.id_map.extend(ids)
        self.metadata_map.extend(metadatas)

    def search(self, query_vector: list, top_k: int = 5) -> dict:
        query = np.array([query_vector]).astype('float32')
        faiss.normalize_L2(query)
        
        distances, indices = self.index.search(query, top_k)
        
        result_ids = []
        result_distances = []
        result_metadatas = []
        
        for dist, idx in zip(distances[0], indices[0]):
            # Safely extract results
            if 0 <= idx < len(self.id_map) and self.id_map[idx] is not None:
                result_ids.append(self.id_map[idx])
                result_distances.append(float(dist))
                result_metadatas.append(self.metadata_map[idx])
                
        return {
            'ids': result_ids,
            'distances': result_distances,
            'metadatas': result_metadatas
        }

    def save(self):
        faiss.write_index(self.index, self.index_path)