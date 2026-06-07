from fastapi import APIRouter, UploadFile, File
import whisper
import tempfile
import os
import google.generativeai as genai
from dotenv import load_dotenv

router = APIRouter(
    prefix="/voice-ai",
    tags=["Voice AI"]
)

# ==========================================
# LOAD ENV
# ==========================================

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

# ==========================================
# GEMINI MODEL
# ==========================================

gemini_model = genai.GenerativeModel(
    "models/gemini-2.5-flash"
)

# ==========================================
# LOAD WHISPER
# ==========================================

whisper_model = whisper.load_model("base")

# ==========================================
# VOICE CHAT API
# ==========================================

@router.post("/talk")
async def talk_to_ai(

    audio: UploadFile = File(...)

):

    try:

        # ======================================
        # SAVE TEMP AUDIO
        # ======================================

        suffix = os.path.splitext(
            audio.filename
        )[1]

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_audio:

            temp_audio.write(
                await audio.read()
            )

            temp_audio_path = temp_audio.name

        # ======================================
        # SPEECH TO TEXT
        # ======================================

        result = whisper_model.transcribe(
            temp_audio_path
        )

        user_text = result["text"]

        # ======================================
        # AI PROMPT
        # ======================================

        prompt = f"""
You are InterviewIQ AI.

The user said:
{user_text}

Reply naturally like a smart AI career coach.
Keep answers conversational and helpful.
"""

        # ======================================
        # GEMINI RESPONSE
        # ======================================

        response = gemini_model.generate_content(
            prompt
        )

        ai_response = response.text

        # ======================================
        # DELETE TEMP AUDIO
        # ======================================

        os.remove(temp_audio_path)

        return {

            "user_text": user_text,

            "ai_response": ai_response

        }

    except Exception as e:

        print("VOICE AI ERROR:", e)

        return {
            "error": str(e)
        }