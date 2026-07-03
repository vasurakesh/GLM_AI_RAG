# ai_agent/services/agent_service.py
import logging
from django.db import transaction
from chat.models import ChatMessage, Conversation
from ai_agent.models import AgentExecution
from services.rag.rag_service import RAGService

logger = logging.getLogger(__name__)

class AgentService:
    def __init__(self):
        self.rag_svc = RAGService(top_k=5)

    def process_user_message(self, conversation_id: str, user_text: str, user) -> dict:
        """Main entry point for the UI to send a message."""
        
        # 1. Get or create conversation
        conversation = Conversation.objects.get(id=conversation_id)
        
        # 2. Save User Message to DB
        user_msg = ChatMessage.objects.create(
            conversation=conversation,
            role=ChatMessage.MessageRole.USER,
            content=user_text,
            created_by=user
        )

        # 3. Get Chat History for context (last 5 messages for token optimization)
        history_msgs = ChatMessage.objects.filter(
            conversation=conversation
        ).order_by('-created_at')[:5:-1] # Gets messages before the current one
        
        history = []
        for msg in history_msgs:
            history.append({"role": msg.role, "content": msg.content})

        # 4. Execute RAG Pipeline
        try:
            rag_result = self.rag_svc.generate_answer(query=user_text, history=history)
            
            # 5. Save Assistant Message
            assistant_msg = ChatMessage.objects.create(
                conversation=conversation,
                role=ChatMessage.MessageRole.ASSISTANT,
                content=rag_result['answer'],
                model_used=rag_result['model_used'],
                tokens_used=rag_result.get('tokens_used'),
                sources=rag_result['sources'],
                created_by=user
            )

            # 6. Log Agent Execution metrics
            AgentExecution.objects.create(
                message=assistant_msg,
                query_embedding_time_ms=rag_result['timings'].get('query_embedding_time_ms'),
                vector_search_time_ms=rag_result['timings'].get('vector_search_time_ms'),
                context_building_time_ms=rag_result['timings'].get('context_building_time_ms'),
                llm_generation_time_ms=rag_result['timings'].get('llm_generation_time_ms'),
                retrieved_chunk_ids=[s["chunk_id"] for s in rag_result['sources'].values()],
                final_prompt_sent="Context injected..." # Avoid saving huge prompts to SQLite
            )

            return {
                "status": "success",
                "message_id": str(assistant_msg.id),
                "answer": assistant_msg.content,
                "sources": assistant_msg.sources,
                "timings": rag_result['timings']
            }

        except Exception as e:
            logger.error(f"Agent failed: {str(e)}")
            return {
                "status": "error",
                "answer": f"An error occurred while processing your request: {str(e)}"
            }