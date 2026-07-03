# documents/models.py
from django.db import models
from core.models import BaseModel
import uuid

class Document(BaseModel):
    """Represents an uploaded document in the knowledge base."""
    
    class DocumentStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        OCR_REQUIRED = 'ocr_required', 'OCR Required'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    original_file = models.FileField(upload_to='documents/%Y/%m/%d/')
    file_name = models.CharField(max_length=500)
    file_type = models.CharField(max_length=50)
    file_size = models.BigIntegerField(help_text="Size in bytes")
    sha256_hash = models.CharField(max_length=64, unique=True, db_index=True, help_text="Used for duplicate detection")
    status = models.CharField(max_length=20, choices=DocumentStatus.choices, default=DocumentStatus.PENDING, db_index=True)
    metadata = models.JSONField(default=dict, blank=True, help_text="Stores extracted metadata, page counts, etc.")
    error_message = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Document"
        verbose_name_plural = "Documents"

    def __str__(self):
        return self.file_name