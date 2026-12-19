import pytest
from ops.scrape import WebScraper
from bs4 import BeautifulSoup
from pathlib import Path
import json

@pytest.fixture
def scraper():
    return WebScraper("https://example.com")


#TESTS

#_extract_emails function tests
def test_extract_emails(scraper):
    html = "Contact us at test@example.com and admin@mail.com"
    scraper._extract_emails(html)

    assert "test@example.com" in scraper.emails
    assert "admin@mail.com" in scraper.emails
    assert len(scraper.emails) == 2

#_extract_links function tests
def test_extract_links(scraper):
    html = """
    <a href="https://google.com">Google</a>
    <a href="https://example.com">Example</a>
    <a href="/some/relative/link">Relative</a>
    """
    soup = BeautifulSoup(html, "html.parser")

    scraper._extract_links(soup)

    assert "https://google.com" in scraper.links
    assert "https://example.com" in scraper.links
    assert "/some/relative/link" not in scraper.links

#_extract_metadata function tests
def test_extract_metadata(scraper):
    html = """
    <html>
        <head>
            <title>Test Page</title>
            <meta name="description" content="Test description">
        </head>
    </html>
    """

    soup = BeautifulSoup(html, "html.parser")
    scraper._extract_metadata(soup)
    
    assert scraper.title == "Test Page"
    assert scraper.meta_description == "Test description"

#Content extraction tests(default and with custom selectors)
def test_content_extraction(scraper, monkeypatch):
    html = "<p>Hello world</p><p>Another paragraph</p>"

    class MockResponse:
        text = html
        def raise_for_status(self): pass

    def mock_get(*args, **kwargs):
        return MockResponse()
    
    monkeypatch.setattr("requests.get", mock_get)

    scraper.scrape()

    assert "Hello world" in scraper.content
    assert "Another paragraph" in scraper.content

def test_selector(scraper, monkeypatch):
    html = '<div class="target">Target</div><p>Ignore</p>'

    class MockResponse:
        text = html
        def raise_for_status(self): pass

    def mock_get(*args, **kwargs):
        return MockResponse()
    
    monkeypatch.setattr("requests.get", mock_get)

    scraper.selector = ".target"
    scraper.scrape()

    assert "Target" in scraper.content
    assert "Ignore" not in scraper.content

#_save_report function tests
def test_report_creation(scraper, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    scraper.content = ["Test content"]
    scraper.emails = ["test@example.com"]
    scraper.links = ["https://example.com"]

    path = scraper._save_report()
    assert Path(path).exists()

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    
    assert "content" in data
    assert "emails" in data
    assert "links" in data
    assert data["content"] == ["Test content"]
    assert data["emails"] == ["test@example.com"]
    assert data["links"] == ["https://example.com"]