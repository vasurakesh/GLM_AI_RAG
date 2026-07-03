# dashboard/views.py
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from documents.models import Document
from embeddings.models import DocumentChunk
from chat.models import Conversation
import ollama
from django.conf import settings

class DashboardView(LoginRequiredMixin, View):
    template_name = "dashboard/index.html"

    def get(self, request, *args, **kwargs):
        # 1. Get actual counts from SQLite
        doc_count = Document.objects.filter(is_deleted=False).count()
        chunk_count = DocumentChunk.objects.filter(is_deleted=False).count()
        conv_count = Conversation.objects.filter(is_deleted=False, user=request.user).count()

        # 2. Check Ollama Status dynamically
        ollama_status = "Offline"
        ollama_status_class = "danger" # red
        try:
            client = ollama.Client(host=settings.OLLAMA_BASE_URL)
            client.list() # Try to communicate
            ollama_status = "Online"
            ollama_status_class = "success" # green
        except Exception:
            pass

        # 3. Get recent chats for the dashboard
        recent_chats = Conversation.objects.filter(user=request.user, is_deleted=False).order_by('-updated_at')[:5]

        context = {
            'doc_count': doc_count,
            'chunk_count': chunk_count,
            'conv_count': conv_count,
            'ollama_status': ollama_status,
            'ollama_status_class': ollama_status_class,
            'recent_chats': recent_chats,
            # Pass settings so the dashboard can display them
            'ollama_llm': settings.OLLAMA_LLM_MODEL,
            'ollama_embed': settings.OLLAMA_EMBEDDING_MODEL,
            'vector_db': settings.VECTOR_DB_BACKEND.upper(),
        }
        return render(request, self.template_name, context)