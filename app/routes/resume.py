import io
import math
import re
from collections import Counter

import numpy as np
import pdfplumber
from fastapi import APIRouter, File, Form, UploadFile

router = APIRouter()


def _tfidf_cosine(text_a: str, text_b: str) -> float:
    """Lightweight TF-IDF cosine similarity that runs in <5ms with <2MB RAM."""
    tok_a = re.findall(r"[a-z0-9\+\#\.]{2,}", text_a.lower())
    tok_b = re.findall(r"[a-z0-9\+\#\.]{2,}", text_b.lower())
    if not tok_a or not tok_b:
        return 0.0
    vocab = sorted(set(tok_a) | set(tok_b))
    ca, cb = Counter(tok_a), Counter(tok_b)
    va = np.array([ca[w] * (1.0 + math.log(2.0 / ((w in ca) + (w in cb)))) for w in vocab], dtype=np.float64)
    vb = np.array([cb[w] * (1.0 + math.log(2.0 / ((w in ca) + (w in cb)))) for w in vocab], dtype=np.float64)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    return float(np.dot(va, vb) / denom) if denom > 0.0 else 0.0

# =========================================================
# 🔹 EXTRACT TEXT
# =========================================================

def extract_text(contents):

    text = ""

    try:

        with pdfplumber.open(io.BytesIO(contents)) as pdf:

            for page in pdf.pages:

                extracted = page.extract_text()

                if extracted:
                    text += extracted + "\n"

    except Exception as e:

        print("PDF ERROR:", e)

    return text


# =========================================================
# 🔹 CLEAN TEXT
# =========================================================

def clean_text(text):

    text = text.lower()

    text = re.sub(
        r'[^a-zA-Z0-9\s\.\+\#]',
        ' ',
        text
    )

    text = re.sub(r'\s+', ' ', text)

    return text.strip()


# =========================================================
# 🔹 SKILL DATABASE
# =========================================================

SKILLS_DB = [

    # Languages
    "python",
    "java",
    "c++",
    "c",
    "javascript",
    "typescript",

    # Frontend
    "react",
    "next.js",
    "html",
    "css",
    "tailwind",
    "bootstrap",

    # Backend
    "node",
    "node.js",
    "express",
    "fastapi",
    "django",
    "flask",

    # Database
    "sql",
    "mysql",
    "postgresql",
    "mongodb",

    # Cloud / DevOps
    "docker",
    "kubernetes",
    "aws",
    "firebase",
    "vercel",

    # AI / ML
    "machine learning",
    "deep learning",
    "nlp",
    "tensorflow",
    "pytorch",
    "opencv",

    # Data
    "numpy",
    "pandas",
    "data analysis",

    # Tools
    "git",
    "github",
    "rest api",
    "api",
    "postman"
]

# =========================================================
# 🔹 EXTRACT SKILLS
# =========================================================

def extract_skills(text):

    text = clean_text(text)

    found = set()

    for skill in SKILLS_DB:

        pattern = r'\b' + re.escape(skill) + r'\b'

        if re.search(pattern, text):

            found.add(skill)

    return list(found)


# =========================================================
# 🔹 SEMANTIC SCORE
# =========================================================

def semantic_score(
    resume_text,
    jd_text
):
    score = _tfidf_cosine(resume_text, jd_text)
    scaled_score = min(max((score * 100.0) + 20.0, 10.0), 99.0)
    return round(scaled_score, 2)


# =========================================================
# 🔹 ATS SCORE
# =========================================================

def calculate_ats_score(
    resume_text,
    skills
):

    score = 35

    text = resume_text.lower()

    # Skills
    score += min(len(skills) * 2, 25)

    # Projects
    if "project" in text:
        score += 10

    # Experience
    if (
        "experience" in text or
        "internship" in text
    ):
        score += 10

    # GitHub
    if "github" in text:
        score += 5

    # Numbers / achievements
    if any(char.isdigit() for char in text):
        score += 5

    # Contact
    if "@" in text:
        score += 5

    # Resume Length
    words = len(text.split())

    if words > 250:
        score += 5

    return min(score, 100)


# =========================================================
# 🔹 ROLE SUGGESTION
# =========================================================

ROLE_DB = {

    "Backend Developer":
        "python fastapi flask django backend api sql",

    "Frontend Developer":
        "react javascript html css frontend ui",

    "Full Stack Developer":
        "react node javascript backend frontend mongodb",

    "Machine Learning Engineer":
        "machine learning tensorflow pytorch ai deep learning",

    "Data Scientist":
        "pandas numpy machine learning data analysis",

    "DevOps Engineer":
        "docker kubernetes aws ci cd deployment",

    "Cloud Engineer":
        "aws docker kubernetes cloud infrastructure"
}


def suggest_roles(resume_text):

    scores = {}

    for role, desc in ROLE_DB.items():

        score = semantic_score(
            resume_text,
            desc
        )

        scores[role] = score

    sorted_roles = sorted(
        scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    return sorted_roles[:3]


# =========================================================
# 🔥 ANALYZE RESUME API
# =========================================================

@router.post("/analyze")

def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...)
):

    contents = file.file.read()

    resume_text = extract_text(contents)

    resume_text = clean_text(resume_text)

    if not resume_text.strip():

        return {
            "error": "Could not extract text"
        }

    # =====================================================
    # SKILLS
    # =====================================================

    resume_skills = extract_skills(
        resume_text
    )

    jd_skills = extract_skills(
        job_description
    )

    matched = list(
        set(resume_skills) &
        set(jd_skills)
    )

    missing = list(
        set(jd_skills) -
        set(resume_skills)
    )

    # =====================================================
    # SKILL SCORE
    # =====================================================

    if len(jd_skills) > 0:

        skill_score = (
            len(matched) / len(jd_skills)
        ) * 100

    else:

        skill_score = 60

    # =====================================================
    # AI SCORE
    # =====================================================

    ai_score = semantic_score(
        resume_text,
        job_description
    )

    # =====================================================
    # FINAL JD SCORE
    # =====================================================

    final_score = round(

        (skill_score * 0.65) +
        (ai_score * 0.35),

        2
    )

    # Make realistic minimum
    if final_score < 35:
        final_score += 20

    final_score = min(final_score, 100)

    # =====================================================
    # ATS SCORE
    # =====================================================

    ats_score = calculate_ats_score(
        resume_text,
        resume_skills
    )

    # =====================================================
    # ROLE SUGGESTIONS
    # =====================================================

    roles = suggest_roles(
        resume_text
    )

    # =====================================================
    # RESPONSE
    # =====================================================

    return {

        "jd_match_score": final_score,

        "ats_score": ats_score,

        "matched_skills": matched,

        "missing_skills": missing,

        "resume_skills": resume_skills,

        "suggested_roles": roles
    }