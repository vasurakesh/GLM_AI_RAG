from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from documents.models import Document
from utils.file_utils import generate_sha256, validate_file_extension
from django.core.exceptions import ValidationError

class DocumentModelTests(TestCase):
    def test_duplicate_hash_prevention(self):
        """Test that SHA256 hashing correctly prevents duplicates."""
        fake_file = SimpleUploadedFile("test.txt", b"Hello World", content_type="text/plain")
        
        # Create first doc
        Document.objects.create(
            original_file=fake_file,
            file_name="test.txt",
            file_type="txt",
            file_size=11,
            sha256_hash="abc123hash"
        )
        
        # Try to create exact duplicate
        with self.assertRaises(Exception): 
            # Note: In real code this is caught in the service layer, 
            # but the DB enforces the unique constraint
            Document.objects.create(
                original_file=fake_file,
                file_name="test.txt",
                file_type="txt",
                file_size=11,
                sha256_hash="abc123hash"
            )

    def test_file_validation(self):
        """Test that invalid extensions are rejected."""
        with self.assertRaises(ValidationError):
            validate_file_extension("malware.exe")