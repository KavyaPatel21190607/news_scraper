# News Headlines Scraper

Simple Python scraper that collects top headlines from a public news website and saves them to a `.txt` file.

**Files Added:**
- `news_scraper.py`: The scraper script
- `requirements.txt`: Python dependencies
- `headlines.txt`: Sample output (created/updated when you run the script)

**Requirements:**
- Python 3.8+ (3.11 recommended)
- Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

**Usage:**

```powershell
# Default run (scrapes https://www.reuters.com and writes to headlines.txt)
python .\news_scraper.py

# Specify a different URL and output file
python .\news_scraper.py --url https://www.bbc.com/news --output bbc_headlines.txt --limit 40
```

**Notes & Tips:**
- The script looks for `h1`, `h2`, `h3`, and the page `title` tags. Some sites structure headlines differently — if you need site-specific scraping, I can add rules for that site.
- Be respectful of site `robots.txt` and rate limits. This script is for small-scale, personal use/demos.
