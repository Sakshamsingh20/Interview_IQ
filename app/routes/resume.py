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

_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "are", "was", "were", "will",
    "have", "has", "had", "you", "your", "our", "their", "about", "into", "using",
    "work", "working", "team", "role", "job", "looking", "candidate", "should", "must",
    "ability", "strong", "good", "knowledge", "experience", "skills", "required",
    "preferred", "years", "year", "degree", "bachelor", "master", "etc", "such",
}

_ACTION_VERBS = {
    "architected", "automated", "built", "created", "delivered", "deployed", "designed",
    "developed", "engineered", "enhanced", "executed", "implemented", "improved",
    "increased", "integrated", "launched", "led", "managed", "migrated", "optimized",
    "reduced", "refactored", "scaled", "spearheaded", "streamlined", "tested",
}


def _extract_jd_terms(jd_text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9\+\#\.]{2,}", jd_text.lower())
    seen = []
    for tok in tokens:
        if tok not in _STOPWORDS and not tok.isdigit() and tok not in seen:
            seen.append(tok)
    return seen[:40]


def compute_ats_breakdown(
    resume_text: str,
    job_description: str,
    resume_skills: list[str],
    jd_skills: list[str],
) -> dict:
    """Compute a dynamic, multi-factor ATS score (0-100) from real resume & JD signals."""
    text_lower = resume_text.lower()
    resume_tokens = set(re.findall(r"[a-z0-9\+\#\.]{2,}", text_lower))

    # 1. JD Keyword Alignment (35 pts)
    jd_terms = list(set(jd_skills) | set(_extract_jd_terms(job_description)))
    if jd_terms:
        hits = [t for t in jd_terms if t in resume_tokens or t in text_lower]
        kw_ratio = len(hits) / len(jd_terms)
    else:
        kw_ratio = min(len(resume_skills) / 10.0, 1.0)
    kw_pts = round(kw_ratio * 35.0, 1)

    # 2. Quantified Impact & Metrics (20 pts)
    metrics_matches = re.findall(
        r"\b\d+(?:\.\d+)?\s*(?:%|x|\+|k|m|b|ms|sec|s|hrs|days|crore|lakh|inr|\$)",
        text_lower,
    )
    impact_count = len(metrics_matches)
    impact_pts = round(min(impact_count / 6.0, 1.0) * 20.0, 1)

    # 3. Action Verb Density (15 pts)
    found_verbs = [v for v in _ACTION_VERBS if re.search(rf"\b{v}\b", text_lower)]
    verb_count = len(found_verbs)
    verb_pts = round(min(verb_count / 8.0, 1.0) * 15.0, 1)

    # 4. Section & Contact Completeness (15 pts)
    checks = {
        "email": bool(re.search(r"[\w\.-]+@[\w\.-]+\.\w+", text_lower)),
        "links": ("github" in text_lower or "linkedin" in text_lower or "portfolio" in text_lower),
        "experience": ("experience" in text_lower or "internship" in text_lower),
        "projects": ("project" in text_lower),
        "education": ("education" in text_lower or "b.tech" in text_lower or "university" in text_lower or "vit" in text_lower),
        "skills": ("skill" in text_lower or len(resume_skills) >= 3),
    }
    section_pts = round((sum(checks.values()) / len(checks)) * 15.0, 1)

    # 5. Word Count & Readability Hygiene (15 pts)
    words = len(text_lower.split())
    if 280 <= words <= 850:
        readability_pts = 15.0
    elif words < 280:
        readability_pts = round((words / 280.0) * 15.0, 1)
    else:
        readability_pts = round(max(15.0 - ((words - 850) / 100.0), 6.0), 1)

    total_ats = round(min(kw_pts + impact_pts + verb_pts + section_pts + readability_pts, 100.0), 1)

    suggestions = []
    if kw_ratio < 0.55 and jd_terms:
        suggestions.append("Incorporate more exact keywords from the Job Description.")
    if impact_count < 3:
        suggestions.append("Add quantified metrics (e.g., 'reduced latency by 35%', 'scaled to 10k+ users').")
    if verb_count < 5:
        suggestions.append("Start bullet points with strong engineering action verbs (Architected, Optimized, Deployed).")
    if not checks["links"]:
        suggestions.append("Include clickable GitHub / LinkedIn profile links.")
    if words < 250:
        suggestions.append("Expand project and experience descriptions (aim for 300–750 words).")

    return {
        "ats_score": total_ats,
        "breakdown": {
            "keyword_alignment": {"score": kw_pts, "max": 35},
            "quantified_impact": {"score": impact_pts, "max": 20, "count": impact_count},
            "action_verbs": {"score": verb_pts, "max": 15, "count": verb_count},
            "section_completeness": {"score": section_pts, "max": 15, "checks": checks},
            "readability": {"score": readability_pts, "max": 15, "words": words},
        },
        "suggestions": suggestions,
    }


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
    # ATS SCORE (DYNAMIC MULTI-FACTOR BREAKDOWN)
    # =====================================================

    ats_report = compute_ats_breakdown(
        resume_text,
        job_description,
        resume_skills,
        jd_skills,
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
        "ats_score": ats_report["ats_score"],
        "ats_breakdown": ats_report["breakdown"],
        "suggestions": ats_report["suggestions"],
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_skills": resume_skills,
        "suggested_roles": roles,
    }