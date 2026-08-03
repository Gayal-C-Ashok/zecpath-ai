import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from parsers.resume_extractor import extract_resume, clean_text, normalize_sections

class TestResumeExtractor(unittest.TestCase):

    def test_pdf_extraction(self):
        file_path = "data/raw_data/sample_resume.pdf"
        if os.path.exists(file_path):
            result = extract_resume(file_path)
            self.assertIn("cleaned_text", result)
            self.assertGreater(len(result["cleaned_text"]), 50)
            print(f"\n[PASS] PDF extracted | Cleaned length: {len(result['cleaned_text'])} chars")
        else:
            self.skipTest("Sample PDF not found")

    def test_clean_text(self):
        raw = "JOHN   DOE\n\n\nSoftware  Developer\n• Python • Java"
        cleaned = clean_text(raw)
        self.assertNotIn("  ", cleaned)
        print(f"\n[PASS] Text cleaned successfully")

    def test_normalize_sections(self):
        text = "WORK EXPERIENCE\nABC Company\nEDUCATION DETAILS\nB.Tech"
        result = normalize_sections(text)
        self.assertIn("EXPERIENCE", result)
        self.assertIn("EDUCATION", result)
        print(f"\n[PASS] Sections normalized successfully")

if __name__ == "__main__":
    unittest.main(verbosity=2)
