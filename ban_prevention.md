# Instagram Ban Prevention Guide

## Why Accounts Get Banned

Instagram detects automated behavior and can:
- **Temporary block** (24-48 hours) - "Try again later"
- **Permanent ban** - Account disabled
- **Shadow ban** - Your account works but posts get no visibility

## Our Strategy (Built Into the Code)

### 1. **Use a Dedicated Account**
- ❌ DON'T use your personal Instagram account
- ✅ DO create a new account just for scraping
- ✅ Use a real email, add a profile picture, follow a few accounts
- ✅ Let it "age" for a few days before heavy scraping

### 2. **Conservative Rate Limiting**
The code already implements:
- **2-5 seconds** delay between posts from same account
- **10-20 seconds** delay between different accounts
- **Only fetches last 5 posts** (not entire history)
- **Only checks last 24 hours** of posts

### 3. **Session Management**
- Uses `instaloader` which handles login properly
- Saves session to avoid re-logging in (reduces suspicious activity)
- Session file is saved locally (don't commit to git!)

### 4. **How Many Accounts Can You Handle?**

**Conservative estimate:**
- **50-100 accounts** if you check once per hour
- **200-300 accounts** if you check once every 2-3 hours
- **500+ accounts** if you check once per day

**Formula:**
- Each account check: ~30 seconds (fetch 5 posts + delays)
- 50 accounts × 30 seconds = 25 minutes per run
- If you run every hour, that's 50 checks/hour = safe
- If you run every 30 minutes, that's 100 checks/hour = still safe

**Start small:**
- Begin with 10-20 accounts
- Monitor for 1 week
- If no issues, gradually add more

### 5. **Warning Signs**

Watch for these in logs:
- `LoginRequiredException` - Session expired (normal, just re-login)
- `429 Too Many Requests` - Slow down!
- `Please wait a few minutes before you try again` - You're being rate limited
- Account suddenly can't access profiles - Possible shadow ban

### 6. **If You Get Banned**

**Temporary block:**
- Stop scraping for 24-48 hours
- Use the account normally (browse, like posts)
- Resume with even slower rate limiting

**Permanent ban:**
- Account is lost
- Create new account, wait a few days
- Use different IP if possible
- Resume with very conservative limits

## Best Practices

1. **Run during off-peak hours** (late night UK time)
2. **Don't run 24/7** - Give it breaks (e.g., run every 2 hours, not every 30 minutes)
3. **Monitor logs** - Check for errors/warnings
4. **Use residential IP** - If deploying to server, avoid datacenter IPs (use home internet or residential proxy)
5. **Don't scrape from multiple IPs** - Stick to one location

## Budget-Friendly Hosting Options

With £100 budget:

### Option 1: VPS (Recommended)
- **DigitalOcean Droplet**: £4-6/month (basic)
- **Linode**: £4-5/month
- **Hetzner**: €4-5/month (very cheap)
- Run 24/7, full control

### Option 2: Serverless (Cheaper but more complex)
- **Railway**: Free tier, then ~£5/month
- **Render**: Free tier available
- **Fly.io**: Free tier, then pay-as-you-go

### Option 3: Your Own Computer
- ✅ Free
- ❌ Must stay on 24/7
- ❌ Uses your home IP (fine for small scale)

## Cost Breakdown

- **Hosting**: £5-10/month
- **OpenAI API**: ~£0.01-0.05 per event extraction
  - If 50 events/month = £0.50-2.50
  - If 500 events/month = £5-25
- **Total**: £10-35/month (well within £100 budget)

## Recommended Schedule

For 50-100 accounts:
- **Run every 60 minutes** (24 times/day)
- Each run takes ~30-60 minutes
- Total: ~720-1440 account checks/day
- This is **very safe** and unlikely to trigger bans

For 200+ accounts:
- **Run every 2-3 hours** (8-12 times/day)
- Or split into batches (check 50 accounts every hour)

