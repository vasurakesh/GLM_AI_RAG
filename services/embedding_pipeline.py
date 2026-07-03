# services/embedding_pipeline.py
import logging
from django.conf import settings
from documents.models import Document
from embeddings.models import DocumentChunk
from .chunking.strategies import RecursiveChunker
from .ai.ollama_service import OllamaEmbeddingService
from .vector_db.factory import get_vector_db_service

logger = logging.getLogger(__name__)

class EmbeddingPipeline:
    @staticmethod
    def process_document(doc_id: str):
        """Chunks a document, generates embeddings, and stores in Vector DB."""
        try:
            doc = Document.objects.get(id=doc_id)
            doc.status = Document.DocumentStatus.PROCESSING
            doc.save()

            # 1. Read extracted text
            file_path = doc.original_file.path
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()

            if not text.strip():
                doc.status = Document.DocumentStatus.FAILED
                doc.error_message = "No text extracted from document."
                doc.save()
                return

            # 2. Chunk Text (Using defaults: 1024 tokens, 150 overlap)
            chunker = RecursiveChunker(chunk_size_tokens=1024, overlap_tokens=150)
            chunks = chunker.split(text)
            
            if not chunks:
                doc.status = Document.DocumentStatus.FAILED
                doc.error_message = "Text too short to chunk."
                doc.save()
                return

            # 3. Generate Embeddings via Ollama
            ollama_svc = OllamaEmbeddingService()
            logger.info(f"Generating {len(chunks)} embeddings for {doc.file_name} via Ollama...")
            embeddings = ollama_svc.get_embeddings_batch(chunks)
            
            # 4. Store in Vector DB
            vector_db = get_vector_db_service()
            chunk_ids = [str(chunk.id) for chunk in DocumentChunk.objects.none()] # Placeholder
            
            # Prepare data
            db_chunks = []
            vector_ids = []
            vector_embeddings = []
            vector_metadatas = []

            for i, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
                # Create DB record
                chunk_obj = DocumentChunk(
                    document=doc,
                    chunk_text=chunk_text,
                    chunk_index=i,
                    token_count=len(chunk_text) // 4, # Approximate
                    embedding_model=settings.OLLAMA_EMBEDDING_MODEL
                )
                db_chunks.append(chunk_obj)
                
                # Prepare Vector DB data
                # We must save to DB first to get the UUID
                vector_embeddings.append(embedding)
                vector_metadatas.append({
                    "doc_id": str(doc.id),
                    "file_name": doc.file_name,
                    "chunk_index": i
                })

            # Bulk create chunks in SQLite to get IDs
            created_chunks = DocumentChunk.objects.bulk_create(db_chunks)
            vector_ids = [str(c.id) for c in created_chunks]

            # Add to Vector DB
            vector_db.add_vectors(ids=vector_ids, embeddings=vector_embeddings, metadatas=vector_metadatas)
            vector_db.save()

            # Update Vector DB IDs on Django models
            for chunk_obj, vid in zip(created_chunks, vector_ids):
                chunk_obj.vector_db_id = vid
            DocumentChunk.objects.bulk_update(created_chunks, ['vector_db_id'])

            # 5. Mark Complete
            doc.status = Document.DocumentStatus.COMPLETED
            doc.metadata['chunk_count'] = len(chunks)
            doc.save()
            logger.info(f"Successfully indexed {len(chunks)} chunks for {doc.file_name}")

        except Document.DoesNotExist:
            logger.error(f"Document {doc_id} not found.")
        except Exception as e:
            logger.error(f"Pipeline failed for {doc_id}: {str(e)}")
            try:
                doc = Document.objects.get(id=doc_id)
                doc.status = Document.DocumentStatus.FAILED
                doc.error_message = str(e)
                doc.save()
            except:
                pass