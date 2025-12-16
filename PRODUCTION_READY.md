# Production Ready: Full Scraper Setup

## ✅ What's Been Implemented

### 1. Duplicate Event Detection
- **Criteria**: Same society + same title + same location + same date (within 24h)
- **How it works**: Creates a fingerprint hash of normalized event data
- **Result**: Duplicate events are detected and skipped (won't send to Base44 twice)

### 2. All 690 Societies Enabled
- Config now uses all scraped societies from `societies_instagram.py`
- Ready to process all University of Manchester societies

### 3. Headless Mode Enabled
- Browser runs in background (no visible window)
- Perfect for production and scheduled runs

## ⏱️ Performance & Timing

### Estimated Runtime
- **690 societies** × **~29 seconds per account** = **~5.6 hours** per full run
- This is safe and human-like (prevents rate limiting)

### Breakdown per account:
- 15-25 seconds delay between accounts (human-like)
- ~3 seconds per post (3 posts max per account)
- Total: ~29 seconds per society

### Why it's safe:
- ✅ Human-like delays prevent Instagram rate limiting
- ✅ Processes max 3 posts per account (not overwhelming)
- ✅ Only looks at last 24 hours of posts
- ✅ Runs 3x per day (every 8 hours) - spreads load

## 💻 Laptop Requirements

### Does your laptop need to be open?

**Short answer**: Yes, the laptop needs to be ON, but it can run in the background.

**Options:**

1. **Laptop stays on** (simplest)
   - Run `scheduler.py` 
   - Laptop can sleep? **No** - needs to stay awake
   - Can close the lid? **No** - needs to stay awake
   - Can use laptop normally? **Yes** - runs in background (headless mode)

2. **Use a server/cloud** (best for 24/7)
   - Deploy to AWS EC2, Google Cloud, DigitalOcean
   - Runs 24/7 without your laptop
   - Cost: ~$5-10/month for small instance

3. **Use a Raspberry Pi** (cheap alternative)
   - Leave it running 24/7
   - Cost: ~$50 one-time

### Current Setup (Laptop)
- ✅ Headless mode enabled (no visible browser)
- ✅ Runs in background
- ✅ You can use laptop normally
- ⚠️ Laptop must stay ON and awake

## 🚀 How to Run

### Option 1: One-time run (test)
```bash
python3 main.py
```

### Option 2: Scheduled (3x per day)
```bash
python3 scheduler.py
```
This will:
- Run immediately
- Then every 8 hours (8am, 4pm, midnight)
- Keep running until you stop it (Ctrl+C)

### Option 3: Background process (keeps running)
```bash
nohup python3 scheduler.py > scraper.log 2>&1 &
```
This runs in background even if you close terminal.

## 📊 What to Expect

### First Run (690 societies)
- **Time**: ~5.6 hours
- **Posts found**: ~500-2000 (depends on activity)
- **Events detected**: ~50-200 (depends on event frequency)
- **Duplicates skipped**: Automatically handled

### Subsequent Runs (every 8 hours)
- **Time**: ~5.6 hours each
- **New posts only**: Skips already-processed posts
- **New events only**: Skips duplicate events

## 🔍 Monitoring

### Check logs
```bash
# If running in background
tail -f scraper.log

# If running in foreground
# Logs appear in terminal
```

### Check database stats
The scraper prints stats at the end of each run:
- Total posts processed
- Events found
- Events sent to Base44

## ⚠️ Important Notes

1. **Internet connection**: Must stay connected for ~5.6 hours
2. **Laptop power**: Keep plugged in or ensure battery lasts 6+ hours
3. **Instagram account**: Using your account - don't log out on phone/other devices during runs
4. **Rate limiting**: Current delays are safe, but if Instagram flags you, increase delays in `instagram_scraper_selenium.py`

## 🎯 Next Steps

1. **Test with small batch first** (optional):
   - Temporarily set `SOCIETIES = [{"name": "Test", "handle": "uom_acctsoc"}]` in `config.py`
   - Run once to verify everything works

2. **Start full production**:
   - Config is already set to all 690 societies
   - Run `python3 scheduler.py`
   - Let it run for first full cycle (~5.6 hours)

3. **Monitor first run**:
   - Watch logs to ensure no errors
   - Check Base44 to see events coming in
   - Verify duplicate detection is working

## 🔧 Troubleshooting

### If scraper stops:
- Check internet connection
- Check Instagram login (might need to re-login)
- Check logs for errors

### If rate limited:
- Increase delays in `instagram_scraper_selenium.py`
- Reduce `max_posts` from 3 to 2
- Wait 24 hours before retrying

### If laptop goes to sleep:
- Disable sleep: System Settings → Energy Saver → Prevent computer from sleeping
- Or use `caffeinate` on Mac: `caffeinate -i python3 scheduler.py`


