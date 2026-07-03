# services/ocr_engine/tesseract_service.py
import pytesseract
from PIL import Image
from pdf2image import convert_from_path
from django.conf import settings
import os

# Set Tesseract path from .env
pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD

def ocr_image(image_path: str) -> str:
    """Runs OCR on a single image file."""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
        return text
    except Exception as e:
        raise Exception(f"OCR failed for image {image_path}: {str(e)}")

def ocr_pdf(pdf_path: str) -> str:
    """Converts PDF pages to images and runs OCR."""
    text = ""
    try:
        # Poppler must be in Windows PATH for this to work
        images = convert_from_path(pdf_path)
        for img in images:
            text += pytesseract.image_to_string(img) + "\n"
        return text
    except Exception as e:
        raise Exception(f"OCR failed for PDF {pdf_path}: {str(e)}. Is Poppler installed and in PATH?")