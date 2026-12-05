import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.db.base import Base
from app.db.database import engine
from app.routes import auth
from app.routes import user
from app.routes import resume
from app.routes import chat
from app.routes import voice_ai

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="InterviewIQ API",
    version="1.0.0"
)

# ==========================================
# CORS
# ==========================================

_origins_env = os.getenv(
    "ALLOWED_ORIGINS",
    "https://sakshamsingh20.github.io,http://localhost:5173,http://127.0.0.1:5173",
)
allowed_origins = [o.strip() for o in _origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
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

os.makedirs("audio_responses", exist_ok=True)
app.mount(
    "/audio_responses",
    StaticFiles(directory="audio_responses"),
    name="audio_responses"
)

# ==========================================
# HOME
# ==========================================

@app.get("/health")
def health():
    return {"status": "ok", "message": "InterviewIQ Backend Running"}


if os.path.isdir("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")
else:
    @app.get("/")
    def home():
        return {"message": "InterviewIQ Backend Running"}