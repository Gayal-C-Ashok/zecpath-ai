import pytest
from parsers.jd_parser import normalize_text, extract_experience, extract_education, extract_skills_basic
from parsers.section_segmenter import segment_text
from parsers.skill_extractor import extract_skills
from parsers.experience_parser import parse_experience_section

def test_normalize_text():
    raw = "This   is \n a test... with   special @# chars!"
    norm = normalize_text(raw)
    assert "This is a test... with special chars" in norm
    assert "@" not in norm
    assert "#" not in norm

def test_jd_extract_experience():
    text = "We are looking for someone with 5 to 7 years of relevant experience."
    assert extract_experience(text) == 5
    
    text2 = "Minimum 3+ yrs experience required."
    assert extract_experience(text2) == 3

def test_jd_extract_education():
    text = "Must have a B.Tech or Bachelor degree in engineering."
    edu = extract_education(text)
    assert "Bachelor's Degree" in edu

def test_jd_extract_skills_basic():
    text = "Experience with Python, SQL, and PLC programming."
    skills = extract_skills_basic(text)
    assert "Python" in skills
    assert "Sql" in skills
    assert "Plc" in skills

def test_segment_text():
    text = """Overview of the job.
    Requirements:
    - Skill 1
    - Skill 2
    Responsibilities:
    - Task 1
    """
    sections = segment_text(text)
    assert "overview" in sections
    assert "requirements" in sections
    assert "responsibilities" in sections
    assert "- Skill 1" in sections["requirements"]

def test_skill_extractor():
    text = "We need a developer who knows React.js, Python 3, and Amazon Web Services."
    skills = extract_skills(text)
    # The extractor should normalize them
    skill_names = [s["skill"] for s in skills]
    assert "React" in skill_names
    assert "Python" in skill_names
    assert "Aws" in skill_names

def test_experience_parser():
    text = "Looking for a Senior Maintenance Engineer with 10+ years experience in a plant."
    exp = parse_experience_section(text, "Maintenance Engineer")
    assert exp["minimum_years"] == 10
    assert any("Engineer" in r for r in exp["mentioned_roles"])
    assert exp["relevance_score"] > 0
