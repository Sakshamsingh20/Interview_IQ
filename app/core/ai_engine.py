import math
import re
from collections import Counter

import numpy as np

# 🔹 Define roles and skills
ROLES = {
    "Backend Developer": ["python", "fastapi", "django", "api", "sql", "database"],
    "Frontend Developer": ["react", "html", "css", "javascript"],
    "Full Stack Developer": ["react", "node", "python", "api", "database"],
    "Data Scientist": ["python", "pandas", "numpy", "ml", "data"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "ci/cd"]
}


def _cosine_sim(text_a: str, text_b: str) -> float:
    tok_a = re.findall(r"[a-z0-9\+\#/]{2,}", text_a.lower())
    tok_b = re.findall(r"[a-z0-9\+\#/]{2,}", text_b.lower())
    if not tok_a or not tok_b:
        return 0.0
    vocab = sorted(set(tok_a) | set(tok_b))
    ca, cb = Counter(tok_a), Counter(tok_b)
    va = np.array([ca[w] * (1.0 + math.log(2.0 / ((w in ca) + (w in cb)))) for w in vocab], dtype=np.float64)
    vb = np.array([cb[w] * (1.0 + math.log(2.0 / ((w in ca) + (w in cb)))) for w in vocab], dtype=np.float64)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    return float(np.dot(va, vb) / denom) if denom > 0.0 else 0.0


def analyze_resume(resume_text):
    scores = {}

    # 🔹 Compare with each role
    for role, skills in ROLES.items():
        skill_text = " ".join(skills)
        similarity = _cosine_sim(resume_text, skill_text)
        scores[role] = round(similarity * 100, 2)

    # 🔹 Sort roles
    sorted_roles = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    best_roles = [role for role, score in sorted_roles[:3]]

    # 🔹 Strengths (top matched skills)
    strengths = best_roles

    # 🔹 Weaknesses (low score roles)
    weaknesses = [role for role, score in sorted_roles if score < 30]

    # 🔹 Final score
    final_score = round(sum(scores.values()) / len(scores))

    return {
        "score": final_score,
        "suggested_roles": best_roles,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "detailed_scores": scores
    }