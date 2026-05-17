"""
Tests for MiMo Summarizer Bot.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from url_extractor import extract_urls, extract_article_text


class TestExtractUrls:
    """Test URL extraction from text."""

    def test_single_url(self):
        text = "Check this article https://example.com/article"
        urls = extract_urls(text)
        assert urls == ["https://example.com/article"]

    def test_multiple_urls(self):
        text = "See https://a.com and https://b.com/path"
        urls = extract_urls(text)
        assert len(urls) == 2

    def test_no_urls(self):
        text = "This is plain text without any links"
        urls = extract_urls(text)
        assert urls == []

    def test_url_with_params(self):
        text = "Visit https://example.com/page?id=123&lang=en"
        urls = extract_urls(text)
        assert "https://example.com/page?id=123&lang=en" in urls[0]


class TestExtractArticleText:
    """Test article text extraction from URLs."""

    @pytest.mark.asyncio
    async def test_returns_none_on_timeout(self):
        with patch("url_extractor.httpx.AsyncClient") as mock_client:
            import httpx
            mock_client.return_value.__aenter__ = AsyncMock(
                side_effect=httpx.TimeoutException("timeout")
            )
            result = await extract_article_text("https://example.com")
            assert result is None

    @pytest.mark.asyncio
    async def test_returns_none_for_short_content(self):
        with patch("url_extractor.httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.text = "<html><body>Hi</body></html>"
            mock_response.raise_for_status = MagicMock()

            mock_instance = AsyncMock()
            mock_instance.get.return_value = mock_response
            mock_client.return_value.__aenter__.return_value = mock_instance

            result = await extract_article_text("https://example.com")
            assert result is None
