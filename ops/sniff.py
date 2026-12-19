from scapy.all import sniff, TCP, Raw, IP
import re
import json
from datetime import datetime
from pathlib import Path

class PacketSniffer:
    def __init__(self, interface=None, packet_limit=50):
        self.interface = interface
        self.packet_limit = packet_limit
        self.stats = {
            "total_packets": 0,
            "http_packets": 0,
            "https_packets": 0,
            "credential_hits": 0
        }

        self.captured = []
    
    #Start sniffing function
    def start(self):
        try:

            sniff(
                iface=self.interface,
                prn=self._process_packet,
                store=False,
                count=self.packet_limit,
                timeout=25
            )
        
        except Exception as e:
            raise RuntimeError(f"Sniffing failed: {e}")
    
    #Process each packet function
    def _process_packet(self, packet):
        self.stats["total_packets"] += 1

        if packet.haslayer(TCP) and packet.haslayer(IP):
            ip_src = packet[IP].src
            ip_dst = packet[IP].dst
            sport = packet[TCP].sport
            dport = packet[TCP].dport

            if dport == 443 or sport == 443:
                self.stats["https_packets"] += 1

                self.captured.append({
                    "timestamp": str(datetime.now()),
                    "type": "HTTPS",
                    "src": ip_src,
                    "dst": ip_dst,
                    "sport": sport,
                    "dport": dport
                })

            if packet.haslayer(Raw):
                payload = packet[Raw].load.decode(errors="ignore")

                if payload and  ("GET" in payload or "POST" in payload or "HTTP/" in payload):
                    self.stats["http_packets"] += 1

                    info = {
                        "timestamp": str(datetime.now()),
                        "type": "HTTP",
                        "src": ip_src,
                        "dst": ip_dst,
                        "sport": sport,
                        "dport": dport,
                        "payload": payload[:300],
                        "suspicious": False
                    }

                    if self._detect_credentials(payload):
                        self.stats["credential_hits"] += 1
                        info["suspicious"] = True
                    else:
                        info["suspicious"] = False
                
                    self.captured.append(info)
    
    #Detect credentials function
    def _detect_credentials(self, data):
        patterns = [
            r"username=[^&\s]+",
            r"user=[^&\s]+",
            r"password=[^&\s]+",
            r"passwd=[^&\s]+",
            r"pass=[^&\s]+",
            r"login=[^&\s]+",
            r"email=[\w\.-]+@[\w\.-]+"
        ]
        
        for pattern in patterns:
            if re.search(pattern, data, re.IGNORECASE):
                return True
        return False
    
    #Save report function
    def _save_report(self):
        try:
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)
            report = {
                "stats": self.stats,
                "captured_packets": self.captured,
                "timestamp": str(datetime.now())
            }

            filename = reports_dir / f"sniff_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            with open(filename, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=4)
            
            return filename
        
        except Exception as e:
            raise RuntimeError(f"Failed to generate report: {e}")