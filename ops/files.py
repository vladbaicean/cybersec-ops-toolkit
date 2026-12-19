import os 
import re
import json
import base64
import fnmatch
import shutil
from datetime import datetime
from pathlib import Path
from send2trash import send2trash

class FileScanner:
    def __init__(self, target_path, config_path = "data/config.json"):
        self.target_path = Path(target_path)
        self.config = self._load_config(config_path)
        self.results = []

    #Config loader function
    def _load_config(self, path):
        if not path:
            raise RuntimeError("Failed to load configuration file path.")
        try:
            with open(path, "r") as f:
                return json.load(f)
        
        except Exception as e:
            raise RuntimeError("Failed to load configuration data.")
        
    #Main scan function
    def scan(self):
        for root, _, files in os.walk(self.target_path):
            for file in files:
                file_path = Path(root) / file

                result = self._analyze_file(file_path)

                if result["issues"]:
                    self._quarantine(file_path)
                self.results.append(result)
        self._save_report()
    
    #Analyze file function
    def _analyze_file(self, file_path):
        result = {
            "file": str(file_path),
            "issues": [],
            "timestamp": datetime.now().isoformat()
        }

        for pattern in self.config["suspicious_extensions"]:
            if fnmatch.fnmatch(file_path.name, pattern):
                result["issues"].append("Suspicious extension")
        
        try:
            with open(file_path, "rb") as f:
                raw = f.read()
            
            text = raw.decode(errors="ignore")

            for pattern in self.config["patterns"]:
                if re.search(re.escape(pattern), text, re.IGNORECASE):
                    result["issues"].append(f"Pattern detected: {pattern}")

            if self._is_base64(raw):
                result["issues"].append("Base64 encoded content detected")

        except Exception as e:
            result["issues"].append(f"Read error: {str(e)}")
        
        return result
    
    #BASE64 check function
    def _is_base64(self, data):
        try:
            base64.b64decode(data, validate=True)
            return True
        except Exception:
            return False
        
    #Quarantine function
    def _quarantine(self, file_path):
        if not file_path:
            raise RuntimeError("Quarantine System Failed. Cannot identify file location")
        
        quarantine_dir = Path("quarantine")
        quarantine_dir.mkdir(exist_ok=True)

        try:
            shutil.copy2(str(file_path), quarantine_dir / file_path.name)
        except:
            send2trash(str(file_path))

    #Save report function
    def _save_report(self):
        try:
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)

            filename = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            path = reports_dir / filename

            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.results, f, indent=4)
            
            return path
        
        except Exception as e:
            raise RuntimeError(f"Failed to save report: {e}")