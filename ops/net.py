import socket
import threading
import random
import time
import itertools
import json
from datetime import datetime
from pathlib import Path
from ipaddress import ip_network

class NetworkScanner:
    def __init__(self, cidr, ports=None, timeout=0.5):
        self.cidr = cidr
        self.ports = ports if ports else [21, 22, 23, 25, 80, 443, 8080]
        self.timeout = timeout
        self.results = []
        self.lock = threading.Lock()
    
    #Expand CIDR into IP list
    def _expand_ips(self):
        network = ip_network(self.cidr, strict=False)
        return [str(ip) for ip in network.hosts()]
    
    #Scan a single port function
    def _scan_port(self, ip, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)

            result = sock.connect_ex((ip, port))

            if result == 0:
                with self.lock:
                    self.results.append({
                        "ip": ip,
                        "port": port,
                        "status": "open"
                    })
                print(f"[OPEN] {ip}:{port}")
            sock.close()
        except Exception as e:
            raise RuntimeError(f"Failed to scan port: {port} - {e}")
    
    #Save report function
    def _save_report(self):
        try:
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)

            report = {
                "scan_time": datetime.now().isoformat(),
                "target_network": self.cidr,
                "total_open_ports": len(self.results),
                "results": self.results
            }

            filename = f"net_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            file_path = reports_dir / filename

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4)

            return file_path
        
        except Exception as e:
            raise RuntimeError(f"Failed to save report: {e}")
    
    #Main scan function
    def scan(self):
        ips = self._expand_ips()

        scan_space = list(itertools.product(ips, self.ports))
        threads = []
        for ip, port in scan_space:
            t = threading.Thread(
                target=self._scan_port,
                args=(ip, port)
            )
            threads.append(t)
            t.start()
            time.sleep(random.uniform(0.01, 0.05))

        for t in threads:
            t.join()
        
        self._save_report()
        
        return self.results