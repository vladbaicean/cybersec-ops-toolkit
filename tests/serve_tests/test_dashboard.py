from pathlib import Path
import json
from unittest.mock import MagicMock, patch
from ops.serve import load_reports, load_screenshots, generate_email, reports_dir, screenshots_dir, email_dir

#load_reports function tests
def test_load_reports_empty(tmp_path, monkeypatch):
    monkeypatch.setattr("ops.serve.reports_dir", tmp_path)
    result = load_reports()

    assert result == []

def test_load_reports_normal(tmp_path, monkeypatch):
    monkeypatch.setattr("ops.serve.reports_dir", tmp_path)

    file = tmp_path / "test.json"
    file.write_text(json.dumps({"a":1, "b":2}))

    result = load_reports()

    assert len(result) == 1
    assert result[0][0] == "test.json"
    assert result[0][1] == 2

#load_screenshots function tests
def test_load_screenshots_empty(tmp_path, monkeypatch):
    monkeypatch.setattr("ops.serve.screenshots_dir", tmp_path)
    result = load_screenshots()

    assert result == []

def test_load_screenshots_normal(tmp_path, monkeypatch):
    monkeypatch.setattr("ops.serve.screenshots_dir", tmp_path)

    file = tmp_path / "img.png"
    file.write_bytes(b"fake image")

    result = load_screenshots()

    assert result == ["img.png"]

#generate_email function tests
def test_generate_email_creates_file(tmp_path, monkeypatch):
    monkeypatch.setattr("ops.serve.email_dir", tmp_path)

    reports = [["file1.json", 3]]
    screenshots = ["img.png"]

    path = generate_email(reports, screenshots)

    assert Path(path).exists()

def test_generate_email_data(tmp_path, monkeypatch):
    monkeypatch.setattr("ops.serve.email_dir", tmp_path)

    reports = [["file1.json", 3]]
    screenshots = ["img.png"]

    path = generate_email(reports, screenshots)
    content = Path(path).read_text()

    assert "REPORTS" in content
    assert "SCREENSHOTS" in content
    assert "file1.json" in content
    assert "img.png" in content










