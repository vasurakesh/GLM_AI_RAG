# utils/text_cleaner.py
import re
import unicodedata

def clean_extracted_text(text: str) -> str:
    """Normalizes and cleans raw text extracted from documents."""
    if not text:
        return ""
    
    # Normalize unicode (e.g., fancy quotes to standard quotes)
    text = unicodedata.normalize('NFKC', text)
    
    # Remove unwanted multiple spaces
    text = re.sub(r'[ \t]+', ' ', text)
    
    # Remove unwanted multiple newlines (keep max 2)
    text = re.sub(r'(\n\s*){3,}', '\n\n', text)
    
    # Strip leading/trailing whitespace per line
    lines = [line.strip() for line in text.splitlines()]
    return '\n'.join(lines).strip()