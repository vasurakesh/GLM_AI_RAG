from django.contrib import admin
from .models import DocumentChunk

@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    list_display = ('document', 'chunk_index', 'page_number', 'embedding_model', 'token_count')
    list_filter = ('embedding_model',)
    search_fields = ('document__file_name',)