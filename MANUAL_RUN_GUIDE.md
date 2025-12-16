# Manual Nightly Run Guide

## 🛡️ Safety Features (Anti-Ban Protection)

The scraper is now configured with **maximum safety** to avoid Instagram bans:

1. **Reduced posts per account**: 2 posts max (down from 3)
2. **Longer delays**: 20-35 seconds between accounts (up from 15-25)
3. **Longer post delays**: 4-8 seconds between posts (up from 3-6)
4. **Periodic breaks**: Every 50 accounts, takes a 60-90 second break
5. **Human-like behavior**: Random delays, natural scrolling, character-by-character typing

## ⏱️ Time Estimate

- **Total time**: ~6.5-7 hours for all 690 societies
- **Fits in**: Your 7-hour sleep window ✅
- **Safety margin**: Optimized to fit comfortably

## 🚀 How to Run Manually Every Night

### Step 1: Before You Sleep

1. **Open Terminal** (or keep it open)

2. **Navigate to project folder**:
   ```bash
   cd /Users/vedaantk/manchester-societies-scraper
   ```

3. **Start the scraper**:
   ```bash
   python3 main.py
   ```

4. **Let it run** - it will:
   - Open browser in headless mode (invisible)
   - Log into Instagram
   - Process all 690 societies
   - Take ~6.2 hours
   - Close automatically when done

### Step 2: Before Starting

**Checklist:**
- ✅ Laptop is plugged in (6+ hour run)
- ✅ Internet is connected
- ✅ Laptop won't sleep (disable sleep mode)
- ✅ Instagram account is logged in (don't log out on phone)
- ✅ Terminal is open and ready

### Step 3: Disable Sleep Mode (Important!)

**On Mac:**
```bash
# Prevent sleep while running (run this before starting scraper)
caffeinate -i python3 main.py
```

**Or manually:**
- System Settings → Energy Saver → Prevent computer from sleeping
- Or: System Settings → Lock Screen → Never (for display)

### Step 4: Monitor (Optional)

You can check progress by:
- Watching terminal output (logs appear in real-time)
- Checking `scraper.db` file size (grows as it processes)
- Looking at logs for "Processing @handle..." messages

## 📊 What Happens During Run

1. **Login** (~30 seconds)
2. **Process 690 societies**:
   - Each society: ~30 seconds
   - Every 50 societies: 60-90 second break
   - Total: ~6.2 hours
3. **Analyze posts with LLM** (~$0.06 cost)
4. **Send events to Base44**
5. **Save to database**

## 🛑 If Something Goes Wrong

### Scraper stops early:
- Check terminal for error messages
- Check internet connection
- Check if Instagram logged you out
- Restart: `python3 main.py` (it will skip already-processed posts)

### Laptop goes to sleep:
- Wake it up
- Check if scraper is still running
- If stopped, restart: `python3 main.py`

### Instagram rate limit warning:
- Stop the scraper (Ctrl+C)
- Wait 24 hours
- Increase delays in `instagram_scraper_selenium.py` if needed

## 💡 Pro Tips

1. **First run**: Test with a few societies first to make sure everything works
   - Temporarily edit `config.py`: `SOCIETIES = [{"name": "Test", "handle": "uom_acctsoc"}]`
   - Run once, verify it works, then restore full list

2. **Background run**: Run in background so you can close terminal:
   ```bash
   nohup python3 main.py > scraper.log 2>&1 &
   ```
   Check progress: `tail -f scraper.log`

3. **Morning check**: When you wake up, check:
   - Terminal/logs for completion message
   - Base44 dashboard for new events
   - Database stats (printed at end of run)

## 📈 Expected Results

**Per run:**
- Posts processed: ~400-800
- Events detected: ~50-150
- Events sent to Base44: ~50-150
- Duplicates skipped: Automatically handled
- Cost: ~$0.06 (6 cents)

## ⚙️ Current Safety Settings

- **Max posts per account**: 2
- **Delay between accounts**: 18-30 seconds (random)
- **Delay between posts**: 3-6 seconds (random)
- **Long breaks**: Every 50 accounts (60-90 seconds)
- **Headless mode**: Enabled (invisible browser)
- **Human-like behavior**: All enabled

**Optimized to fit in 7-hour window while maintaining maximum safety**

These settings are **very conservative** and should prevent bans while still processing all societies efficiently.

## 🎯 Quick Start Command

```bash
cd /Users/vedaantk/manchester-societies-scraper && caffeinate -i python3 main.py
```

This:
- Prevents sleep
- Runs the scraper
- Processes all 690 societies
- Takes ~6.2 hours
- Fits in your 7-hour sleep window

