# services/document_parsers/parser_factory.py
import pdfplumber
import docx
import openpyxl
import xlrd
import pptx
import csv
import bs4
import striprtf
from services.ocr_engine.tesseract_service import ocr_image, ocr_pdf
from utils.text_cleaner import clean_extracted_text
import os

def parse_txt(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        return f.read()

def parse_csv_xlsx(file_path: str, ext: str) -> str:
    text = ""
    if ext in ['xlsx']:
        wb = openpyxl.load_workbook(file_path, read_only=True)
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                text += " ".join([str(cell) for cell in row if cell is not None]) + "\n"
    elif ext in ['xls']:
        wb = xlrd.open_workbook(file_path)
        for sheet in wb.sheets():
            for row in sheet.get_rows():
                text += " ".join([str(cell.value) for cell in row]) + "\n"
    elif ext == 'csv':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            for row in reader:
                text += " ".join(row) + "\n"
    return text

def parse_docx(file_path: str) -> str:
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs if para.text])

def parse_pptx(file_path: str) -> str:
    prs = pptx.Presentation(file_path)
    text = ""
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text += shape.text + "\n"
    return text

def parse_html(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        soup = bs4.BeautifulSoup(f, 'html.parser')
        return soup.get_text(separator='\n')

def parse_rtf(file_path: str) -> str:
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        rtf_text = f.read()
    return striprtf.striprtf(rtf_text)

def parse_pdf(file_path: str) -> str:
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    
    # Fallback to OCR if text is empty (scanned PDF)
    if not text.strip():
        text = ocr_pdf(file_path)
        
    return text

def parse_image(file_path: str) -> str:
    return ocr_image(file_path)

# Factory Router
def extract_text(file_path: str, ext: str) -> str:
    """Routes the file to the correct parser."""
    ext = ext.lower()
    if ext == 'txt': return parse_txt(file_path)
    if ext in ['csv', 'xlsx', 'xls']: return parse_csv_xlsx(file_path, ext)
    if ext in ['docx', 'doc']: return parse_docx(file_path)
    if ext == 'pptx': return parse_pptx(file_path)
    if ext == 'html': return parse_html(file_path)
    if ext == 'rtf': return parse_rtf(file_path)
    if ext == 'pdf': return parse_pdf(file_path)
    if ext in ['png', 'jpg', 'jpeg', 'tiff']: return parse_image(file_path)
    
    raise ValueError(f"No parser implemented for extension: .{ext}")