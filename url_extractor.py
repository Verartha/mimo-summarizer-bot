"""
URL extraction module for MiMo Summarizer Bot.

Fetches article content from URLs and prepares it for summarization.
"""

import re
from typing import Optional

import httpx
from bs4 import BeautifulSoup


async def extract_article_text(url: str) -> Optional[str]:
    """Fetch a URL and extract the main article text content."""
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(url, headers={
                "User-Agent": "Mozilla/5.0 (compatible; MiMoSummarizerBot/1.0)"
            })
            response.raise_for_status()
    except (httpx.HTTPError, httpx.TimeoutException):
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove script, style, nav, footer elements
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()

    # Try to find article content
    article = soup.find("article")
    if article:
        text = article.get_text(separator="\n", strip=True)
    else:
        # Fallback: get main content or body
        main = soup.find("main") or soup.find("body")
        text = main.get_text(separator="\n", strip=True) if main else ""

    # Clean up whitespace
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    text = "\n".join(lines)

    # Limit to ~5000 chars to avoid token overflow
    if len(text) > 5000:
        text = text[:5000] + "\n\n[Content truncated for summarization]"

    return text if len(text) > 50 else None


def extract_urls(text: str) -> list[str]:
    """Extract URLs from a text message."""
    url_pattern = re.compile(
        r'https?://[^\s<>"{}|\\^`\[\]]+'
    )
    return url_pattern.findall(text)
