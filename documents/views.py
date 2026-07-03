# documents/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.contrib import messages
import threading
import logging

from .forms import DocumentUploadForm
from services.document_parsers.processing_service import DocumentProcessingService
from services.embedding_pipeline import EmbeddingPipeline
from documents.models import Document

logger = logging.getLogger(__name__)

class DocumentUploadView(LoginRequiredMixin, View):
    def get(self, request):
        form = DocumentUploadForm()
        docs = Document.objects.filter(is_deleted=False).order_by('-created_at')[:20]
        return render(request, 'documents/upload.html', {'form': form, 'documents': docs})

    def post(self, request):
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            files = request.FILES.getlist('files')
            success_count = 0
            processed_docs = []

            for f in files:
                try:
                    if f.name.endswith('.zip'):
                        doc = DocumentProcessingService.process_zip_file(f, user=request.user)
                    else:
                        doc = DocumentProcessingService.process_uploaded_file(f, user=request.user)
                    processed_docs.append(doc.id)
                    success_count += 1
                except ValueError as e:
                    messages.error(request, str(e))
                except Exception as e:
                    messages.error(request, f"Error processing {f.name}: {str(e)}")

            # Trigger Embedding Pipeline in Background Thread
            if processed_docs:
                for doc_id in processed_docs:
                    thread = threading.Thread(target=EmbeddingPipeline.process_document, args=(doc_id,))
                    thread.daemon = True # Kills thread if server stops
                    thread.start()
                
                messages.success(request, f"Uploaded {success_count} files. Indexing is running in the background...")

        return redirect('document_upload')