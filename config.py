import os
import google.generativeai as genai
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# ======================================================================
# CONFIGURATION
# ======================================================================
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

MODEL_NAME = "gemini-2.5-pro"

GOOGLE_PLAY_APP_ID = "google.play.app.id"
APPLE_APP_ID = "apple.app.id"

# Piano Analytics Config
PIANO_API_URL = "https://analytics-api-eu.piano.io/import/v1/measurements/batch"
PIANO_SITE_ID = 123456
PIANO_ACCESS_KEY = os.getenv("PIANO_ACCESS_KEY")
PIANO_SECRET_KEY = os.getenv("PIANO_SECRET_KEY")
