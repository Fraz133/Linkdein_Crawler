import logging
import sys
from scrapers.linkedin_apify import scrape_linkedin_apify

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s │ %(levelname)-7s │ %(message)s",
)

def test_apify(url: str):
    print(f"Testing Apify scraper with URL: {url}")
    try:
        data = scrape_linkedin_apify(url)
        print("\n--- RESULTS ---")
        print(f"Name:       {data.name}")
        print(f"Headline:   {data.headline}")
        print(f"Skills:     {len(data.skills)}")
        print(f"Experience: {data.experience[:100] if data.experience else 'N/A'}...")
        print(f"Education:  {data.education[:100] if data.education else 'N/A'}...")
        print(f"GitHub:     {data.github_url}")
        print("----------------")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    test_url = "https://www.linkedin.com/in/reidhoffman/"
    if len(sys.argv) > 1:
        test_url = sys.argv[1]
    test_apify(test_url)
