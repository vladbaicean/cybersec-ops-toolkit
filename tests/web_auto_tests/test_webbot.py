import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
import json
from ops.web_auto import WebBot

@pytest.fixture
def bot():
    return WebBot()

#TESTS

#start_browser function
@patch("ops.web_auto.webdriver.Chrome")
def test_start_browser(mock_chrome, bot):
    driver = MagicMock()
    mock_chrome.return_value = driver

    result = bot.start_browser()

    assert bot.driver == driver
    assert result == driver

#quit_browser function
def test_quit_browser_no_driver(bot):
    with pytest.raises(RuntimeError):
        bot.quit_browser()

def test_quit_browser_normal(bot):
    mock_driver = MagicMock()
    bot.driver = mock_driver

    bot.quit_browser()
    mock_driver.quit.assert_called_once()

    assert bot.driver is None

#save_data function
def test_save_data(bot):
    bot.save_data("test", "success")

    assert "test" in bot.data
    assert bot.data["test"] == ["success"]

#open_url function
@patch("ops.web_auto.WebDriverWait")
def test_open_url(mock_wait, bot):
    mock_driver = MagicMock()
    mock_driver.current_url = "https://test.com"
    mock_driver.title = "Test"

    bot.driver = mock_driver

    result = bot.open_url("https://test.com")

    mock_driver.get.assert_called_once_with("https://test.com")

    assert "url" in result
    assert "title" in result
    assert result["url"] == "https://test.com"
    assert result["title"] == "Test"
    assert "info" in bot.data

#extract_headings function
def test_extract_headings(bot):
    mock_driver = MagicMock()
    
    h1 = MagicMock()
    h1.text = "Heading"

    mock_driver.find_elements.return_value = [h1]

    bot.driver = mock_driver

    result = bot.extract_headings()

    assert "Heading" in result["h1"]
    assert "headings" in bot.data

#extract_paragraphs function
def test_extract_paragraphs(bot):
    mock_driver = MagicMock()
    
    p = MagicMock()
    p.text = "Paragraph"

    mock_driver.find_elements.return_value = [p]

    bot.driver = mock_driver

    result = bot.extract_paragraphs()

    assert "Paragraph" in result
    assert "paragraphs" in bot.data

#extract_links function  
def test_extract_links(bot):
    mock_driver = MagicMock()
    
    a = MagicMock()
    a.get_attribute.return_value = "https://example.com"
    a.text = "Example"

    mock_driver.find_elements.return_value = [a]

    bot.driver = mock_driver

    result = bot.extract_links()

    assert "links" in bot.data
    assert result[0]["href"] ==  "https://example.com"

#take_screenshot function
def test_take_screenshot(bot, tmp_path, monkeypatch):
    mock_driver = MagicMock()
    mock_driver.save_screenshot.return_value = True
    bot.driver = mock_driver

    monkeypatch.chdir(tmp_path)

    bot.take_screenshot()
    mock_driver.save_screenshot.assert_called_once()

    assert "screenshots" in bot.data

#create_report function
def test_create_report(bot, tmp_path, monkeypatch):
    bot.data = {"test": [1, 2, 3]}

    monkeypatch.chdir(tmp_path)

    path = bot.create_report()

    assert Path(path).exists()

    with open(path, "r") as f:
        data = json.load(f)
    
    assert data == bot.data