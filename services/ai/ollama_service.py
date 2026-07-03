# services/ai/ollama_service.py
import ollama
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class OllamaEmbeddingService:
    def __init__(self):
        self.model = settings.OLLAMA_EMBEDDING_MODEL
        self.client = ollama.Client(host=settings.OLLAMA_BASE_URL)

    def get_embedding(self, text: str) -> list:
        """Generate a single embedding vector."""
        try:
            response = self.client.embeddings(model=self.model, prompt=text)
            return response['embedding']
        except Exception as e:
            logger.error(f"Ollama embedding failed: {str(e)}")
            raise Exception(f"Failed to connect to Ollama for embeddings. Is Ollama running? Error: {str(e)}")

    def get_embeddings_batch(self, texts: list) -> list:
        """Generate embeddings for a list of texts."""
        embeddings = []
        for i, text in enumerate(texts):
            logger.debug(f"Embedding chunk {i+1}/{len(texts)}")
            embeddings.append(self.get_embedding(text))
        return embeddings