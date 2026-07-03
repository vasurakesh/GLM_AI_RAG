# embeddings/models.py
from django.db import models
from core.models import BaseModel
from documents.models import Document
import uuid

class DocumentChunk(BaseModel):
    """Represents a semantic chunk of a document."""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    chunk_text = models.TextField()
    chunk_index = models.IntegerField(help_text="Order of the chunk in the document")
    page_number = models.IntegerField(null=True, blank=True)
    paragraph_number = models.IntegerField(null=True, blank=True)
    token_count = models.IntegerField(null=True, blank=True)
    
    # Links to the external Vector DB (FAISS/ChromaDB)
    vector_db_id = models.CharField(max_length=255, db_index=True, help_text="ID of the vector in FAISS or ChromaDB")
    embedding_model = models.CharField(max_length=100, default='nomic-embed-text')

    class Meta:
        ordering = ['document', 'chunk_index']
        constraints = [
            models.UniqueConstraint(fields=['document', 'chunk_index'], name='unique_chunk_per_document')
        ]

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document.file_name}"