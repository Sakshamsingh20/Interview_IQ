from fastapi import APIRouter, UploadFile, File, Form
import pdfplumber
import io
import os
from dotenv import load_dotenv
import google.generativeai as genai

router = APIRouter()

# ==========================================
# LOAD ENV
# ==========================================

load_dotenv()

# ==========================================
# GEMINI SETUP
# ==========================================

GEMINI_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_KEY:
    raise Exception("GEMINI_API_KEY not found in .env")

genai.configure(api_key=GEMINI_KEY)

# ==========================================
# FIND WORKING MODEL
# ==========================================

AVAILABLE_MODELS = []

try:

    print("\n=========== AVAILABLE GEMINI MODELS ===========\n")

    for m in genai.list_models():

        print(m.name)

        if "generateContent" in m.supported_generation_methods:
            AVAILABLE_MODELS.append(m.name)

    print("\n===============================================\n")

except Exception as e:

    print("MODEL LIST ERROR:", e)

# ==========================================
# SELECT MODEL
# ==========================================

MODEL_NAME = None

priority_models = [
    "models/gemini-2.5-flash",
    "models/gemini-2.5-pro",
    "models/gemini-2.0-flash",
    "models/gemini-1.5-flash",
    "models/gemini-1.5-pro",
]

for model_name in priority_models:

    if model_name in AVAILABLE_MODELS:
        MODEL_NAME = model_name
        break

if not MODEL_NAME and AVAILABLE_MODELS:
    text_models = [
        m for m in AVAILABLE_MODELS
        if not any(tag in m.lower() for tag in ("tts", "image", "audio", "robotics", "computer-use"))
    ]
    MODEL_NAME = text_models[0] if text_models else AVAILABLE_MODELS[0]

if not MODEL_NAME:
    raise Exception("No Gemini model available")

print("USING MODEL:", MODEL_NAME)

model = genai.GenerativeModel(MODEL_NAME)

# ==========================================
# EXTRACT TEXT FROM PDF
# ==========================================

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


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):

    return text.strip().replace("\x00", "")


# ==========================================
# CHAT API
# ==========================================

@router.post("/resume-chat")

def resume_chat(
    file: UploadFile = File(...),
    question: str = Form(...)
):

    try:

        # ======================================
        # READ RESUME
        # ======================================

        contents = file.file.read()

        resume_text = extract_text(contents)

        resume_text = clean_text(resume_text)

        if not resume_text:

            return {
                "answer": "Could not extract text from resume."
            }

        # ======================================
        # SHORTEN HUGE RESUMES
        # ======================================

        if len(resume_text) > 12000:
            resume_text = resume_text[:12000]

        # ======================================
        # PROMPT
        # ======================================

        prompt = f"""
You are InterviewIQ AI.

You are:
- Resume Reviewer
- ATS Expert
- Technical Interview Coach
- Career Mentor
- HR Recruiter

Analyze the user's resume deeply and answer naturally.

==================================================
RESUME
==================================================

{resume_text}

==================================================
USER QUESTION
==================================================

{question}

==================================================
RULES
==================================================

1. NEVER give generic repeated answers.

2. ALWAYS answer specifically according to the resume.

3. If user asks:
- "rate my resume"
→ give score out of 10 with explanation

- "what are my weaknesses"
→ mention real weaknesses

- "what jobs fit me"
→ suggest real matching careers

- "what skills should I learn"
→ suggest skills based on current profile

- "am i ready for internships"
→ analyze honestly

4. Keep answers conversational and modern.

5. Use bullet points when useful.

6. Keep formatting clean.

7. Sound human and intelligent.

8. Never repeat same response.
"""

        # ======================================
        # GEMINI RESPONSE
        # ======================================

        response = model.generate_content(prompt)

        answer = ""

        try:
            answer = response.text
        except:
            answer = "AI could not generate response."

        if not answer:
            answer = "AI response was empty."

        print("\n================ GEMINI RESPONSE ================\n")
        print(answer)
        print("\n=================================================\n")

        return {
            "answer": answer
        }

    except Exception as e:

        print("CHAT API ERROR:", e)

        return {
            "answer": f"Error: {str(e)}"
        }