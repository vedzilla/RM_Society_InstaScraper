# Setting Up for Manchester Metropolitan University (MMU)

This guide explains how to adapt the scraper for MMU societies.

## Step 1: Scrape MMU Societies

1. **Find MMU's student union societies page** (similar to UoM's)
2. **Run the society scraper:**
   ```bash
   python scrape_societies.py
   ```
   This will:
   - Navigate to the MMU societies page
   - Click "Load More" to get all societies
   - Extract society names and Instagram handles
   - Save to `societies_instagram.py`

3. **Update the scraper** if MMU's page structure differs from UoM's:
   - Edit `scrape_societies.py` to match MMU's HTML structure
   - Update CSS selectors if needed

## Step 2: Update Configuration

1. **Review the scraped data:**
   ```bash
   # Check how many societies were found
   python -c "from societies_instagram import SOCIETIES; print(f'Found {len(SOCIETIES)} societies')"
   ```

2. **Filter valid Instagram handles:**
   The `config.py` already filters out invalid handles automatically.

3. **Test with a small subset first:**
   ```python
   # In config.py, uncomment and modify:
   SOCIETIES = SOCIETIES[0:10]  # Test with first 10 societies
   ```

## Step 3: Test Run

```bash
# Run a test with a few societies
python main.py
```

Monitor the output to ensure:
- ✅ Instagram login works
- ✅ Societies are being scraped correctly
- ✅ Events are being detected
- ✅ Base44 webhook is receiving data

## Step 4: Full Production Run

Once testing is successful:

1. **Remove the test limit in `config.py`:**
   ```python
   # Comment out or remove the test line:
   # SOCIETIES = SOCIETIES[0:10]
   ```

2. **Run the full scraper:**
   ```bash
   # Manual run (recommended for first time)
   python main.py
   
   # Or use scheduler for automated runs
   python scheduler.py
   ```

## Differences from UoM Setup

- **Different student union website**: Update `scrape_societies.py` with MMU's URL
- **Different society structure**: May need to adjust selectors in the scraper
- **Same Instagram scraping**: The Instagram scraper (`instagram_scraper_selenium.py`) works the same way
- **Same Base44 integration**: No changes needed to `base44_client.py`

## Troubleshooting

- **No societies found**: Check the HTML structure of MMU's page and update selectors
- **Instagram rate limiting**: Start with fewer societies and increase gradually
- **Events not detected**: Check LLM extraction logs in the output

## Notes

- The database (`scraper.db`) is separate per university - you can run both UoM and MMU scrapers in different directories
- Or modify the database path in `database.py` to use separate databases

