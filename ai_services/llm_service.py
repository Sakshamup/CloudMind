
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "CLOUDMIND_GROQ_MODEL",
    "openai/gpt-oss-20b"
)

# ==========================================
# GROQ CLIENT
# ==========================================

_client = None


def get_groq_client():

    global _client

    if not GROQ_API_KEY:
        raise RuntimeError(
            "GROQ_API_KEY is missing. "
            "Add it to the CloudMind .env file."
        )

    if _client is None:
        _client = Groq(
            api_key=GROQ_API_KEY,
            timeout=30.0,
            max_retries=1
        )

    return _client


# ==========================================
# GENERATE AI RESPONSE
# ==========================================

def generate_ai_response(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    max_tokens: int = 1200
):

    client = get_groq_client()

    try:

        completion = client.chat.completions.create(
            model=GROQ_MODEL,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            temperature=temperature,
            max_completion_tokens=max_tokens,
            include_reasoning=False,
            stream=False
        )

        response = completion.choices[0].message.content

        if not response:
            raise RuntimeError(
                "Groq returned an empty AI response."
            )

        return response.strip()

    except Exception:
        raise
