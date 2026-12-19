import pytest
from ops.net import NetworkScanner
from pathlib import Path
import json

@pytest.fixture
def scanner():
    return NetworkScanner("127.0.0.1/32", ports=[80, 443], timeout=0.1)

#TESTS

#_expand_ips function tests
def test_expand_ips(scanner):
    ips = scanner._expand_ips()
    assert isinstance(ips, list)
    assert "127.0.0.1" in ips
    assert len(ips) == 1

def test_multiple_ips():
    scanner = NetworkScanner("127.0.0.0/30", ports=[80])
    ips = scanner._expand_ips()
    assert len(ips) > 1

#Result structure tests
def test_result_structure(scanner):
    scanner.results = [
        {"ip": "127.0.0.1", "port": 80, "status": "open"}
    ]

    r = scanner.results[0]

    assert "ip" in r
    assert "port" in r
    assert "status" in r

#scan function tests
def test_scan_returns_list(scanner):
    results = scanner.scan()
    assert isinstance(results, list)

#Port configurations tests
def test_default_ports():
    scanner = NetworkScanner("127.0.0.1/32")
    assert 80 in scanner.ports
    assert 443 in scanner.ports

def test_custom_ports():
    scanner = NetworkScanner("127.0.0.1/32", ports=[9999, 8888])
    assert scanner.ports == [9999, 8888]


#_save_report function tests
def test_save_report(scanner, tmp_path, monkeypatch):
    scanner.results = {"test": [1, 2, 3]}

    monkeypatch.chdir(tmp_path)

    path = scanner._save_report()

    assert Path(path).exists()

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    assert "results" in data
    assert data["results"] == scanner.results

#Testing if lock has a valid value
def test_lock_exists(scanner):
    assert scanner.lock is not None