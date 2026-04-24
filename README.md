# LinkedIn Profile Scraper & AI Summarizer

A Python module that scrapes LinkedIn profiles, discovers linked social accounts (GitHub, Twitter, portfolio sites), and generates AI-powered summaries using Google Gemini — built for the **VR Semester Project**.

## 🏗️ Architecture

```
LinkedIn URL Input
       │
       ▼
┌──────────────────────────────┐
│   3-Strategy Fallback Chain  │
│                              │
│  1. linkedin-api library     │ ← Primary (internal API)
│  2. Playwright browser       │ ← Fallback (headless browser)
│  3. Proxycurl REST API       │ ← Backup (paid, reliable)
└──────────────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│   GitHub REST API Scraper    │ ← If GitHub URL found
│   Extra Links Collector      │ ← Twitter, Instagram, etc.
└──────────────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│   Gemini 2.0 Flash AI       │ ← 2-3 sentence summary
└──────────────────────────────┘
       │
       ▼
   Structured JSON Output
```

## 📦 Setup

### 1. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Install Playwright Browser
```bash
python -m playwright install chromium
```

### 4. Configure Environment
```bash
copy .env.example .env
```

Edit `.env` and fill in your values:

| Variable | Required? | How to Get |
|----------|-----------|------------|
| `LINKEDIN_EMAIL` | ✅ Yes | Your **burner** LinkedIn account email |
| `LINKEDIN_PASSWORD` | ✅ Yes | Your **burner** LinkedIn account password |
| `LINKEDIN_COOKIE_LI_AT` | ✅ Yes | Chrome → F12 → Application → Cookies → linkedin.com → `li_at` |
| `GEMINI_API_KEY` | ✅ Yes | Free from [aistudio.google.com](https://aistudio.google.com) |
| `PROXYCURL_API_KEY` | 🟡 Optional | Free trial at [nubela.co/proxycurl](https://nubela.co/proxycurl) |
| `GITHUB_TOKEN` | 🟡 Optional | [github.com/settings/tokens](https://github.com/settings/tokens) |

> ⚠️ **NEVER use your personal LinkedIn account!** Create a throwaway/burner account for scraping.

## 🚀 Usage

### Quick Test
```bash
python test_scraper.py "https://linkedin.com/in/some-profile"
```

### Run as API Server
```bash
python server.py
```

Then call the API:
```bash
curl -X POST http://localhost:8000/api/scrape \
  -H "Content-Type: application/json" \
  -d '{"linkedin_url": "https://linkedin.com/in/some-profile"}'
```

### Swagger Docs
Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser.

## 📋 Output JSON Structure

```json
{
  "name": "John Doe",
  "headline": "Software Engineer at Google",
  "education": "BS Computer Science — MIT (2020)",
  "experience": "Software Engineer at Google; Intern at Meta",
  "skills": ["Python", "Machine Learning", "React", "AWS", "Docker"],
  "github_url": "https://github.com/johndoe",
  "github_repos": [
    {"name": "awesome-project", "description": "A cool project", "language": "Python"}
  ],
  "github_bio": "Building cool things",
  "github_languages": ["Python", "JavaScript", "TypeScript"],
  "extra_links": [
    {"platform": "twitter", "url": "https://twitter.com/johndoe", "title": "John Doe", "description": "..."}
  ],
  "raw_about": "Full about section text...",
  "summary": "John Doe is a Software Engineer at Google specializing in ML and Python. He holds a BS in CS from MIT and maintains several open-source projects on GitHub.",
  "linkedin_url": "https://linkedin.com/in/johndoe",
  "scrape_strategy_used": "linkedin-api (Strategy 1)",
  "errors": []
}
```

## 🔧 How to Get Your LinkedIn Cookie (li_at)

1. Open **Chrome** and log into LinkedIn with your **burner account**
2. Press **F12** to open Developer Tools
3. Go to **Application** tab → **Cookies** → **https://www.linkedin.com**
4. Find the cookie named `li_at`
5. Copy its **Value** (it's a long alphanumeric string)
6. Paste it into your `.env` file as `LINKEDIN_COOKIE_LI_AT=...`

## 📁 Project Structure

```
├── config/
│   ├── __init__.py
│   └── settings.py              # Environment config loader
├── scrapers/
│   ├── __init__.py
│   ├── linkedin_api_scraper.py  # Strategy 1: linkedin-api library
│   ├── linkedin_playwright.py   # Strategy 2: Playwright headless
│   ├── linkedin_proxycurl.py    # Strategy 3: Proxycurl API
│   ├── github_scraper.py        # GitHub REST API scraper
│   └── extras_scraper.py        # Twitter/Instagram/portfolio collector
├── ai/
│   ├── __init__.py
│   └── summarizer.py            # Gemini AI summarization
├── orchestrator.py              # Main pipeline (ties everything together)
├── server.py                    # FastAPI endpoint
├── models.py                    # Pydantic data models
├── test_scraper.py              # Manual test script
├── requirements.txt             # Dependencies
├── .env.example                 # Environment template
└── README.md                    # This file
```

## 🛡️ Error Resilience

The module is designed to **never fully crash**:
- If Strategy 1 fails → falls back to Strategy 2
- If Strategy 2 fails → falls back to Strategy 3
- If GitHub scraping fails → returns profile without GitHub data
- If AI summarization fails → returns a graceful error message
- All errors are collected and returned in the `errors` array
