"""
config.py – Loads environment variables and validates required keys.
"""

import os
import sys
from dotenv import load_dotenv

# Load .env from the project root
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


def _require(key: str) -> str:
    """Return env var or exit with a helpful message."""
    val = os.getenv(key)
    if not val or val.startswith("your_"):
        return ""  # Treat placeholder values as missing
    return val


# ── Sports API keys ──────────────────────────────────────────────
API_SPORTS_KEY = _require("API_SPORTS_KEY")
CRICKET_DATA_KEY = _require("CRICKET_DATA_KEY")

# ── Twilio credentials ──────────────────────────────────────────
TWILIO_ACCOUNT_SID = _require("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = _require("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
YOUR_WHATSAPP_NUMBER = _require("YOUR_WHATSAPP_NUMBER")

# ── Schedule ─────────────────────────────────────────────────────
NOTIFICATION_TIME = os.getenv("NOTIFICATION_TIME", "07:00")
TIMEZONE = os.getenv("TIMEZONE", "Asia/Karachi")

# ── Top leagues / tournaments to track ───────────────────────────
FOOTBALL_LEAGUE_IDS = [
    39,   # Premier League
    140,  # La Liga
    135,  # Serie A
    78,   # Bundesliga
    61,   # Ligue 1
    2,    # UEFA Champions League
    3,    # UEFA Europa League
    848,  # UEFA Conference League
    1,    # FIFA World Cup
    4,    # Euro Championship
    253,  # MLS
    307,  # Saudi Pro League
]

TENNIS_TOURNAMENT_CATEGORIES = [
    "ATP",
    "WTA",
    "Grand Slam",
    "ITF",
]

CRICKET_MATCH_TYPES = [
    "international",
    "league",  # covers IPL, PSL, BBL, etc.
]


def validate(*, require_twilio: bool = True) -> list[str]:
    """Return a list of missing key names. Empty list means all good."""
    missing = []
    if not API_SPORTS_KEY:
        missing.append("API_SPORTS_KEY")
    if not CRICKET_DATA_KEY:
        missing.append("CRICKET_DATA_KEY")
    if require_twilio:
        for key in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "YOUR_WHATSAPP_NUMBER"):
            if not globals()[key]:
                missing.append(key)
    return missing
