# Complete Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# Instagram Credentials (create a dedicated account!)
INSTAGRAM_USERNAME=your_scraper_account
INSTAGRAM_PASSWORD=your_password

# OpenAI API Key (get from https://platform.openai.com/api-keys)
OPENAI_API_KEY=sk-your-key-here

# Base44 Webhook URL (create this in Base44 first - see BASE44_CONNECTION.md)
BASE44_WEBHOOK_URL=https://your-app.base44.com/api/ingest-event
```

### 3. Add Societies to Monitor

Edit `config.py` and add societies:

```python
SOCIETIES = [
    {"name": "UMSU Debating", "handle": "umsu_debating"},
    {"name": "CompSoc", "handle": "uom_compsoc"},
    {"name": "AI Society", "handle": "uom_ai_society"},
    # Add more...
]
```

### 4. Test Run

```bash
python main.py
```

This will:
- Log into Instagram
- Fetch latest posts from all societies
- Extract events using LLM
- Send events to Base44 webhook

### 5. Set Up Base44 (See BASE44_CONNECTION.md)

You need to:
1. Create a webhook endpoint in Base44
2. Create an `events` table in Base44
3. Set up admin dashboard to review events
4. Set up public events page

## Running Continuously

### Option 1: Use the Scheduler (Simple, Recommended)

```bash
python scheduler.py
```

This runs the scraper **three times per day** (every 8 hours).
That cadence is a good balance between:
- Keeping events reasonably fresh
- Avoiding Instagram rate-limit / ban risk
- Keeping OpenAI and network costs under control

### Option 2: Use Cron (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add this line (runs three times per day: midnight, 8am, 4pm)
0 0,8,16 * * * cd /path/to/manchester-societies-scraper && /usr/bin/python3 main.py >> scraper.log 2>&1
```

### Option 3: Deploy to Server

See `DEPLOYMENT.md` for hosting options.

## Budget Breakdown

With £100 budget:

- **Hosting (VPS)**: £5-10/month
- **OpenAI API**: 
  - ~£0.01-0.05 per event extraction
  - 50 events/month = £0.50-2.50
  - 500 events/month = £5-25
- **Total**: £10-35/month

**You have enough budget for 2-3 months of operation!**

## Troubleshooting

### "LoginRequiredException"
- Your Instagram session expired
- Delete the session file and re-run (it will re-login)
- Session file: `{username}.session`

### "ProfileNotExistsException"
- The Instagram handle doesn't exist
- Check spelling in `config.py`

### Base44 webhook returns 404
- Check the URL in `.env`
- Make sure you created the webhook endpoint in Base44

### No events being found
- Check logs - are posts being fetched?
- LLM might be too strict (confidence threshold)
- Check `llm_extractor.py` - lower confidence threshold if needed

## Next Steps

1. ✅ Set up Base44 webhook
2. ✅ Test with 5-10 societies
3. ✅ Monitor for 1 week
4. ✅ Gradually add more societies
5. ✅ Set up click tracking in Base44

