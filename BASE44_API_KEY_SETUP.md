# Base44 API Key Setup

## Generated API Key

Base44 is asking for an `EVENTS_WEBHOOK_API_KEY`. 

**⚠️ IMPORTANT: Generate your own secure API key and add it to your `.env` file. Do NOT commit API keys to Git!**

## Setup Steps

### 1. Generate an API Key
Generate a secure random API key (you can use a password generator or run: `python -c "import secrets; print(secrets.token_urlsafe(32))"`)

### 2. Add API Key to Base44
- In Base44, paste your generated API key into the `EVENTS_WEBHOOK_API_KEY` field
- Click "Submit Secrets"

### 3. Add API Key to Your Scraper
Add this to your `.env` file (DO NOT commit this file):

```bash
BASE44_API_KEY=your_generated_api_key_here
```

### 3. Verify Header Name
The scraper currently sends the API key in the `X-API-Key` header. If Base44 expects a different header name (like `Authorization` or `API-Key`), you may need to update `base44_client.py`.

To check what header Base44 expects:
- Look at Base44's webhook documentation
- Or test with the current setup and adjust if needed

### 4. Test the Connection
Once Base44 provides the webhook URL, add it to your `.env`:

```bash
BASE44_WEBHOOK_URL=https://your-app.base44.com/api/ingest-event
```

Then test by running:
```bash
python main.py
```

## Current Implementation

The `base44_client.py` now:
- Accepts an `api_key` parameter
- Sends it in the `X-API-Key` header
- Falls back gracefully if no API key is provided

If Base44 uses a different header name, update line 50 in `base44_client.py`:
```python
headers["X-API-Key"] = self.api_key  # Change this if needed
```

Common alternatives:
- `headers["Authorization"] = f"Bearer {self.api_key}"`
- `headers["API-Key"] = self.api_key`
- `headers["X-Events-Webhook-Api-Key"] = self.api_key`

