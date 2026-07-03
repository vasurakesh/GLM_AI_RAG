# ai_agent/models.py
from django.db import models
from core.models import BaseModel
from chat.models import ChatMessage
import uuid

class AgentExecution(BaseModel):
    """Logs the step-by-step execution of an AI Agent request."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.OneToOneField(ChatMessage, on_delete=models.CASCADE, related_name='agent_execution')
    
    query_embedding_time_ms = models.IntegerField(null=True, blank=True)
    vector_search_time_ms = models.IntegerField(null=True, blank=True)
    context_building_time_ms = models.IntegerField(null=True, blank=True)
    llm_generation_time_ms = models.IntegerField(null=True, blank=True)
    
    retrieved_chunk_ids = models.JSONField(default=list, blank=True)
    final_prompt_sent = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = "Agent Execution Log"
        verbose_name_plural = "Agent Execution Logs"

    def __str__(self):
        return f"Agent Run for Msg {self.message.id}"