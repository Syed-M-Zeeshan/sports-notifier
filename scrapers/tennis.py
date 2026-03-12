"""
scrapers/tennis.py – Fetches today's tennis matches using multiple sources.

Strategy:
1. ESPN public scoreboard API — gets live/recent match results (no key needed)
2. When no individual matches available, reports active tournaments so you know
   what's happening even when matches haven't started yet
"""

import requests
from datetime import datetime
from typing import Any

import config

ESPN_BASE = "https://site.api.espn.com/apis/site/v2/sports/tennis"
TOURS = ["atp", "wta"]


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


def _fetch_espn_matches(date_str: str) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Fetch tennis data from ESPN's public API.
    Returns (matches, active_tournaments).
    """
    matches: list[dict[str, Any]] = []
    active_tournaments: list[str] = []

    for tour in TOURS:
        try:
            resp = requests.get(
                f"{ESPN_BASE}/{tour}/scoreboard",
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()

            for event in data.get("events", []):
                tournament_name = event.get("name", "Unknown")
                tour_label = tour.upper()

                # Check if tournament is currently active
                start = event.get("date", "")
                end = event.get("endDate", "")
                start_date = _get_local_date(start) if start else ""
                end_date = _get_local_date(end) if end else ""

                if start_date <= date_str <= end_date:
                    active_tournaments.append(f"{tour_label}: {tournament_name}")

                # Extract individual match competitions
                for comp in event.get("competitions", []):
                    comp_date = comp.get("date", "")
                    competitors = comp.get("competitors", [])
                    if len(competitors) < 2:
                        continue

                    player1 = competitors[0].get("athlete", {}).get("displayName", "TBD")
                    player2 = competitors[1].get("athlete", {}).get("displayName", "TBD")
                    match_time = _convert_utc_to_local(comp_date) if comp_date else "TBD"

                    status_data = comp.get("status", {}).get("type", {})
                    status_name = status_data.get("name", "")
                    status_desc = status_data.get("description", "")
                    completed = status_data.get("completed", False)

                    if completed:
                        display_status = "Completed"
                    elif status_name == "STATUS_IN_PROGRESS":
                        display_status = f"🔴 LIVE"
                    else:
                        display_status = "Upcoming"

                    round_name = comp.get("round", {}).get("displayName", "")

                    matches.append({
                        "sport": "tennis",
                        "player1": player1,
                        "player2": player2,
                        "time": match_time,
                        "tournament": tournament_name,
                        "round": round_name,
                        "tour": tour_label,
                        "status": display_status,
                    })

        except requests.RequestException as e:
            print(f"  ⚠  ESPN Tennis ({tour.upper()}) request failed: {e}")

    return matches, active_tournaments


def fetch_matches(date_str: str | None = None) -> list[dict[str, Any]]:
    """
    Fetch tennis matches/tournament info for a given date.
    Returns individual matches when available, otherwise active tournament info.
    """
    if date_str is None:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        date_str = datetime.now(tz).strftime("%Y-%m-%d")

    matches, active_tournaments = _fetch_espn_matches(date_str)

    # If we got individual matches, return them
    if matches:
        matches.sort(key=lambda m: m["time"])
        return matches

    # Otherwise, create entries for active tournaments so the user knows
    # what's happening (individual matches appear during live play)
    tournament_entries: list[dict[str, Any]] = []
    for t in active_tournaments:
        tour, name = t.split(": ", 1) if ": " in t else ("", t)
        tournament_entries.append({
            "sport": "tennis",
            "player1": "Schedule TBD",
            "player2": "(matches appear during live play)",
            "time": "—",
            "tournament": name,
            "round": "",
            "tour": tour,
            "status": "🟢 Tournament Active",
        })

    return tournament_entries
