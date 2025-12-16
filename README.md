# University Societies Instagram Scraper

A scraper system to monitor Instagram accounts of university societies, extract event information using LLM, and automatically send structured event data to your Base44 platform.

**Currently configured for University of Manchester (UoM)**, but can be easily adapted for other universities (e.g., Manchester Metropolitan University - MMU).

## Features

- ✅ Monitor multiple Instagram society accounts
- ✅ Automatically detect event posts using LLM (OpenAI)
- ✅ Extract structured event data (title, description, date, location, signup links)
- ✅ Send events directly to Base44 webhook as drafts
- ✅ Track processed posts to avoid duplicates
- ✅ Conservative rate limiting to prevent Instagram bans
- ✅ SQLite database for tracking and stats

## Architecture

```
Instagram → Python Scraper → LLM Extraction → Base44 Webhook → Your Events Page
```

**The scraper runs outside Base44** (on your server/computer) and sends data to Base44 via HTTP webhook.

See [BASE44_CONNECTION.md](BASE44_CONNECTION.md) for detailed explanation.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Add societies to monitor:**
   - For UoM: The `societies_instagram.py` file already contains 631 scraped societies
   - For MMU or other universities: Use `scrape_societies.py` to scrape society data, or manually edit `config.py` with Instagram handles

4. **Test run:**
   ```bash
   python main.py
   ```

5. **Set up Base44 webhook** (see [BASE44_CONNECTION.md](BASE44_CONNECTION.md))

6. **Run continuously:**
   ```bash
   python scheduler.py  # Runs every 60 minutes
   ```

## Documentation

- **[BASE44_CONNECTION.md](BASE44_CONNECTION.md)** - How to connect this to Base44 (plain explanation)
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete setup instructions
- **[ban_prevention.md](ban_prevention.md)** - How to avoid Instagram bans

## Budget

With £100 budget:
- **Hosting**: £5-10/month (VPS)
- **OpenAI API**: £0.50-25/month (depending on volume)
- **Total**: £10-35/month

## How Many Accounts?

- **50-100 accounts**: Safe, check every hour
- **200-300 accounts**: Check every 2-3 hours
- **500+ accounts**: Check once per day

See [ban_prevention.md](ban_prevention.md) for details.

## What Gets Sent to Base44?

When an event is detected, this JSON is sent to your Base44 webhook:

```json
{
  "society_name": "UMSU Debating",
  "society_handle": "umsu_debating",
  "title": "Weekly Debate Night",
  "description": "Join us for an evening of lively debate...",
  "start_time": "2025-11-30T18:00:00Z",
  "location": "University Place, Room 2.1",
  "signup_url": "https://forms.gle/abc123",
  "image_url": "https://instagram.com/image.jpg",
  "status": "draft"
}
```

You review and approve these in Base44 before they go live.

## Important Notes

- ⚠️ **Use a dedicated Instagram account** (not your personal one)
- ⚠️ **Start with 10-20 societies** and monitor for a week
- ⚠️ **The scraper must run outside Base44** (Python code on a server)
- ✅ **Base44 handles everything else** (storage, display, tracking)

