"""
scrapers/football.py – Fetches today's football fixtures from API-FOOTBALL (v3).
https://www.api-football.com/documentation-v3
"""

import requests
from datetime import datetime
from typing import Any

import config

API_BASE = "https://v3.football.api-sports.io"


def _headers() -> dict[str, str]:
    return {
        "x-apisports-key": config.API_SPORTS_KEY,
    }


def _convert_utc_to_local(utc_str: str) -> str:
    """Convert ISO-8601 UTC timestamp to local time string (HH:MM)."""
    try:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
        local_dt = dt.astimezone(tz)
        return local_dt.strftime("%H:%M")
    except Exception:
        return utc_str


def _league_name(league_data: dict) -> str:
    return league_data.get("league", {}).get("name", "Unknown League")


def fetch_matches(date_str: str | None = None) -> list[dict[str, Any]]:
    """
    Fetch football fixtures for a given date (YYYY-MM-DD).
    Defaults to today in the configured timezone.
    Returns a list of match dicts.
    """
    if not config.API_SPORTS_KEY:
        print("  ⚠  API_SPORTS_KEY not configured — skipping football.")
        return []

    if date_str is None:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        date_str = datetime.now(tz).strftime("%Y-%m-%d")

    matches: list[dict[str, Any]] = []

    try:
        resp = requests.get(
            f"{API_BASE}/fixtures",
            headers=_headers(),
            params={"date": date_str},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()

        if data.get("errors"):
            print(f"  ⚠  API-FOOTBALL errors: {data['errors']}")
            return []

        fixtures = data.get("response", [])
        for fix in fixtures:
            league_id = fix.get("league", {}).get("id")
            # Filter to tracked leagues only
            if league_id not in config.FOOTBALL_LEAGUE_IDS:
                continue

            fixture_info = fix.get("fixture", {})
            teams = fix.get("teams", {})
            league = fix.get("league", {})

            kick_off = _convert_utc_to_local(fixture_info.get("date", ""))
            status = fixture_info.get("status", {}).get("short", "NS")

            matches.append({
                "sport": "football",
                "home": teams.get("home", {}).get("name", "TBD"),
                "away": teams.get("away", {}).get("name", "TBD"),
                "time": kick_off,
                "competition": league.get("name", ""),
                "country": league.get("country", ""),
                "venue": fixture_info.get("venue", {}).get("name", ""),
                "status": status,
            })

    except requests.RequestException as e:
        print(f"  ⚠  Football API request failed: {e}")

    # Sort by time
    matches.sort(key=lambda m: m["time"])
    return matches
