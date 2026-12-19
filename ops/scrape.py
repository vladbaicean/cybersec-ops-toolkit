import requests
from bs4 import BeautifulSoup 
import re
import json
from datetime import datetime
from pathlib import Path
from rich import print


class WebScraper:
    def __init__(self, url, selector=None):
        self.url = url
        self.selector = selector
        self.emails = []
        self.content = []
        self.links = []
        self.title = None
        self.meta_description = None
    
    #Main function
    def scrape(self):
        print(f"[bold cyan][*] Fetching: {self.url}[/bold cyan]")

        try:
            response = requests.get(self.url, timeout=10)
            response.raise_for_status()
        except Exception as e:
            print(f"[bold red][!] Error fetching page: {e}[/bold red]")
            return
        
        soup = BeautifulSoup(response.text, "html.parser")

        if self.selector:
            elements = soup.select(self.selector)
        else:
            elements = soup.find_all("p")
        
        for el in elements:
            text = el.get_text(strip=True)
            if text:
                self.content.append(text)
        
        self._extract_emails(response.text)
        self._extract_links(soup)
        self._extract_metadata(soup)

        self._save_report()

        print(f"[green][+] Scraping completed![/green]")
        print(f"[yellow]Content items:[/yellow] {len(self.content)}")
        print(f"[yellow]Emails found:[/yellow] {len(self.emails)}")
        print(f"[yellow]Links found:[/yellow] {len(self.links)}")

    #Email extraction function
    def _extract_emails(self, text):
        pattern = r"[\w\.-]+@[\w\.-]+\.\w+"
        self.emails = list(set(re.findall(pattern, text)))
    
    #Link extraction function
    def _extract_links(self, soup):
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("http"):
                links.append(href)
        self.links = list(set(links))
    
    #Title and meta extraction function
    def _extract_metadata(self, soup):
        if soup.title:
            self.title = soup.title.string
        
        meta = soup.find("meta", attrs={"name": "description"})
        if meta and meta.get("content"):
            self.meta_description = meta["content"]
    
    #Report creation function
    def _save_report(self):
        try:
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)

            report = {
                "url": self.url,
                "title": self.title,
                "meta_description": self.meta_description,
                "selector": self.selector,
                "content": self.content[:50],
                "emails": self.emails,
                "links": self.links[:50],
                "timestamp": str(datetime.now())
            }

            filename = reports_dir / f"scrape_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            with open(filename, "w") as f:
                json.dump(report, f, indent=4)
            
            return filename
        
        except Exception as e:
            raise RuntimeError(f"Failed to save report: {e}")