from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'file_type', 'status', 'sha256_hash', 'created_at')
    list_filter = ('status', 'file_type')
    search_fields = ('file_name', 'sha256_hash')
    readonly_fields = ('sha256_hash', 'created_at', 'updated_at')