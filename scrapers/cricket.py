"""
scrapers/cricket.py – Fetches today's cricket matches from CricketData.org API.
https://cricketdata.org/
"""

import requests
from datetime import datetime
from typing import Any

import config

API_BASE = "https://api.cricapi.com/v1"


def _convert_utc_to_local(utc_str: str) -> str:
    """Convert ISO-8601 / date-time string to local time (HH:MM)."""
    try:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        # Handle various formats from the API
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
            try:
                dt = datetime.strptime(utc_str, fmt)
                dt = pytz.utc.localize(dt)
                local_dt = dt.astimezone(tz)
                return local_dt.strftime("%H:%M")
            except ValueError:
                continue
        # Try ISO format with timezone
        dt = datetime.fromisoformat(utc_str.replace("Z", "+00:00"))
        local_dt = dt.astimezone(tz)
        return local_dt.strftime("%H:%M")
    except Exception:
        return utc_str


def _get_date_from_gmt(gmt_str: str) -> str:
    """Extract the local date (YYYY-MM-DD) from a GMT datetime string."""
    try:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d %H:%M:%S"):
            try:
                dt = datetime.strptime(gmt_str, fmt)
                dt = pytz.utc.localize(dt)
                local_dt = dt.astimezone(tz)
                return local_dt.strftime("%Y-%m-%d")
            except ValueError:
                continue
        dt = datetime.fromisoformat(gmt_str.replace("Z", "+00:00"))
        local_dt = dt.astimezone(tz)
        return local_dt.strftime("%Y-%m-%d")
    except Exception:
        return gmt_str[:10] if gmt_str else ""


def _process_match(match: dict, date_str: str) -> dict | None:
    """Process a single match dict and return formatted data, or None to skip."""
    # Get the local date from GMT time
    gmt_str = match.get("dateTimeGMT", match.get("date", ""))
    local_date = _get_date_from_gmt(gmt_str) if gmt_str else ""

    # Only include today's matches
    if local_date != date_str:
        return None

    # Filter by match type
    match_type = match.get("matchType", "").lower()
    if match_type:
        allowed = [t.lower() for t in config.CRICKET_MATCH_TYPES]
        # Also allow specific formats
        allowed.extend(["t20", "odi", "test", "t20i"])
        if match_type not in allowed:
            return None

    teams_list = match.get("teams", [])
    # Also try to extract from "name" field
    team1 = teams_list[0] if len(teams_list) > 0 else "TBD"
    team2 = teams_list[1] if len(teams_list) > 1 else "TBD"

    match_time = _convert_utc_to_local(gmt_str) if gmt_str else "TBD"
    status_text = match.get("status", "Scheduled")
    series = match.get("series", match.get("name", ""))
    venue = match.get("venue", "")

    # Determine if match is live, upcoming, or completed
    started = match.get("matchStarted", False)
    ended = match.get("matchEnded", False)

    if ended:
        display_status = f"✓ {status_text}" if status_text else "✓ Completed"
    elif started:
        display_status = f"🔴 LIVE — {status_text}" if status_text else "🔴 LIVE"
    else:
        display_status = "Upcoming"

    return {
        "sport": "cricket",
        "team1": team1,
        "team2": team2,
        "time": match_time,
        "series": series,
        "matchType": match_type.upper() if match_type else "",
        "venue": venue,
        "status": display_status,
        "is_live": started and not ended,
    }


def fetch_matches(date_str: str | None = None) -> list[dict[str, Any]]:
    """
    Fetch cricket matches for today from multiple endpoints.
    Returns a list of match dicts.
    """
    if not config.CRICKET_DATA_KEY:
        print("  ⚠  CRICKET_DATA_KEY not configured — skipping cricket.")
        return []

    if date_str is None:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        date_str = datetime.now(tz).strftime("%Y-%m-%d")

    seen_ids: set[str] = set()
    matches: list[dict[str, Any]] = []

    # Try both endpoints to maximize coverage
    endpoints = [
        ("currentMatches", {}),
        ("matches", {}),
    ]

    for endpoint, extra_params in endpoints:
        try:
            params = {"apikey": config.CRICKET_DATA_KEY, "offset": 0}
            params.update(extra_params)

            resp = requests.get(
                f"{API_BASE}/{endpoint}",
                params=params,
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()

            if data.get("status") != "success":
                continue

            match_list = data.get("data", [])
            if not match_list:
                continue

            for match_data in match_list:
                match_id = match_data.get("id", "")
                if match_id in seen_ids:
                    continue
                seen_ids.add(match_id)

                processed = _process_match(match_data, date_str)
                if processed:
                    matches.append(processed)

        except requests.RequestException as e:
            print(f"  ⚠  Cricket API ({endpoint}) request failed: {e}")

    # Sort: live first, then by time
    matches.sort(key=lambda m: (not m.get("is_live", False), m["time"]))
    return matches
