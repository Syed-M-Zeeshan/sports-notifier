"""
scrapers/f1.py – Fetches today's Formula 1 sessions from ESPN's public API.
No API key required!
"""

import requests
from datetime import datetime
from typing import Any

import config

ESPN_F1_URL = "https://site.api.espn.com/apis/site/v2/sports/racing/f1/scoreboard"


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


def _get_local_date(utc_str: str) -> str:
    """Extract local date (YYYY-MM-DD) from UTC timestamp."""
    try:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
        local_dt = dt.astimezone(tz)
        return local_dt.strftime("%Y-%m-%d")
    except Exception:
        return utc_str[:10] if utc_str else ""


def fetch_matches(date_str: str | None = None) -> list[dict[str, Any]]:
    """
    Fetch F1 sessions for a given date from ESPN's public API.
    Returns sessions (Practice, Qualifying, Sprint, Race) happening today.
    If a race weekend is active but no sessions today, returns weekend info.
    """
    if date_str is None:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        date_str = datetime.now(tz).strftime("%Y-%m-%d")

    sessions: list[dict[str, Any]] = []
    active_weekends: list[str] = []

    try:
        resp = requests.get(ESPN_F1_URL, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        for event in data.get("events", []):
            gp_name = event.get("name", "Unknown Grand Prix")
            start = event.get("date", "")
            end = event.get("endDate", "")
            start_date = _get_local_date(start) if start else ""
            end_date = _get_local_date(end) if end else ""

            # Check if this race weekend spans today
            is_active_weekend = start_date <= date_str <= end_date

            if not is_active_weekend:
                continue

            # Extract venue/circuit info
            venue = ""
            for comp in event.get("competitions", []):
                v = comp.get("venue", {})
                if v:
                    city = v.get("address", {}).get("city", "")
                    country = v.get("address", {}).get("country", "")
                    circuit_name = v.get("fullName", "")
                    venue = circuit_name or f"{city}, {country}"
                    break

            has_today_sessions = False

            for comp in event.get("competitions", []):
                comp_date_str = comp.get("date", "")
                if not comp_date_str:
                    continue

                local_date = _get_local_date(comp_date_str)
                if local_date != date_str:
                    continue

                has_today_sessions = True

                # Session type — try description first, then type text
                session_name = comp.get("description", "")
                if not session_name:
                    session_name = comp.get("type", {}).get("text", "Session")

                session_time = _convert_utc_to_local(comp_date_str)

                # Status
                status_data = comp.get("status", {}).get("type", {})
                status_name = status_data.get("name", "")
                completed = status_data.get("completed", False)

                if completed:
                    display_status = "✓ Completed"
                elif status_name == "STATUS_IN_PROGRESS":
                    display_status = "🔴 LIVE"
                else:
                    display_status = "Upcoming"

                sessions.append({
                    "sport": "f1",
                    "grand_prix": gp_name,
                    "session": session_name,
                    "time": session_time,
                    "venue": venue,
                    "status": display_status,
                })

            # If race weekend is active but no sessions today
            if not has_today_sessions:
                active_weekends.append(gp_name)

    except requests.RequestException as e:
        print(f"  ⚠  ESPN F1 request failed: {e}")

    # If no sessions today but active weekend, show info
    if not sessions and active_weekends:
        for gp in active_weekends:
            sessions.append({
                "sport": "f1",
                "grand_prix": gp,
                "session": "No sessions today",
                "time": "—",
                "venue": "",
                "status": "🟢 Race Weekend Active",
            })

    sessions.sort(key=lambda s: s["time"])
    return sessions
