from django.contrib import admin
from .models import AgentExecution

@admin.register(AgentExecution)
class AgentExecutionAdmin(admin.ModelAdmin):
    list_display = ('message', 'query_embedding_time_ms', 'vector_search_time_ms', 'llm_generation_time_ms')
    readonly_fields = ('final_prompt_sent', 'retrieved_chunk_ids')