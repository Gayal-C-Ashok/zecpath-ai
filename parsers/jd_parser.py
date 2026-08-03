import re
import json
import os
from utils.logger import logger

def normalize_text(text: str) -> str:
    """
    Normalizes text by removing extra spaces and special characters.
    """
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.\,\-\:]', ' ', text)
    # Replace multiple spaces with a single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_role_name(text: str, filename: str = "") -> str:
    """
    Extracts the job title from the text or filename.
    """
    # Fallback to filename based parsing if first lines don't clearly state the title
    if filename:
        name = os.path.basename(filename).replace(".txt", "").replace("_", " ").title()
        return name
    
    # Try to find a line that looks like a title at the beginning
    lines = text.split('.')
    for line in lines[:3]:
        if "Engineer" in line or "Manager" in line or "Technician" in line:
            return line.strip()
    return "Unknown Role"

def extract_experience(text: str) -> int:
    """
    Extracts the minimum years of experience from text.
    """
    pattern = r'(\d+)\+?\s*(?:to\s*\d+\s*)?(?:years?|yrs?)(?:\s*of)?\s*(?:relevant)?\s*experience'
    matches = re.findall(pattern, text, re.IGNORECASE)
    if matches:
        # Take the minimum of the found numbers if multiple
        years = [int(m) for m in matches]
        return min(years)
    return 0

def extract_education(text: str) -> list:
    """
    Extracts education preferences (degrees) from text.
    """
    degrees = []
    text_lower = text.lower()
    if 'bachelor' in text_lower or 'b.e' in text_lower or 'b.tech' in text_lower or 'bs' in text_lower:
        degrees.append("Bachelor's Degree")
    if 'master' in text_lower or 'm.e' in text_lower or 'm.tech' in text_lower or 'ms' in text_lower:
        degrees.append("Master's Degree")
    if 'diploma' in text_lower:
        degrees.append("Diploma")
    if 'phd' in text_lower or 'ph.d' in text_lower:
        degrees.append("Ph.D")
        
    return degrees

def extract_skills_basic(text: str) -> list:
    """
    A basic regex/keyword-based skill extractor for the JD parser.
    The advanced version is in skill_extractor.py (Task 9).
    """
    keywords = ['python', 'java', 'c++', 'react', 'sql', 'maintenance', 'troubleshooting',
               'plc', 'scada', 'hvac', 'electrical', 'mechanical', 'pneumatics',
               'hydraulics', 'autocad', 'preventive maintenance', 'cmms']
    found_skills = []
    text_lower = text.lower()
    for kw in keywords:
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            found_skills.append(kw.title())
    return found_skills

def parse_jd(text: str, filename: str = "") -> dict:
    """
    Parses raw JD text and returns a structured JSON schema object.
    
    PDF Documentation Content (Task 6):
    The Job Description Parsing System normalizes raw text by removing extraneous whitespace
    and special characters. It extracts essential details such as the job role, education requirements,
    required skills, and minimum years of experience using regular expressions and keyword matching.
    
    This structured data is then serialized into a JSON format to easily integrate with the ATS
    and candidate scoring systems.
    """
    norm_text = normalize_text(text)
    
    role = extract_role_name(norm_text, filename)
    exp = extract_experience(norm_text)
    education = extract_education(norm_text)
    skills = extract_skills_basic(norm_text)
    
    return {
        "job_id": filename if filename else "unknown",
        "role_name": role,
        "minimum_years_experience": exp,
        "education_preferences": education,
        "required_skills": skills,
        "raw_text_length": len(norm_text)
    }

def process_all_jds(input_dir: str, output_dir: str):
    """
    Processes all .txt files in the input directory and saves JSON outputs.
    """
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Starting JD parsing from {input_dir}")
    
    count = 0
    for filename in os.listdir(input_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(input_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                parsed_data = parse_jd(text, filename)
                
                output_filename = filename.replace(".txt", "_parsed.json")
                output_path = os.path.join(output_dir, output_filename)
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(parsed_data, f, indent=4)
                
                count += 1
            except Exception as e:
                logger.error(f"Failed to parse {filename}: {e}")
                
    logger.info(f"Finished parsing {count} job descriptions. Outputs saved to {output_dir}")

if __name__ == "__main__":
    process_all_jds("data/raw_data", "data/processed_data/jd_outputs")
