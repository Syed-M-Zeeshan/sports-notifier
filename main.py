"""
main.py – CLI entry point for the Daily Sports Match Notifier.

Usage:
    python main.py              Fetch today's matches & send WhatsApp
    python main.py --dry-run    Fetch & print to console (no WhatsApp)
    python main.py --schedule   Keep running & send daily at NOTIFICATION_TIME
"""

import argparse
import sys
import time
from datetime import datetime

import schedule as sched_lib

import config
from scrapers import football, tennis, cricket, f1
from notifier import whatsapp
from formatter import build_message


BANNER = r"""
╔══════════════════════════════════════════════════╗
║  ⚽🎾🏏🏎️  Daily Sports Match Notifier  🏎️🏏🎾⚽  ║
╚══════════════════════════════════════════════════╝
"""


def fetch_and_notify(dry_run: bool = False) -> None:
    """Core workflow: scrape → format → send."""
    import pytz

    tz = pytz.timezone(config.TIMEZONE)
    now = datetime.now(tz)
    date_str = now.strftime("%Y-%m-%d")

    print(f"\n🔄 Fetching matches for {date_str} ({config.TIMEZONE})...\n")

    # ── Scrape all sports ────────────────────────────────────
    print("⚽ Fetching football fixtures...")
    football_matches = football.fetch_matches(date_str)
    print(f"   Found {len(football_matches)} football match(es).\n")

    print("🎾 Fetching tennis matches...")
    tennis_matches = tennis.fetch_matches(date_str)
    print(f"   Found {len(tennis_matches)} tennis match(es).\n")

    print("🏏 Fetching cricket matches...")
    cricket_matches = cricket.fetch_matches(date_str)
    print(f"   Found {len(cricket_matches)} cricket match(es).\n")

    print("🏎️  Fetching F1 sessions...")
    f1_sessions = f1.fetch_matches(date_str)
    print(f"   Found {len(f1_sessions)} F1 session(s).\n")

    # ── Format message ───────────────────────────────────────
    message = build_message(football_matches, tennis_matches, cricket_matches, f1_sessions)

    if dry_run:
        print("=" * 50)
        print("📋 DRY-RUN — Message preview:")
        print("=" * 50)
        print(message)
        print("=" * 50)
        total = len(football_matches) + len(tennis_matches) + len(cricket_matches) + len(f1_sessions)
        print(f"\n✅ Done! {total} total match(es) found. (No WhatsApp sent)\n")
    else:
        # ── Send via WhatsApp ────────────────────────────────
        print("📱 Sending WhatsApp notification...")
        ok = whatsapp.send_message(message)
        if ok:
            print("\n🎉 Notification sent successfully!\n")
        else:
            print("\n❌ Some messages failed to send. Check errors above.\n")


def run_scheduler() -> None:
    """Run the notifier on a daily schedule."""
    import pytz

    tz = pytz.timezone(config.TIMEZONE)
    notify_time = config.NOTIFICATION_TIME

    print(f"⏰ Scheduler active — will send daily at {notify_time} ({config.TIMEZONE})")
    print("   Press Ctrl+C to stop.\n")

    sched_lib.every().day.at(notify_time).do(fetch_and_notify, dry_run=False)

    # If we've already passed today's notification time, run immediately
    now = datetime.now(tz)
    scheduled_hour, scheduled_min = map(int, notify_time.split(":"))
    if now.hour > scheduled_hour or (now.hour == scheduled_hour and now.minute >= scheduled_min):
        print("⏩ Already past today's notification time — running now...\n")
        fetch_and_notify(dry_run=False)

    while True:
        sched_lib.run_pending()
        time.sleep(30)


def main() -> None:
    print(BANNER)

    parser = argparse.ArgumentParser(
        description="Daily Sports Match Notifier — WhatsApp Alerts"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Fetch matches and print to console without sending WhatsApp.",
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help=f"Keep running and send daily at {config.NOTIFICATION_TIME}.",
    )
    args = parser.parse_args()

    # ── Validate config ──────────────────────────────────────
    if not args.dry_run:
        missing = config.validate(require_twilio=True)
        if missing:
            print("❌ Missing required configuration keys:\n")
            for key in missing:
                print(f"   • {key}")
            print(f"\n💡 Copy .env.example to .env and fill in the values.")
            print(f"   See README.md for setup instructions.\n")
            sys.exit(1)
    else:
        missing = config.validate(require_twilio=False)
        if missing:
            print(f"⚠  Some API keys missing ({', '.join(missing)}) — those sports will be skipped.\n")

    if args.schedule:
        try:
            run_scheduler()
        except KeyboardInterrupt:
            print("\n\n👋 Scheduler stopped. Goodbye!\n")
    else:
        fetch_and_notify(dry_run=args.dry_run)


if __name__ == "__main__":
    main()
