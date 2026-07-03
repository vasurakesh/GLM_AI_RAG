# services/document_parsers/processing_service.py
import os
import zipfile
import logging
from django.db import transaction
from django.core.files.base import File
from documents.models import Document
from utils.file_utils import generate_sha256, validate_file_extension
from .parser_factory import extract_text
from utils.text_cleaner import clean_extracted_text

logger = logging.getLogger(__name__)

class DocumentProcessingService:
    @staticmethod
    def process_uploaded_file(uploaded_file, user=None) -> Document:
        """Main entry point for a single file."""
        file_name = uploaded_file.name
        ext = file_name.rsplit('.', 1)[-1].lower()
        
        # 1. Validate extension
        validate_file_extension(file_name)
        
        # 2. Hash for duplicates
        sha256_hash = generate_sha256(uploaded_file)
        if Document.all_objects.filter(sha256_hash=sha256_hash, is_deleted=False).exists():
            logger.warning(f"Duplicate file detected: {file_name}")
            raise ValueError("This document has already been uploaded.")
            
        # 3. Create DB Record (Status: PENDING)
        doc = Document.objects.create(
            original_file=uploaded_file,
            file_name=file_name,
            file_type=ext,
            file_size=uploaded_file.size,
            sha256_hash=sha256_hash,
            created_by=user,
            status=Document.DocumentStatus.PENDING
        )
        
        # 4. Process
        try:
            DocumentProcessingService._process_single_document(doc)
        except Exception as e:
            doc.status = Document.DocumentStatus.FAILED
            doc.error_message = str(e)
            doc.save()
            logger.error(f"Failed to process {file_name}: {str(e)}")
            
        return doc

    @staticmethod
    def _process_single_document(doc: Document):
        """Extracts text and updates the DB record."""
        doc.status = Document.DocumentStatus.PROCESSING
        doc.save()
        
        file_path = doc.original_file.path
        ext = doc.file_type
        
        # Extract raw text
        raw_text = extract_text(file_path, ext)
        
        # Clean text
        clean_text = clean_extracted_text(raw_text)
        
        # Save metadata (basic for now)
        doc.metadata['raw_text_length'] = len(clean_text)
        doc.metadata['extraction_method'] = 'ocr' if ext in ['png', 'jpg', 'jpeg', 'tiff'] else 'parser'
        
        doc.status = Document.DocumentStatus.COMPLETED
        doc.save()

    @staticmethod
    def process_zip_file(uploaded_file, user=None):
        """Handles ZIP extraction and recursive processing."""
        file_name = uploaded_file.name
        sha256_hash = generate_sha256(uploaded_file)
        
        # Create parent ZIP record
        zip_doc = Document.objects.create(
            original_file=uploaded_file,
            file_name=file_name,
            file_type='zip',
            file_size=uploaded_file.size,
            sha256_hash=sha256_hash,
            created_by=user,
            status=Document.DocumentStatus.PROCESSING
        )
        
        try:
            with zipfile.ZipFile(uploaded_file, 'r') as z:
                for extracted_file in z.namelist():
                    if extracted_file.endswith('/'): continue # Skip directories
                    
                    # Read file into memory
                    file_obj = z.read(extracted_file)
                    django_file = File(file_obj, name=os.path.basename(extracted_file))
                    
                    try:
                        with transaction.atomic():
                            DocumentProcessingService.process_uploaded_file(django_file, user)
                    except ValueError as e:
                        logger.warning(f"Skipped file in ZIP: {extracted_file} - {str(e)}")
                        
            zip_doc.status = Document.DocumentStatus.COMPLETED
            zip_doc.save()
            
        except Exception as e:
            zip_doc.status = Document.DocumentStatus.FAILED
            zip_doc.error_message = str(e)
            zip_doc.save()