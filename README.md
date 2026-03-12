# Daily Sports Match Notifier 🏟️

A Python CLI that scrapes **football**, **tennis**, and **cricket** match schedules daily and pings you on **WhatsApp** with times, venues, and competitions.

## Quick Start

### 1. Install dependencies

```bash
cd "d:\my Data\OneDrive\Documents\Projects\Agents\sports-notifier"
pip install -r requirements.txt
```

### 2. Get your API keys (all free)

| Service | What for | Sign up |
|---------|----------|---------|
| **API-SPORTS** | Football + Tennis schedules | [api-sports.io](https://api-sports.io) (free: 100 req/day) |
| **CricketData.org** | Cricket schedules | [cricketdata.org](https://cricketdata.org) (free: 100 req/day) |
| **Twilio** | WhatsApp messaging | [twilio.com](https://www.twilio.com) (free sandbox) |

### 3. Set up Twilio WhatsApp Sandbox

1. Log in to [Twilio Console](https://console.twilio.com)
2. Go to **Messaging → Try it out → WhatsApp**
3. Note the sandbox number and join code
4. Open WhatsApp on your phone and send `join <your-code>` to the sandbox number
5. You'll get a confirmation reply — you're connected!

### 4. Create your `.env` file

```bash
copy .env.example .env
```

Edit `.env` and fill in your keys:

```env
API_SPORTS_KEY=abc123...
CRICKET_DATA_KEY=def456...
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=xyz...
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
YOUR_WHATSAPP_NUMBER=whatsapp:+923001234567
NOTIFICATION_TIME=07:00
TIMEZONE=Asia/Karachi
```

### 5. Run it!

```bash
# Preview in console (no WhatsApp sent)
python main.py --dry-run

# Send WhatsApp notification now
python main.py

# Auto-send every day at NOTIFICATION_TIME
python main.py --schedule
```

## What you'll receive

```
🗓️ DAILY SPORTS SCHEDULE
📅 Mon 3 Mar 2026

⚽ FOOTBALL
━━━━━━━━━━━━━━━━━━━━
🏟 Premier League (England)
  Man City  vs  Arsenal  —  20:00 PKT
  Liverpool  vs  Chelsea  —  22:00 PKT

🎾 TENNIS
━━━━━━━━━━━━━━━━━━━━
🏆 Indian Wells (Round of 32)
  Djokovic  vs  Alcaraz  —  18:30 PKT

🏏 CRICKET
━━━━━━━━━━━━━━━━━━━━
📺 PSL 2026
  Karachi Kings  vs  Lahore Qalandars (T20)  —  19:00 PKT — 📍 National Stadium

📊 Total: 5 matches today
```

## Auto-scheduling on Windows

Instead of `--schedule`, you can use **Windows Task Scheduler**:

1. Open Task Scheduler → Create Basic Task
2. Set trigger: Daily at your preferred time
3. Set action: Start a Program
   - Program: `python`
   - Arguments: `main.py`
   - Start in: `d:\my Data\OneDrive\Documents\Projects\Agents\sports-notifier`

## Tracked Leagues & Tournaments

### Football ⚽
Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Champions League, Europa League, Conference League, World Cup, Euros, MLS, Saudi Pro League

### Tennis 🎾
ATP, WTA, Grand Slams, ITF

### Cricket 🏏
All international matches (Tests, ODIs, T20Is) + major leagues (IPL, PSL, BBL, etc.)

> Edit `config.py` → `FOOTBALL_LEAGUE_IDS` / `TENNIS_TOURNAMENT_CATEGORIES` / `CRICKET_MATCH_TYPES` to customize.

## Project Structure

```
sports-notifier/
├── main.py              # CLI entry point + scheduler
├── config.py            # Environment config + league IDs
├── formatter.py         # Message formatting with emojis
├── scrapers/
│   ├── football.py      # API-FOOTBALL v3
│   ├── tennis.py        # API-TENNIS
│   └── cricket.py       # CricketData.org
├── notifier/
│   └── whatsapp.py      # Twilio WhatsApp sender
├── requirements.txt
├── .env.example
└── README.md
```
