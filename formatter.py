"""
formatter.py – Builds a nicely formatted WhatsApp message from match data.
"""

from datetime import datetime
from typing import Any

import config


def _tz_abbrev() -> str:
    """Get a short timezone abbreviation like PKT, IST, etc."""
    try:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        return datetime.now(tz).strftime("%Z")
    except Exception:
        return config.TIMEZONE


def _format_date() -> str:
    """Return today's date in a readable format."""
    try:
        import pytz
        tz = pytz.timezone(config.TIMEZONE)
        return datetime.now(tz).strftime("%a %-d %b %Y")
    except Exception:
        # Windows doesn't support %-d, use %#d instead
        try:
            import pytz
            tz = pytz.timezone(config.TIMEZONE)
            return datetime.now(tz).strftime("%a %#d %b %Y")
        except Exception:
            return datetime.now().strftime("%a %d %b %Y")


def _format_football(matches: list[dict[str, Any]], tz_abbr: str) -> str:
    """Format football matches grouped by competition."""
    if not matches:
        return "  No matches scheduled today.\n"

    # Group by competition
    by_comp: dict[str, list[dict]] = {}
    for m in matches:
        comp = m.get("competition", "Other")
        by_comp.setdefault(comp, []).append(m)

    lines: list[str] = []
    for comp, comp_matches in by_comp.items():
        country = comp_matches[0].get("country", "")
        label = f"🏟 {comp}" + (f" ({country})" if country else "")
        lines.append(label)
        for m in comp_matches:
            venue_str = f" — 📍 {m['venue']}" if m.get("venue") else ""
            lines.append(f"  {m['home']}  vs  {m['away']}  —  {m['time']} {tz_abbr}{venue_str}")
        lines.append("")

    return "\n".join(lines)


def _format_tennis(matches: list[dict[str, Any]], tz_abbr: str) -> str:
    """Format tennis matches grouped by tournament."""
    if not matches:
        return "  No matches scheduled today.\n"

    # Separate individual matches from tournament-only entries
    real_matches = [m for m in matches if m.get("status") != "🟢 Tournament Active"]
    tournament_only = [m for m in matches if m.get("status") == "🟢 Tournament Active"]

    lines: list[str] = []

    if real_matches:
        by_tourney: dict[str, list[dict]] = {}
        for m in real_matches:
            key = m.get("tournament", "Other")
            by_tourney.setdefault(key, []).append(m)

        for tourney, t_matches in by_tourney.items():
            round_info = t_matches[0].get("round", "")
            label = f"🏆 {tourney}" + (f" ({round_info})" if round_info else "")
            lines.append(label)
            for m in t_matches:
                status = f" [{m['status']}]" if m.get("status") in ("🔴 LIVE", "Completed") else ""
                lines.append(f"  {m['player1']}  vs  {m['player2']}  —  {m['time']} {tz_abbr}{status}")
            lines.append("")
    elif tournament_only:
        lines.append("  🟢 Active tournaments today:")
        seen = set()
        for m in tournament_only:
            tour = m.get("tour", "")
            name = m.get("tournament", "")
            key = f"{tour}:{name}"
            if key not in seen:
                seen.add(key)
                tour_label = f"[{tour}] " if tour else ""
                lines.append(f"  • {tour_label}{name}")
        lines.append("  (Individual match times appear during live play)")
        lines.append("")

    return "\n".join(lines)


def _format_cricket(matches: list[dict[str, Any]], tz_abbr: str) -> str:
    """Format cricket matches grouped by series."""
    if not matches:
        return "  No matches scheduled today.\n"

    by_series: dict[str, list[dict]] = {}
    for m in matches:
        key = m.get("series", "Other")
        by_series.setdefault(key, []).append(m)

    lines: list[str] = []
    for series, s_matches in by_series.items():
        lines.append(f"📺 {series}")
        for m in s_matches:
            match_type = f" ({m['matchType']})" if m.get("matchType") else ""
            venue_str = f" — 📍 {m['venue']}" if m.get("venue") else ""
            lines.append(
                f"  {m['team1']}  vs  {m['team2']}{match_type}  —  {m['time']} {tz_abbr}{venue_str}"
            )
        lines.append("")

    return "\n".join(lines)


def _format_f1(sessions: list[dict[str, Any]], tz_abbr: str) -> str:
    """Format F1 sessions grouped by Grand Prix."""
    if not sessions:
        return "  No sessions scheduled today.\n"

    # Check if these are just "active weekend" placeholders
    active_only = all(s.get("status") == "🟢 Race Weekend Active" for s in sessions)
    if active_only:
        lines = ["  🟢 Active race weekend:"]
        for s in sessions:
            lines.append(f"  • {s['grand_prix']}")
        lines.append("  (No sessions scheduled for today)")
        lines.append("")
        return "\n".join(lines)

    by_gp: dict[str, list[dict]] = {}
    for s in sessions:
        gp = s.get("grand_prix", "Unknown")
        by_gp.setdefault(gp, []).append(s)

    lines: list[str] = []
    for gp, gp_sessions in by_gp.items():
        venue = gp_sessions[0].get("venue", "")
        label = f"🏁 {gp}" + (f" — 📍 {venue}" if venue else "")
        lines.append(label)
        for s in gp_sessions:
            status = f" [{s['status']}]" if s.get("status") in ("🔴 LIVE", "✓ Completed") else ""
            lines.append(f"  {s['session']}  —  {s['time']} {tz_abbr}{status}")
        lines.append("")

    return "\n".join(lines)


def build_message(
    football: list[dict[str, Any]],
    tennis: list[dict[str, Any]],
    cricket: list[dict[str, Any]],
    f1: list[dict[str, Any]] | None = None,
) -> str:
    """
    Assemble the full daily notification message.
    """
    date_str = _format_date()
    tz_abbr = _tz_abbrev()
    separator = "━" * 20

    sections: list[str] = []

    # Header
    sections.append(f"🗓️ *DAILY SPORTS SCHEDULE*\n📅 {date_str}\n")

    # Football
    sections.append(f"⚽ *FOOTBALL*\n{separator}")
    sections.append(_format_football(football, tz_abbr))

    # Tennis
    sections.append(f"🎾 *TENNIS*\n{separator}")
    sections.append(_format_tennis(tennis, tz_abbr))

    # Cricket
    sections.append(f"🏏 *CRICKET*\n{separator}")
    sections.append(_format_cricket(cricket, tz_abbr))

    # F1
    if f1 is not None:
        sections.append(f"🏎️ *FORMULA 1*\n{separator}")
        sections.append(_format_f1(f1, tz_abbr))

    # Footer
    total = len(football) + len(tennis) + len(cricket) + (len(f1) if f1 else 0)
    sections.append(f"📊 Total: {total} matches/sessions today")

    return "\n".join(sections)
