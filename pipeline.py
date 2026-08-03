import os
import json
from datetime import datetime
from utils.logger import logger

# Import parsing modules
from parsers.jd_parser import parse_jd
from parsers.section_segmenter import segment_text
from parsers.skill_extractor import extract_skills
from parsers.experience_parser import parse_experience_section

def process_file(filepath: str, output_dir: str):
    """
    Processes a single JD file through the complete AI data pipeline.
    """
    filename = os.path.basename(filepath)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            raw_text = f.read()
            
        logger.info(f"Processing {filename}...")
        
        # 1. Parse basic JD info (Task 6)
        basic_info = parse_jd(raw_text, filename)
        
        # 2. Segment text (Task 8)
        sections = segment_text(raw_text)
        
        # 3. Extract skills (Task 9)
        skills_analysis = extract_skills(raw_text)
        
        # 4. Parse experience (Task 10)
        role_title = basic_info.get("role_name", "")
        experience_analysis = parse_experience_section(raw_text, role_title)
        
        # 5. Combine results (Task 7 schemas)
        combined_output = {
            "metadata": {
                "document_id": filename,
                "document_type": "JD",
                "processed_timestamp": datetime.utcnow().isoformat() + "Z",
                "parser_version": "1.0"
            },
            "basic_info": basic_info,
            "sections": sections,
            "skills_analysis": {
                "extracted_skills": skills_analysis
            },
            "experience_analysis": experience_analysis
        }
        
        output_filename = filename.replace(".txt", "_combined.json")
        output_path = os.path.join(output_dir, output_filename)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(combined_output, f, indent=4)
            
        logger.info(f"Successfully processed {filename} -> {output_filename}")
        return True
        
    except Exception as e:
        logger.error(f"Error processing {filename}: {e}")
        return False

def run_pipeline(input_dir: str, output_dir: str):
    """
    Orchestrates the processing of all raw text files.
    """
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Starting AI Data Pipeline on {input_dir}")
    
    success_count = 0
    total_count = 0
    
    for filename in os.listdir(input_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(input_dir, filename)
            total_count += 1
            if process_file(filepath, output_dir):
                success_count += 1
                
    logger.info(f"Pipeline finished! Processed {success_count}/{total_count} files successfully.")

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    INPUT_DIR = os.path.join(BASE_DIR, "data", "raw_data")
    OUTPUT_DIR = os.path.join(BASE_DIR, "data", "processed_data", "combined")
    run_pipeline(INPUT_DIR, OUTPUT_DIR)
