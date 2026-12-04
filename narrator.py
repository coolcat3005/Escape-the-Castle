"""
narrator.py - optional AI narration using the Google Gemini API.

The AI only REWRITES text to make it more atmospheric. It never decides what
happens: health, items and endings are always decided by game_logic.py.

If there is no API key, the library isn't installed, or anything goes wrong,
the original text is returned, so the game always keeps working.
"""

import os

GEMINI_MODEL = "gemini-2.5-flash"


def ai_is_available():
    """True if a Gemini API key has been set in the .env file or environment."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def enhance_narration(base_text, player_name):
    """Ask Gemini to retell base_text more vividly. Falls back to base_text."""
    if not ai_is_available():
        return base_text

    prompt = (
        "You are the narrator of a short fantasy adventure game called Escape the Castle. "
        f"The player's name is {player_name}. Rewrite the following moment in 2-3 short, "
        "vivid sentences using simple, clear language. Do NOT change what happens, do not "
        "add new items, injuries or characters, and do not change the outcome.\n\n"
        f"Moment: {base_text}"
    )

    try:
        from google import genai   # imported here so the game runs without it
        client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
        response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        new_text = (response.text or "").strip()
        return new_text if new_text else base_text
    except Exception:
        # No internet, wrong key, library missing... just use the normal text
        return base_text
