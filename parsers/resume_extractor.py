import os
import re
import logging
from pypdf import PdfReader
from docx import Document

# Setup logging
logging.basicConfig(
    filename='logs/extraction.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# -------------------------------
# File Readers
# -------------------------------

def extract_text_from_pdf(file_path):
    text = ""
    reader = PdfReader(file_path)
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def extract_text_from_docx(file_path):
    doc = Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])

# -------------------------------
# Cleaning & Normalization
# -------------------------------

def clean_text(text):
    if not text:
        return ""
    # Remove non-ASCII characters
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)
    # Remove extra spaces
    text = re.sub(r' +', ' ', text)
    # Remove extra blank lines
    text = re.sub(r'\n\s*\n', '\n\n', text)
    # Normalize bullet points
    text = re.sub(r'[•\-*■]', '-', text)
    # Remove page numbers
    text = re.sub(r'(?i)page\s*\d+\s*(of\s*\d+)?', '', text)
    return text.strip()

def normalize_sections(text):
    # Standardize common section headings
    headings = {
        "WORK EXPERIENCE"        : "EXPERIENCE",
        "PROFESSIONAL EXPERIENCE": "EXPERIENCE",
        "EDUCATION DETAILS"      : "EDUCATION",
        "EDUCATIONAL DETAILS"    : "EDUCATION",
        "SKILLS SET"             : "SKILLS",
        "SKILL SET"              : "SKILLS",
        "TECHNICAL SKILLS"       : "SKILLS",
        "CERTIFICATIONS"         : "CERTIFICATIONS",
        "PROJECTS"               : "PROJECTS",
    }
    lines = text.split('\n')
    normalized = []
    for line in lines:
        upper_line = line.strip().upper()
        if upper_line in headings:
            normalized.append(headings[upper_line])
        else:
            normalized.append(line)
    return '\n'.join(normalized)

# -------------------------------
# Save Output
# -------------------------------

def save_cleaned_text(output_path, data):
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(data["cleaned_text"])
    except OSError:
        import subprocess
        content = data["cleaned_text"]
        # Use PowerShell Set-Content fallback to write the file, avoiding bad fd exceptions
        try:
            subprocess.run(
                ["powershell", "-Command", f"Set-Content -Path '{output_path}' -Value @'\n{content}\n'@ -Encoding UTF8"],
                check=True,
                capture_output=True
            )
        except Exception as e:
            print(f"Warning: Could not save cleaned text even with fallback: {e}")

# -------------------------------
# Main Extraction Function
# -------------------------------

def extract_resume(file_path):
    logging.info(f"Starting extraction for: {file_path}")

    ext = file_path.split(".")[-1].lower()

    if ext == "pdf":
        raw_text = extract_text_from_pdf(file_path)
    elif ext == "docx":
        raw_text = extract_text_from_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    cleaned  = clean_text(raw_text)
    normalized = normalize_sections(cleaned)

    logging.info(f"File: {os.path.basename(file_path)} | Raw: {len(raw_text)} chars | Cleaned: {len(normalized)} chars")

    return {
        "file_name"   : os.path.basename(file_path),
        "raw_text"    : raw_text,
        "cleaned_text": normalized
    }
