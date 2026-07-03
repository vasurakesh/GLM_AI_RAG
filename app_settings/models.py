# app_settings/models.py
from django.db import models
from core.models import BaseModel

class AIModel(BaseModel):
    """Registry of available Ollama models."""
    class ModelType(models.TextChoices):
        LLM = 'llm', 'Large Language Model'
        EMBEDDING = 'embedding', 'Embedding Model'
        REASONING = 'reasoning', 'Reasoning Model'
        CODE = 'code', 'Code Model'

    name = models.CharField(max_length=100, unique=True)
    model_id = models.CharField(max_length=100, help_text="Exact model ID in Ollama (e.g., qwen3:14b)")
    model_type = models.CharField(max_length=20, choices=ModelType.choices)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class SystemSetting(BaseModel):
    """Dynamic Key-Value settings for the platform."""
    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.TextField()
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.key}: {self.value[:50]}"