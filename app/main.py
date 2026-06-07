from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.routes import auth
from app.routes import user
from app.routes import resume
from app.routes import chat
from app.routes import voice_ai

app = FastAPI(
    title="InterviewIQ API",
    version="1.0.0"
)

# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# ROUTES
# ==========================================

app.include_router(
    auth.router,
    prefix="/auth",
    tags=["Auth"]
)

app.include_router(
    user.router,
    prefix="/user",
    tags=["User"]
)

app.include_router(
    resume.router,
    prefix="/resume",
    tags=["Resume"]
)

app.include_router(
    chat.router,
    prefix="/chat",
    tags=["AI Chat"]
)

# IMPORTANT FIX
# DO NOT ADD PREFIX AGAIN
# because already added in voice_ai.py

app.include_router(
    voice_ai.router
)

# ==========================================
# STATIC AUDIO FILES
# ==========================================

app.mount(
    "/audio_responses",
    StaticFiles(directory="audio_responses"),
    name="audio_responses"
)

# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message": "InterviewIQ Backend Running 🚀"
    }