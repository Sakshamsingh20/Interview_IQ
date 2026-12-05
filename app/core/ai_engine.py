from sentence_transformers import SentenceTransformer, util

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer('all-MiniLM-L6-v2')
    return _model

# 🔹 Define roles and skills
ROLES = {
    "Backend Developer": ["python", "fastapi", "django", "api", "sql", "database"],
    "Frontend Developer": ["react", "html", "css", "javascript"],
    "Full Stack Developer": ["react", "node", "python", "api", "database"],
    "Data Scientist": ["python", "pandas", "numpy", "ml", "data"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "ci/cd"]
}


def analyze_resume(resume_text):
    model = _get_model()
    resume_embedding = model.encode(resume_text, convert_to_tensor=True)

    scores = {}

    # 🔹 Compare with each role
    for role, skills in ROLES.items():
        skill_text = " ".join(skills)
        skill_embedding = model.encode(skill_text, convert_to_tensor=True)

        similarity = util.cos_sim(resume_embedding, skill_embedding).item()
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