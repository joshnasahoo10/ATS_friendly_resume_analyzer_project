import re
import pdfminer.high_level
import docx

# A minimal list of stop words; expand as needed.
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he", "in", "is",
    "it", "its", "of", "on", "that", "the", "to", "was", "were", "will", "with"
}

SECTION_HEADERS = [
    "summary", "objective", "experience", "work experience", "education", "skills", "projects", "certifications",
    "achievements", "awards", "publications", "interests", "languages"
]

SOFT_SKILLS = [
    "communication", "teamwork", "leadership", "problem solving", "adaptability", "creativity", "organization",
    "collaboration", "time management", "critical thinking", "work ethic", "attention to detail", "decision making"
]

def extract_text(file_path):

    text = ""

    if file_path.endswith(".pdf"):
        text = pdfminer.high_level.extract_text(file_path)

    elif file_path.endswith(".docx"):
        doc = docx.Document(file_path)

        for para in doc.paragraphs:
            text += para.text

    return text


def _tokenize(text):
    # Basic word extraction
    words = re.findall(r"\b[a-zA-Z]{2,}\b", text.lower())
    return [w for w in words if w not in STOP_WORDS]


def extract_keywords(job_description, resume_text, top_n=20):
    """Return a list of common words between job description and resume."""
    jd_tokens = set(_tokenize(job_description or ""))
    resume_tokens = set(_tokenize(resume_text or ""))

    common = sorted(jd_tokens.intersection(resume_tokens))
    return common[:top_n]


def extract_sections(text):
    """Return a list of detected section headers in the resume text."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    detected = []

    for line in lines:
        lowered = line.lower()
        for header in SECTION_HEADERS:
            if lowered.startswith(header):
                if header not in detected:
                    detected.append(header.title())
                break

    return detected


def extract_skills(text):
    """Attempt to extract a skill list from a 'Skills' section."""

    lines = [line.strip() for line in text.splitlines()]
    skills = []
    capture = False

    for line in lines:
        lower = line.lower()

        # Start capturing once we hit a skills header
        if any(lower.startswith(h) for h in ["skills", "technical skills", "skill set"]):
            capture = True
            continue

        if capture:
            # Stop capturing on a new section header
            if any(lower.startswith(h) for h in SECTION_HEADERS):
                break

            # Look for comma-separated skill lists or bullet points
            if "," in line:
                skills.extend([s.strip() for s in line.split(",") if s.strip()])
            elif line.startswith("-") or line.startswith("*"):
                skills.append(line.lstrip("-* ").strip())
            else:
                # If the line contains multiple words, consider it a skill phrase
                if len(line.split()) <= 5:
                    skills.append(line)

    # Deduplicate while preserving order
    seen = set()
    unique_skills = []
    for skill in skills:
        low = skill.lower()
        if low and low not in seen:
            seen.add(low)
            unique_skills.append(skill)

    return unique_skills


def compute_scores(job_description, resume_text):
    """Compute simple ATS-style scores from resume + job description."""

    keywords = extract_keywords(job_description, resume_text)
    sections = extract_sections(resume_text)
    skills = extract_skills(resume_text)

    resume_lower = resume_text.lower() if resume_text else ""
    soft_matches = [s for s in SOFT_SKILLS if s in resume_lower]

    keyword_score = min(100, len(keywords) * 8)
    skill_score = min(100, len(skills) * 10)
    section_score = min(100, len(sections) * 15)
    soft_score = min(100, len(soft_matches) * 20)

    # Ensure no zero scores unless text is empty
    if resume_text and not keyword_score:
        keyword_score = 5
    if resume_text and not skill_score:
        skill_score = 5
    if resume_text and not section_score:
        section_score = 5
    if resume_text and not soft_score:
        soft_score = 5

    final_score = round((keyword_score + skill_score + section_score + soft_score) / 4, 1)

    tips = []
    if not sections:
        tips.append("Add clear section headings (e.g., Experience, Skills, Education).")
    if not skills:
        tips.append("Include a dedicated Skills section with tools/technologies.")
    if not keywords:
        tips.append("Add keywords from the job description to improve ATS match.")
    if len(soft_matches) < 2:
        tips.append("Highlight soft skills (communication, teamwork, leadership) in your summary.")

    return {
        "keyword_score": keyword_score,
        "skill_score": skill_score,
        "section_score": section_score,
        "soft_score": soft_score,
        "final_score": final_score,
        "keywords": keywords,
        "skills": skills,
        "soft_skills": soft_matches,
        "sections": sections,
        "tips": tips,
    }
