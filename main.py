from fastapi import FastAPI
from utils.logger import logger
import os
from parsers.resume_extractor import extract_resume, save_cleaned_text

app = FastAPI(title="Zecpath AI")

@app.get("/health")
def health_check():
    logger.info("Health endpoint called")
    return {"status": "ok"}


# Path to your resume
file_path = "data/raw_data/sample_resume.pdf"

print("=" * 50)
print("  ZECPATH - Resume Text Extraction Engine")
print("=" * 50)

# Run extraction
result = extract_resume(file_path)

# Show output
print(f"\nFile      : {result['file_name']}")
print(f"Raw Text  : {len(result['raw_text'])} characters")
print(f"Cleaned   : {len(result['cleaned_text'])} characters")
print(f"\n--- CLEANED RESUME TEXT ---\n")
print(result["cleaned_text"])

# Save to processed folder
output_path = f"data/processed_data/{result['file_name'].replace('.pdf', '_cleaned.txt')}"
save_cleaned_text(output_path, result)

print(f"\n--- SAVED TO ---")
print(f"{output_path}")
print("\n[SUCCESS] Extraction complete!")
