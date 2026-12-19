import json
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from tabulate import tabulate
from datetime import datetime
from email.message import EmailMessage

#Paths
reports_dir = Path("reports").resolve()
screenshots_dir = Path("data/screenshots").resolve()
email_dir = Path("email_storage")

#Folder validation and data loading functions
def load_reports():
    report_data = []

    if not reports_dir.exists():
        return []
    
    files = list(reports_dir.glob("*.json"))

    for f in files:
        try:
            with open(f, "r", encoding="utf-8") as file:
                content = json.load(file)
                report_data.append([f.name, len(content)])
        
        except Exception as e:
            report_data.append([f.name, e])
    
    return report_data

def load_screenshots():
    screenshot_data = []

    if not screenshots_dir.exists():
        return []
    
    files = list(screenshots_dir.glob("*.png"))

    for f in files:
        screenshot_data.append(f.name)
    
    return screenshot_data

#Email builder function - builds an email summary and stores it inside a folder, can be accessed and used after
def generate_email(reports, screenshots):
    email_dir.mkdir(exist_ok=True)

    msg = EmailMessage()
    msg["Subject"] = "HTTP Dashboard Summary"
    msg["From"] = "insert@sender"
    msg["To"] = "insert@receiver"

    body = "DASHBOARD SUMMARY\n\n"

    body += "REPORTS:\n"
    body += tabulate(reports, headers=["File", "Entries"]) + "\n\n"

    body += "SCREENSHOTS:\n"
    body += f"{screenshots}"

    msg.set_content(body)
    filename = email_dir / f"email_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(msg.as_string())
    
    return filename

#HTTP Handler
class DashboardHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        try:
            if self.path == "/":
                reports = load_reports()
                screenshots = load_screenshots()

                html = "<h1>HTTP Dashboard</h1>"

                html += "<h2>Reports</h2>"
                html += "<pre>" + tabulate(reports, headers=["File", "Size"]) + "</pre>"

                html += "<h2>Screenshots</h2><ul>"
                for s in screenshots:
                    html += f'<li><a href="/screenshot/{s}">{s}</a></li>'
                html += "</ul>"

                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(html.encode())
                return
        
            if self.path.startswith("/screenshot/"):
                filename = self.path.replace("/screenshot/", "")
                file_path = (screenshots_dir / filename).resolve()

                if not file_path.exists():
                    self.send_error(404, "Screenshot not found")
                    return
                
                self.send_response(200)
                self.send_header("Content-type", "image/png")
                self.end_headers()

                with open(file_path, "rb") as f:
                    self.wfile.write(f.read())
                return
            
            self.send_error(404, "Not found")
        
        except Exception as e:
            self.send_response(500)
            self.end_headers()
            self.wfile.write(str(e).encode())

#Server runner function
def start_server():
    server = HTTPServer(("localhost", 8080), DashboardHandler)
    server.serve_forever()      