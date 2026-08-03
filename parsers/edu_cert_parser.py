import glob
import json
import os
import re
import shutil
import tempfile
from typing import Any, Dict, List
from utils.logger import logger


def parse_education_and_certs(text: str) -> dict[str, List[Dict[str, Any]]]:
    """Extract education, field, institution, graduation year and certifications from text."""
    result: Dict[str, List[Dict[str, Any]]] = {"education": [], "certifications": []}

    degree_map = {
        r"\bb\.?tech\b": "B.TECH",
        r"\bb\.?e\.?\b": "B.E",
        r"\bm\.?sc\b": "M.SC",
        r"\bb\.?sc\b": "B.SC",
        r"\bmasters?\b": "M.SC",
        r"\bm\.?b\.?a\b": "MBA",
        r"\bdiploma\b": "DIPLOMA",
        r"\bph\.?d\b": "PHD",
        r"\bbachelors?\b": "BACHELORS",
    }

    field_keywords = [
        "computer science",
        "mechanical",
        "electrical",
        "civil",
        "electronics",
        "instrumentation",
        "engineering",
    ]

    lines = text.split("\n")
    for line in lines:
        line_lower = line.lower().strip()
        if not line_lower:
            continue

        found_degree = None
        for pattern, normalized in degree_map.items():
            if re.search(pattern, line_lower):
                found_degree = normalized
                break

        if found_degree:
            field = "General"
            for keyword in field_keywords:
                if keyword in line_lower:
                    field = keyword.title()
                    break

            year_match = re.search(r"\b(19|20)\d{2}\b", line)
            year = int(year_match.group()) if year_match else None
            institution = "Unknown"
            for marker in ["university", "college", "institute", "school", "polytechnic", "academy"]:
                if marker in line_lower:
                    institution = line.strip().strip("*-• ")
                    break

            result["education"].append(
                {
                    "degree": found_degree,
                    "field": field,
                    "institution": institution,
                    "year": year,
                }
            )

        if re.search(r"\b(certified|certificate|professional|expert|six sigma|iso)\b", line_lower):
            cert_name = line.strip().strip("*-• ")
            if 5 < len(cert_name) < 80:
                category = "General"
                if any(keyword in line_lower for keyword in ["safety", "osha", "nebosh", "iso"]):
                    category = "Safety"
                elif any(keyword in line_lower for keyword in ["management", "agile", "pmp", "scrum", "six sigma"]):
                    category = "Management"
                elif any(keyword in line_lower for keyword in ["plc", "scada", "azure", "aws", "certified"]):
                    category = "Technical"

                result["certifications"].append({"name": cert_name, "category": category})

    seen_education = set()
    cleaned_education = []
    for item in result["education"]:
        key = (item.get("degree"), item.get("field"), item.get("institution"), item.get("year"))
        if key not in seen_education:
            seen_education.add(key)
            cleaned_education.append(item)

    seen_certs = set()
    cleaned_certs = []
    for item in result["certifications"]:
        key = (item.get("name"), item.get("category"))
        if key not in seen_certs:
            seen_certs.add(key)
            cleaned_certs.append(item)

    result["education"] = cleaned_education
    result["certifications"] = cleaned_certs
    return result


def process_all_edu(input_dir: str, output_dir: str) -> None:
    """Parse every JD text file and save structured education/certification JSON files."""
    logger.info("Starting education and cert parsing on all files in %s", input_dir)
    temp_dir = tempfile.mkdtemp()

    file_paths = sorted(glob.glob(os.path.join(input_dir, "*.txt")))
    for file_path in file_paths:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as handle:
            text = handle.read()

        parsed = parse_education_and_certs(text)
        base_name = os.path.basename(file_path).replace(".txt", "_educert.json")
        out_path = os.path.join(temp_dir, base_name)
        with open(out_path, "w", encoding="utf-8") as handle:
            json.dump(parsed, handle, indent=4)

    os.makedirs(output_dir, exist_ok=True)
    for item in os.listdir(temp_dir):
        shutil.move(os.path.join(temp_dir, item), os.path.join(output_dir, item))
    shutil.rmtree(temp_dir)
    logger.info("Finished education processing. Saved to %s", output_dir)


if __name__ == "__main__":
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    input_file = os.path.join(root_dir, "data", "raw_data", "maintenance_engineer.txt")
    output_file = os.path.join(root_dir, "data", "processed_data", "day11_sample.json")

    if os.path.exists(input_file):
        with open(input_file, "r", encoding="utf-8", errors="ignore") as handle:
            content = handle.read()
        result = parse_education_and_certs(content)
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)
        print(f"Day 11 sample generated at: {output_file}")
