import pytest
from pathlib import Path
from ops.files import FileScanner
import json

BASE_DIR = Path(__file__).resolve().parent.parent
TEST_FILES_DIR = BASE_DIR / "file_tests"

@pytest.fixture
def scanner():
    return FileScanner(TEST_FILES_DIR)

@pytest.fixture
def results(scanner):
    scanner.scan()
    return scanner.results

#TESTS

#scan function tests
def test_scan_runs(scanner):
    scanner.scan()
    assert len(scanner.results) > 0

def test_results_generated(results):
    assert len(results) == 4

#Testing scans with different types of files
def test_clean_file(results):
    clean = next(r for r in results if "clean.txt" in r["file"])
    assert clean["issues"] == []

def test_secret_file(results):
    secret = next(r for r in results if "secret.txt" in r["file"])
    assert any("Pattern detected" in issue for issue in secret["issues"])

def test_encoded_file(results):
    encoded = next(r for r in results if "encoded.txt" in r["file"])
    assert any("Base64 encoded content detected" in issue for issue in encoded["issues"])

def test_script_file(results):
    script = next(r for r in results if "script.sh" in r["file"])
    assert any("Suspicious extension" in issue for issue in script["issues"])

#Result structure test
def test_result_structure(results):
    for r in results:
        assert "file" in r
        assert "issues" in r
        assert "timestamp" in r

#_quarantine function tests        
def test_quarantine_created(scanner, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    sus = tmp_path / "secret.txt"
    sus.write_text("password=admin123")

    scanner.directory = tmp_path
    scanner.scan()

    quarantine_dir = tmp_path / "quarantine"

    assert quarantine_dir.exists()

def test_quarantine_not_empty(scanner, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    sus = tmp_path / "secret.txt"
    sus.write_text("password=admin123")

    scanner.directory = tmp_path
    scanner.scan()

    quarantine_dir = tmp_path / "quarantine"

    files = list(quarantine_dir.glob("*"))
    
    assert len(files) > 0

#_save_report function tests
def test_save_report(scanner, tmp_path, monkeypatch):
    scanner.results = {"test": [1, 2, 3]}

    monkeypatch.chdir(tmp_path)

    path = scanner._save_report()

    assert Path(path).exists()

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    assert data == scanner.results

#_is_base64 function tests
def test_base64_function(scanner):
    assert scanner._is_base64(b"cGFzc3dvcmQ=") is True
    assert scanner._is_base64(b"Hello World") is False
