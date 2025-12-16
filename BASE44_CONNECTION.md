# How This Connects to Base44 - Plain Explanation

## Can You Build This All in Base44?

**Short answer: Partially, but not the scraper itself.**

### What Base44 CAN Do:
✅ **Receive data** - Base44 can create a webhook/API endpoint that receives HTTP POST requests  
✅ **Store events** - Base44 has a database where you can store event data  
✅ **Display events** - Base44 can build your events page/feed  
✅ **Admin dashboard** - You can review/approve events in Base44  
✅ **Track clicks** - Base44 can track when users click signup links  

### What Base44 CANNOT Do:
❌ **Scrape Instagram** - Base44 is a no-code platform, but scraping Instagram requires:
   - Python code running on a server
   - Handling Instagram's login/session management
   - Rate limiting and ban prevention
   - This MUST run outside Base44

## The Architecture (How It Works)

```
┌─────────────────┐
│  Instagram      │
│  (Society Posts)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Python Scraper │  ← This runs on YOUR server/VPS (not in Base44)
│  (This code)     │     - Checks Instagram every 30-60 minutes
│                 │     - Uses LLM to extract event details
│                 │     - Sends data to Base44
└────────┬────────┘
         │
         │ HTTP POST
         │ (JSON data)
         ▼
┌─────────────────┐
│  Base44 Webhook │  ← This IS in Base44
│  /api/ingest    │     - Receives event data
│                 │     - Stores as "draft" event
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Base44 Database│  ← This IS in Base44
│  (Events table) │     - Stores all events
│                 │     - Status: draft/approved/rejected
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Base44 Events  │  ← This IS in Base44
│  Page/Feed      │     - Shows approved events
│                 │     - Users can click signup links
└─────────────────┘
```

## Step-by-Step: Setting Up Base44

### Step 1: Create a Webhook Endpoint in Base44

In your Base44 app:

1. **Create a new API endpoint** (or "webhook"):
   - Path: `/api/ingest-event` or `/webhook/instagram-events`
   - Method: `POST`
   - This will receive JSON data from the scraper

2. **Create your data model/table** in Base44:
   - Table name: `events` (or `society_events`)
   - Fields:
     - `society_name` (text)
     - `society_handle` (text)
     - `title` (text)
     - `description` (text, long)
     - `start_time` (datetime)
     - `end_time` (datetime, optional)
     - `location` (text, optional)
     - `signup_url` (url, optional)
     - `image_url` (url)
     - `instagram_post_url` (url)
     - `raw_caption` (text, long) - for your reference
     - `status` (text) - values: "draft", "approved", "rejected"
     - `created_at` (datetime, auto)

3. **In the webhook handler**, write logic like:
   ```
   When POST /api/ingest-event receives data:
   1. Create new row in "events" table
   2. Set status = "draft"
   3. Store all the fields from the JSON payload
   4. Return success response
   ```

4. **Get the webhook URL**:
   - Base44 will give you a URL like: `https://your-app.base44.com/api/ingest-event`
   - Copy this URL
   - Put it in your `.env` file as `BASE44_WEBHOOK_URL`

### Step 2: Create Admin Dashboard in Base44

1. **Create a page** called "Event Review" or "Pending Events"
2. **Add a list/table component** that shows:
   - All events where `status = "draft"`
   - Display: title, society, image, description, date
3. **Add action buttons**:
   - "Approve" → sets `status = "approved"`
   - "Reject" → sets `status = "rejected"`
   - "Edit" → opens edit form, then approve

### Step 3: Create Public Events Page

1. **Create your events page** (the one users see)
2. **Add a list/feed component** that shows:
   - All events where `status = "approved"` AND `start_time >= today`
   - Display: image, title, description, date, location, signup button
3. **For signup links**:
   - Instead of direct link, use: `/events/{event_id}/signup`
   - This route logs the click, then redirects to the actual signup URL
   - (This is how you track clicks)

### Step 4: Run the Scraper

The Python scraper (this code) runs on your computer or a server:

1. **On your computer** (for testing):
   ```bash
   python main.py
   ```

2. **On a server** (for production):
   - Deploy to a VPS (DigitalOcean, Linode, etc.) - ~£5-10/month
   - Or use a serverless function (AWS Lambda, Railway, etc.)
   - Set up a cron job to run every 30-60 minutes

## What Gets Sent to Base44?

When the scraper finds an event, it sends this JSON to your Base44 webhook:

```json
{
  "society_name": "UMSU Debating",
  "society_handle": "umsu_debating",
  "title": "Weekly Debate Night",
  "description": "Join us for an evening of lively debate...",
  "start_time": "2025-11-30T18:00:00Z",
  "end_time": null,
  "location": "University Place, Room 2.1",
  "signup_url": "https://forms.gle/abc123",
  "image_url": "https://instagram.com/image.jpg",
  "instagram_post_url": "https://instagram.com/p/xyz",
  "raw_caption": "Full original caption text...",
  "status": "draft"
}
```

Base44 receives this and creates a new row in your `events` table.

## Summary

- **Scraper** = Runs outside Base44 (Python code on a server)
- **Base44** = Receives data, stores it, displays it, tracks clicks
- **Connection** = HTTP POST request (webhook) from scraper → Base44

You CANNOT build the scraper inside Base44, but you CAN build everything else (receiving, storing, displaying, tracking) in Base44.

