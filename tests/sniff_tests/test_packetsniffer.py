import pytest
from ops.sniff import PacketSniffer
from scapy.all import IP, TCP, Raw
from pathlib import Path
import json

@pytest.fixture
def sniffer():
    return PacketSniffer(interface=None, packet_limit=10)


#TESTS

#_detect_credentials function tests
def test_detect_credentials(sniffer):
    assert sniffer._detect_credentials("username=admin") is True
    assert sniffer._detect_credentials("password=12345") is True
    assert sniffer._detect_credentials("normal text") is False

#_process_packet function tests with different types of packets
def test_http_packet_processing(sniffer):
    packet = IP()/TCP(dport=80)/Raw(load="GET / HTTP/1.1")
    sniffer._process_packet(packet)

    assert sniffer.stats["total_packets"] == 1
    assert sniffer.stats["http_packets"] == 1
    assert len(sniffer.captured) == 1
    assert sniffer.captured[0]["type"] == "HTTP"
    assert "payload" in sniffer.captured[0]

def test_http_with_credentials(sniffer):
    packet = IP()/TCP(dport=80)/Raw(load="POST login username=admin password=123")
    sniffer._process_packet(packet)

    assert sniffer.stats["credential_hits"] == 1
    assert sniffer.captured[0]["suspicious"] is True

def test_packet_without_raw(sniffer):
    packet = IP()/TCP(dport=80)
    sniffer._process_packet(packet)

    assert sniffer.stats["total_packets"] == 1
    assert sniffer.stats["http_packets"] == 0
    assert len(sniffer.captured) == 0

def test_https_packet_processing(sniffer):
    packet = IP()/TCP(sport=12345, dport=443)
    sniffer._process_packet(packet)

    assert sniffer.stats["total_packets"] == 1
    assert sniffer.stats["https_packets"] == 1
    assert len(sniffer.captured) == 1
    assert sniffer.captured[0]["type"] == "HTTPS"
    assert sniffer.captured[0]["dport"] == 443

#Initial setup test
def test_initial_stats(sniffer):
    assert sniffer.stats == {
        "total_packets": 0,
        "http_packets": 0,
        "https_packets": 0,
        "credential_hits": 0
    }

#_save_report function tests
def test_save_report(sniffer, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    path = sniffer._save_report()
    assert Path(path).exists()

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    assert "stats" in data
    assert data["stats"] == sniffer.stats    