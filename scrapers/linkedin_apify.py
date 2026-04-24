"""
Strategy 3 — Apify LinkedIn Profile Scraper
Uses Apify's managed scrapers (harvestapi/linkedin-profile-scraper).
Reliable fallback with $5/month free credits.
"""

import logging
import requests
from typing import Optional

from config.settings import APIFY_API_TOKEN, SKILLS_LIMIT
from models import LinkedInData

logger = logging.getLogger(__name__)

# Stable community actor that allows API access on free plans
ACTOR_ID = "harvestapi/linkedin-profile-scraper"

def scrape_linkedin_apify(linkedin_url: str) -> LinkedInData:
    """
    Scrape a LinkedIn profile using the Apify API.
    
    Args:
        linkedin_url: Full LinkedIn profile URL
        
    Returns:
        LinkedInData with extracted fields
    """
    if not APIFY_API_TOKEN:
        raise ValueError(
            "APIFY_API_TOKEN not set in .env. "
            "Get a free token at https://apify.com"
        )
    
    logger.info(f"[Strategy 3] Apify API call for: {linkedin_url}")
    
    # Apify run-sync endpoint: runs the actor and returns the dataset items in one go
    # Use ~ instead of / for the Actor ID in the URL
    actor_id_url = ACTOR_ID.replace("/", "~")
    api_url = f"https://api.apify.com/v2/acts/{actor_id_url}/run-sync-get-dataset-items"
    
    # HarvestAPI uses 'urls' as the key for profile links
    payload = {
        "urls": [linkedin_url],
    }
    
    try:
        response = requests.post(
            api_url,
            json=payload,
            params={"token": APIFY_API_TOKEN},
            timeout=180,  # Scraping can take a while
        )
        
        if response.status_code not in [200, 201]:
            error_msg = f"Apify API request failed: {response.status_code}"
            try:
                error_body = response.json()
                error_msg += f" - {error_body}"
            except:
                error_msg += f" - {response.text}"
            raise Exception(error_msg)
            
        results = response.json()
        
        if not results or not isinstance(results, list):
            logger.warning("  Apify returned no results")
            return LinkedInData()
            
        profile = results[0]
        
    except requests.exceptions.RequestException as e:
        raise Exception(f"Apify API request failed: {e}")
    
    # ── Parse response ───────────────────────────────────────────
    # HarvestAPI fields
    full_name = profile.get("fullName") or profile.get("name")
    if not full_name:
        first = profile.get("firstName", "")
        last = profile.get("lastName", "")
        full_name = f"{first} {last}".strip() or None
        
    headline = profile.get("headline") or profile.get("occupation")
    raw_about = profile.get("about") or profile.get("summary")
    
    # Education
    education_parts = []
    for edu in (profile.get("education", []) or [])[:3]:
        school = edu.get("schoolName") or edu.get("school", "")
        degree = edu.get("degreeName") or edu.get("degree", "")
        field = edu.get("fieldOfStudy", "")
        entry = f"{degree} in {field}" if degree and field else (degree or field)
        if school:
            entry = f"{entry} — {school}" if entry else school
        if entry:
            education_parts.append(entry)
    education = "; ".join(education_parts) if education_parts else None
    
    # Experience
    experience_parts = []
    for exp in (profile.get("experience", []) or [])[:3]:
        title = exp.get("title", "")
        company = exp.get("companyName") or exp.get("company", "")
        entry = f"{title} at {company}" if title and company else (title or company)
        if entry:
            experience_parts.append(entry)
    experience = "; ".join(experience_parts) if experience_parts else None
    
    # Skills
    skills = []
    skills_source = profile.get("skills", [])
    if isinstance(skills_source, list):
        for s in skills_source[:SKILLS_LIMIT]:
            if isinstance(s, str):
                skills.append(s)
            elif isinstance(s, dict):
                skills.append(s.get("name") or s.get("skill") or str(s))
            
    # Links
    github_url = profile.get("githubUrl")
    twitter_url = profile.get("twitterUrl")
    websites = profile.get("websites", [])
    if not isinstance(websites, list):
        websites = []
    
    # If not found directly, scan websites
    if not github_url or not twitter_url:
        for url in websites:
            if not isinstance(url, str): continue
            if "github.com" in url.lower() and not github_url:
                github_url = url
            if ("twitter.com" in url.lower() or "x.com" in url.lower()) and not twitter_url:
                twitter_url = url

    result = LinkedInData(
        name=full_name,
        headline=headline,
        education=education,
        experience=experience,
        skills=skills,
        raw_about=raw_about,
        github_url=github_url,
        websites=websites,
        twitter_url=twitter_url,
    )
    
    logger.info(f"  [Strategy 3] SUCCESS — scraped {full_name}")
    return result
