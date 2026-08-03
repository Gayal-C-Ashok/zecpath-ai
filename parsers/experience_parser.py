import re
import json
import os
from utils.logger import logger

def parse_experience_section(text: str, role_title: str = "") -> dict:
    """
    Parses experience requirements and roles from JD text or Resume text.
    
    PDF Documentation Content (Task 10):
    The Experience Parsing & Relevance Engine extracts quantitative and qualitative experience
    metrics from text. It identifies total years of required experience using regular expressions
    and detects specific mentioned roles or job titles. The engine also includes a basic similarity
    scoring mechanism to evaluate how relevant a parsed role is compared to the target job title.
    This structured experience object is crucial for candidate matching and relevance scoring.
    """
    exp_data = {
        "minimum_years": 0,
        "mentioned_roles": [],
        "relevance_score": 0.0
    }
    
    text_lower = text.lower()
    
    # Extract minimum years of experience
    # Matches patterns like "5+ years", "minimum 3 years", "3-5 years"
    pattern = r'(\d+)\+?\s*(?:to\s*\d+\s*)?(?:years?|yrs?)(?:\s*of)?\s*(?:relevant)?\s*experience'
    matches = re.findall(pattern, text_lower)
    if matches:
        years = [int(m) for m in matches]
        exp_data["minimum_years"] = min(years)
        
    # Detect mentioned roles/titles in the text (simplified)
    # In a real resume this would look for dates and company names
    common_roles = [
        "engineer", "manager", "technician", "supervisor", "planner", 
        "coordinator", "specialist", "consultant", "head", "trainee"
    ]
    
    for role in common_roles:
        if role in text_lower:
            # Find context around the role
            idx = text_lower.find(role)
            # Take a few words before and after
            start = max(0, idx - 20)
            end = min(len(text_lower), idx + len(role) + 20)
            snippet = text[start:end].strip()
            # Basic cleanup
            snippet = re.sub(r'[^a-zA-Z\s]', '', snippet)
            if snippet and snippet not in exp_data["mentioned_roles"]:
                exp_data["mentioned_roles"].append(snippet.title())
                
    # Calculate a basic relevance score if a target role_title is provided
    if role_title:
        role_title_lower = role_title.lower()
        if any(role_word in text_lower for role_word in role_title_lower.split()):
            exp_data["relevance_score"] = 0.8
        elif exp_data["minimum_years"] > 0:
            exp_data["relevance_score"] = 0.5
        else:
            exp_data["relevance_score"] = 0.2
            
    return exp_data

def process_all_experience(input_dir: str, output_dir: str):
    """
    Processes all .txt files in the input directory and saves experience JSON outputs.
    """
    os.makedirs(output_dir, exist_ok=True)
    logger.info(f"Starting experience parsing from {input_dir}")
    
    count = 0
    for filename in os.listdir(input_dir):
        if filename.endswith(".txt"):
            filepath = os.path.join(input_dir, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                # We pass the filename as a proxy for the target role title
                role_proxy = filename.replace(".txt", "").replace("_", " ")
                exp_data = parse_experience_section(text, role_proxy)
                
                output_filename = filename.replace(".txt", "_experience.json")
                output_path = os.path.join(output_dir, output_filename)
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump({"job_id": filename, "experience_details": exp_data}, f, indent=4)
                
                count += 1
            except Exception as e:
                logger.error(f"Failed to parse experience for {filename}: {e}")
                
    logger.info(f"Finished experience parsing for {count} job descriptions. Outputs saved to {output_dir}")

if __name__ == "__main__":
    process_all_experience("data/raw_data", "data/processed_data/experience")
