# services/rag/rag_service.py
import time
import logging
from embeddings.models import DocumentChunk
from services.ai.ollama_service import OllamaEmbeddingService
from services.vector_db.factory import get_vector_db_service
from .context_builder import ContextBuilder

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.embedding_svc = OllamaEmbeddingService()
        self.vector_db = get_vector_db_service()
        self.context_builder = ContextBuilder()

    def retrieve(self, query: str) -> dict:
        """Handles Embedding generation and Vector Search."""
        timings = {}
        
        # 1. Generate Query Embedding
        start_time = time.time()
        query_vector = self.embedding_svc.get_embedding(query)
        timings['query_embedding_time_ms'] = int((time.time() - start_time) * 1000)

        # 2. Search Vector Database
        start_time = time.time()
        results = self.vector_db.search(query_vector, top_k=self.top_k)
        timings['vector_search_time_ms'] = int((time.time() - start_time) * 1000)

        # 3. Fetch actual chunk text from SQLite (Vector DB only holds IDs/Metadata)
        chunks_with_text = []
        for i, chunk_id in enumerate(results['ids']):
            try:
                chunk_obj = DocumentChunk.objects.get(vector_db_id=chunk_id)
                chunks_with_text.append({
                    "text": chunk_obj.chunk_text,
                    "metadata": {
                        "file_name": chunk_obj.document.file_name,
                        "chunk_id": str(chunk_obj.id),
                        "page_number": chunk_obj.page_number
                    },
                    "distance": results['distances'][i]
                })
            except DocumentChunk.DoesNotExist:
                logger.warning(f"Chunk {chunk_id} found in Vector DB but missing in SQLite.")
                
        return {"chunks": chunks_with_text, "timings": timings}

    def generate_answer(self, query: str, history: list = None) -> dict:
        """Full RAG pipeline: Retrieve -> Context -> LLM."""
        
        # Step 1: Retrieve
        retrieval_result = self.retrieve(query)
        chunks = retrieval_result['chunks']
        timings = retrieval_result['timings']

        if not chunks:
            return {
                "answer": "I could not find any relevant information in the knowledge base to answer your question.",
                "sources": {},
                "timings": timings,
                "model_used": None
            }

        # Step 2: Build Context
        start_time = time.time()
        system_prompt = self.context_builder.build_system_prompt(chunks, query)
        citation_map = self.context_builder.build_citation_map(chunks)
        timings['context_building_time_ms'] = int((time.time() - start_time) * 1000)

        # Step 3: Call LLM
        from services.ai.llm_service import LLMService
        llm = LLMService() # Uses default model from settings
        
        start_time = time.time()
        llm_response = llm.generate_response(
            system_prompt=system_prompt,
            user_prompt=query,
            history=history
        )
        timings['llm_generation_time_ms'] = int((time.time() - start_time) * 1000)

        return {
            "answer": llm_response['content'],
            "sources": citation_map,
            "timings": timings,
            "model_used": llm_response['model_used'],
            "tokens_used": llm_response['tokens_used']
        }