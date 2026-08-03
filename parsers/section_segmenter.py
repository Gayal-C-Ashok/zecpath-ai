import re
import json
import os
from utils.logger import logger

def segment_text(text: str) -> dict:
    """
    Segments a Job Description or Resume into logical sections.
    
    PDF Documentation Content (Task 8):
    The Section Segmentation module uses a rule-based approach to divide unstructured text
    into meaningful blocks such as "Requirements", "Responsibilities", "Education", and "Skills".
    It relies on regular expressions to identify common section headers and extracts the text
    between them. This segmented structure is essential for targeted parsing in subsequent pipeline steps.
    """
    # Define common headers found in JDs and Resumes
    headers = [
        r'about the role',
        r'responsibilities',
        r'key responsibilities',
        r'requirements',
        r'qualifications',
        r'education',
        r'skills',
        r'experience',
        r'what we offer',
        r'benefits'
    ]
    
    # Create a regex pattern to match any of these headers at the start of a line
    header_pattern = re.compile(r'^(?P<header>' + '|'.join(headers) + r')\s*:?\s*$', re.IGNORECASE | re.MULTILINE)
    
    sections = {}
    current_section = "overview" # Default section for text before any header
    current_content = []
    
    lines = text.split('\n')
    for line in lines:
        match = header_pattern.match(line.strip())
        if match:
            # Save the previous section
            if current_content:
                sections[current_section] = '\n'.join(current_content).strip()
            # Start new section
            current_section = match.group('header').lower().replace(' ', '_')
            current_content = []
        else:
            if line.strip():
                current_content.append(line.strip())
                
    # Add the last section
    if current_content:
        sections[current_section] = '\n'.join(current_content).strip()
        
    return sections

def process_all_segments(input_dir: str, output_dir: str):
    """
    Processes all .txt files in the input directory and saves segmented JSON outputs.
    """
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Starting section segmentation from {input_dir}")
    
    count = 0
    for filename in os.listdir(input_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(input_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                segmented_data = segment_text(text)
                
                output_filename = filename.replace(".txt", "_segmented.json")
                output_path = os.path.join(output_dir, output_filename)
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump({"job_id": filename, "sections": segmented_data}, f, indent=4)
                
                count += 1
            except Exception as e:
                logger.error(f"Failed to segment {filename}: {e}")
                
    logger.info(f"Finished segmenting {count} job descriptions. Outputs saved to {output_dir}")

if __name__ == "__main__":
    process_all_segments("data/raw_data", "data/processed_data/segmented")
