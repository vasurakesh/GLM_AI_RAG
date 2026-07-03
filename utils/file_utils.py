# utils/file_utils.py
import hashlib
from django.core.exceptions import ValidationError

def generate_sha256(file_obj) -> str:
    """Generates a SHA256 hash for a file to prevent duplicates."""
    hasher = hashlib.sha256()
    for chunk in file_obj.chunks():
        hasher.update(chunk)
    return hasher.hexdigest()

ALLOWED_EXTENSIONS = [
    'pdf', 'docx', 'doc', 'xlsx', 'xls', 'csv', 
    'txt', 'html', 'rtf', 'pptx', 'zip', 
    'png', 'jpg', 'jpeg', 'tiff'
]

def validate_file_extension(file_name: str):
    """Validates if the file type is allowed."""
    ext = file_name.rsplit('.', 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(f"Unsupported file type: .{ext}")