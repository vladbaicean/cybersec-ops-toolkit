from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import WebDriverException, TimeoutException
from pathlib import Path
from datetime import datetime 
import json

class WebBot():
    def __init__(self):
        self.driver = None
        self.data = {}
    
    #Start browser function
    def start_browser(self):
        try:
            options = Options()

            options.add_argument("--headless=new")
            options.add_argument("--window-size=1920,1080")
            options.add_argument("--disable-gpu")
            options.add_argument("--disable-notifications")
            options.add_argument("--disable-popup-blocking")

            options.add_experimental_option(
                "prefs",
                {
                    "intl.accept_languages": "en,en_US"
                }
            )

            driver = webdriver.Chrome(options=options)
            self.driver = driver

            return driver
        
        except WebDriverException as e:
            raise RuntimeError(f"Failed to start Chrome browser: {e}")
    
    #Close browser function:
    def quit_browser(self):
        if not self.driver:
            raise RuntimeError(f"Cannot disconnect. Chrome connection not established")

        try:
                self.driver.quit()
                self.driver = None

        except Exception as e:
            raise RuntimeError(f"Failed to quit browser: {e}")
    
    #Open URL function
    def open_url(self, url):
        if not url:
            raise ValueError("No URL provided")
        
        if not self.driver:
            raise RuntimeError("Chrome connection not established")
        
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 10).until(expected_conditions.presence_of_element_located((By.TAG_NAME, "body")))

            self._handle_cookies()

            info = {
                "url": self.driver.current_url,
                "title": self.driver.title            
            }

            self.save_data("info", info)
            return info
        
        except TimeoutException as e:
            raise RuntimeError(f"Page load timeout; {e}")
        
        except WebDriverException as e:
            raise RuntimeError(f"Failed to open url: {e}")
        
    #Extract heading function
    def extract_headings(self):
        results = {
            "h1": [],
            "h2": [],
            "h3": [],
            "h4": [],
            "h5": [],
            "h6": []
        }

        if not self.driver:
            raise RuntimeError("Chrome connection not established")
        
        try:
            for i in range(1, 7):
                elements = self.driver.find_elements(By.TAG_NAME, f"h{i}")
                for e in elements:
                    text = e.text.strip()
                    if text:
                        results[f"h{i}"].append(text)

            self.save_data("headings", results)
            return results
        
        except WebDriverException as e:
            raise RuntimeError(f"Failed to extract headings: {e}")
    
    #Extract paragraphs function
    def extract_paragraphs(self):
        results = []

        if not self.driver:
            raise RuntimeError("Chrome connection not established")
        
        try:
            elements = self.driver.find_elements(By.TAG_NAME, "p")

            for e in elements:
                text = e.text.strip()

                if text:
                    results.append(text)

            self.save_data("paragraphs", results)
            return results
        
        except WebDriverException as e:
            raise RuntimeError(f"Failed to extract paragraphs: {e}")
    
    #Extract links function
    def extract_links(self):
        results = []

        if not self.driver:
            raise RuntimeError("Chrome connection not established")
        
        try:
            elements = self.driver.find_elements(By.TAG_NAME, "a")

            for e in elements:
                href = e.get_attribute("href")
                text = e.text.strip()

                if href:
                    results.append({
                        "text": text if text else None,
                        "href": href
                    })

            self.save_data("links", results)
            return results
        
        except WebDriverException as e:
            raise RuntimeError(f"Failed to extract links: {e}")
    
    #Take screenshot function
    def take_screenshot(self):
        if not self.driver:
            raise RuntimeError("Chrome connection not established")
        
        try:
            screenshots_dir = Path("data/screenshots")
            screenshots_dir.mkdir(parents=True, exist_ok=True)

            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.png"
            file_path = screenshots_dir / filename

            screenshot = self.driver.save_screenshot(str(file_path))

            if not screenshot:
                raise RuntimeError("Failed to capture the screenshot")
            
            self.save_data("screenshots", str(file_path))
            return str(file_path)
            
        except WebDriverException as e:
            raise RuntimeError(f"Failed to capture the screenshot: {e}")
    
    #Save data function
    def save_data(self, key, value):
        self.data.setdefault(key, []).append(value)
    
    #Create report function
    def create_report(self):
        try:
            reports_dir = Path("reports")
            reports_dir.mkdir(parents=True, exist_ok=True)

            filename = f"web_report_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.json"
            file_path = reports_dir / filename

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            
            return str(file_path)
        
        except Exception as e:
            raise RuntimeError(f"Failed to create report: {e}")
    
    def _handle_cookies(self):
        if not self.driver:
            return
        
        patterns = [
            "//button[contains(text(), 'Accept')]",
            "//button[contains(text(), 'Accept All')]",
            "//button[contains(text(), 'Accept all')]",
            "//button[contains(text(), 'Accept ALL')]",
            "//button[contains(text(), 'OK')]",
            "//button[contains(text(), 'Ok')]",
            "//button[contains(text(), 'ok')]",
            "//button[contains(text(), 'I agree')]",
            "//button[contains(text(), 'I Agree')]",
            "//button[contains(text(), 'I accept')]",
            "//button[contains(text(), 'I Accept')]",
            "//button[contains(text(), 'Agree')]",
            "//button[contains(text(), 'Got it')]",
            "//button[contains(text(), 'Got It')]"
        ]

        for p in patterns:
            try:
                btn = WebDriverWait(self.driver, 2).until(expected_conditions.element_to_be_clickable((By.XPATH, p)))
                btn.click()
                break

            except Exception:
                continue