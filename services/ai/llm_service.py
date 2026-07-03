# services/ai/llm_service.py
import ollama
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self, model_id: str = None):
        self.model = model_id or settings.OLLAMA_LLM_MODEL
        self.client = ollama.Client(host=settings.OLLAMA_BASE_URL)

    def generate_response(self, system_prompt: str, user_prompt: str, history: list = None) -> dict:
        """
        Generates a response from the local LLM.
        Returns a dict with 'content', 'model', and 'tokens'.
        """
        messages = []
        
        # System prompt (contains context and rules)
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
            
        # Conversation history for memory
        if history:
            messages.extend(history)
            
        # Current user question
        messages.append({"role": "user", "content": user_prompt})

        try:
            logger.info(f"Sending request to {self.model}...")
            response = self.client.chat(model=self.model, messages=messages)
            
            return {
                "content": response["message"]["content"],
                "model_used": self.model,
                "tokens_used": response.get("eval_count", 0) + response.get("prompt_eval_count", 0)
            }
        except Exception as e:
            logger.error(f"LLM Generation failed: {str(e)}")
            raise Exception(f"Failed to get response from {self.model}. Is Ollama running? Error: {str(e)}")