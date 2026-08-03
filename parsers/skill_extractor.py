import spacy
import json
import os
from collections import defaultdict
from utils.logger import logger

# Try loading the spacy model. If it fails, fallback to simple matching.
try:
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except OSError:
    SPACY_AVAILABLE = False
    logger.warning("spacy en_core_web_sm model not found. Run 'python -m spacy download en_core_web_sm' to enable NLP features. Falling back to basic matching.")

# Master dictionary of skills with their synonyms/variations mapped to a normalized form
MASTER_SKILLS = {
    "python": ["python", "python3", "python 3"],
    "react": ["react", "react.js", "reactjs"],
    "javascript": ["javascript", "js", "es6"],
    "sql": ["sql", "mysql", "postgresql", "pl/sql"],
    "java": ["java", "j2ee"],
    "c++": ["c++", "cpp"],
    "aws": ["aws", "amazon web services"],
    "plc": ["plc", "programmable logic controller", "plc programming"],
    "scada": ["scada", "supervisory control and data acquisition"],
    "hvac": ["hvac", "heating, ventilation, and air conditioning"],
    "autocad": ["autocad", "cad", "computer-aided design"],
    "solidworks": ["solidworks", "3d cad"],
    "preventive maintenance": ["preventive maintenance", "pm", "planned maintenance"],
    "predictive maintenance": ["predictive maintenance", "condition monitoring"],
    "troubleshooting": ["troubleshooting", "fault finding", "diagnostics"],
    "cmms": ["cmms", "computerized maintenance management system", "sap pm", "maximo"],
    "pneumatics": ["pneumatics", "pneumatic systems"],
    "hydraulics": ["hydraulics", "hydraulic systems"],
    "electrical wiring": ["electrical wiring", "wiring", "electrical systems"],
    "robotics": ["robotics", "industrial robots", "fanuc", "kuka"],
    "iot": ["iot", "internet of things", "industrial iot", "iiot"],
    "data analysis": ["data analysis", "analytics", "data analytics"],
    "project management": ["project management", "pmp", "agile", "scrum"],
    "communication": ["communication", "verbal communication", "written communication", "interpersonal skills"]
}

# Reverse mapping for faster lookup: synonym -> normalized_skill
SYNONYM_MAP = {}
for norm_skill, synonyms in MASTER_SKILLS.items():
    for syn in synonyms:
        SYNONYM_MAP[syn.lower()] = norm_skill

def extract_skills(text: str) -> list:
    """
    Extracts skills using NLP noun chunks and dictionary matching.
    
    PDF Documentation Content (Task 9):
    The Skill Extraction Engine employs NLP techniques (using spaCy) to identify meaningful
    noun chunks from the text. It matches these chunks against a comprehensive master skill dictionary
    tailored for Maintenance Engineering. The engine resolves synonyms and variations (e.g.,
    "React.js" to "react") and assigns confidence scores. Exact dictionary matches receive a 
    high confidence score, while partial matches receive a lower score, resulting in a deduplicated
    and normalized list of skills.
    """
    found_skills = defaultdict(float)
    text_lower = text.lower()
    
    # 1. Dictionary direct matching (exact and partial)
    for synonym, normalized_skill in SYNONYM_MAP.items():
        if synonym in text_lower:
            # Exact match (boundary checked)
            import re
            if re.search(r'\b' + re.escape(synonym) + r'\b', text_lower):
                found_skills[normalized_skill] = max(found_skills[normalized_skill], 1.0) # High confidence
            else:
                found_skills[normalized_skill] = max(found_skills[normalized_skill], 0.7) # Partial confidence
                
    # 2. NLP Noun Chunk matching
    if SPACY_AVAILABLE:
        doc = nlp(text)
        for chunk in doc.noun_chunks:
            chunk_text = chunk.text.lower().strip()
            # If the chunk matches any synonym in our dictionary
            if chunk_text in SYNONYM_MAP:
                norm_skill = SYNONYM_MAP[chunk_text]
                found_skills[norm_skill] = 1.0
            else:
                # Check for partial matches within the chunk
                for synonym, norm_skill in SYNONYM_MAP.items():
                    if synonym in chunk_text:
                        found_skills[norm_skill] = max(found_skills[norm_skill], 0.8)

    # Format output
    result = []
    for skill, confidence in found_skills.items():
        result.append({
            "skill": skill.title(),
            "confidence": round(confidence, 2)
        })
        
    # Sort by confidence descending
    result = sorted(result, key=lambda x: x["confidence"], reverse=True)
    return result

def process_all_skills(input_dir: str, output_dir: str):
    """
    Processes all .txt files in the input directory and saves skill JSON outputs.
    """
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Starting skill extraction from {input_dir}")
    
    count = 0
    for filename in os.listdir(input_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(input_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                skills_data = extract_skills(text)
                
                output_filename = filename.replace(".txt", "_skills.json")
                output_path = os.path.join(output_dir, output_filename)
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump({"job_id": filename, "extracted_skills": skills_data}, f, indent=4)
                
                count += 1
            except Exception as e:
                logger.error(f"Failed to extract skills for {filename}: {e}")
                
    logger.info(f"Finished skill extraction for {count} job descriptions. Outputs saved to {output_dir}")

if __name__ == "__main__":
    process_all_skills("data/raw_data", "data/processed_data/skills")
