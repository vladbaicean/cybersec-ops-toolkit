import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
import json
from ops.ssh import SSHAutomationTool

@pytest.fixture
def ssh():
    return SSHAutomationTool()

#CONNECT TESTS
def test_connect_no_hosts(ssh):
    with pytest.raises(ValueError):
        ssh.connect([])

@patch("ops.ssh.SSHClient")
def test_connect_single_normal(mock_sshclient, ssh):
    mock_instance = MagicMock()
    mock_sshclient.return_value = mock_instance

    ssh.connect(
        hosts = ["1.1.1.1"],
        usernames = ["user"],
        passwords = ["pass"]
    )

    assert "1.1.1.1" in ssh.clients
    assert ssh.results["1.1.1.1"]["status"] == "connected"

@patch("ops.ssh.SSHClient")
def test_connect_multiple_normal(mock_sshclient, ssh):
    mock_instance = MagicMock()
    mock_sshclient.return_value = mock_instance

    ssh.connect(
        hosts = ["1.1.1.1", "2.2.2.2"],
        usernames = ["user", "user"],
        passwords = ["pass", "pass"]
    )

    assert "1.1.1.1" in ssh.clients
    assert "2.2.2.2" in ssh.clients
    assert ssh.results["1.1.1.1"]["status"] == "connected" and ssh.results["2.2.2.2"]["status"] == "connected"

#EXECUTE TESTS
def test_execute_command_no_hosts(ssh):
    with pytest.raises(ValueError):
        ssh._execute_command_ssh([], ["whoami"])

def test_execute_command_no_connection(ssh):
    result = ssh._execute_command_ssh(["1.1.1.1"], ["whoami"]) #should not crash, just continue
    
    assert result["success"] == []
    assert result["fail"] == []

def test_execute_command_normal(ssh):
    mock_client = MagicMock()
    mock_channel = MagicMock()
    mock_channel.recv_exit_status.return_value = 0

    mock_stdout = MagicMock()
    mock_stdout.read.return_value = b"ok"
    mock_stdout.channel = mock_channel

    mock_stderr = MagicMock()
    mock_stderr.read.return_value = b""

    mock_client.exec_command.return_value = (None, mock_stdout, mock_stderr)

    ssh.clients["1.1.1.1"] = mock_client
    ssh.results["1.1.1.1"] = {}

    result = ssh._execute_command_ssh(["1.1.1.1"], ["whoami"])

    assert "whoami" in result["success"]
    assert ssh.results["1.1.1.1"]["commands"][0]["output"] == "ok"

#DISCONNECT TESTS
def test_disconnect_single_host(ssh):
    mock_client = MagicMock()
    ssh.clients["1.1.1.1"] = mock_client

    result = ssh._disconnect_ssh("1.1.1.1")

    mock_client.close.assert_called_once()
    assert result == "1.1.1.1"
    assert "1.1.1.1" not in ssh.clients

def test_disconnect_not_connected_host(ssh):
    ssh._disconnect_ssh("2.2.2.2") #shouldn't crash

    assert "2.2.2.2" not in ssh.clients

def test_disconnect_all(ssh):
    ssh.clients = {
        "1.1.1.1": MagicMock(),
        "2.2.2.2": MagicMock()
    }
    
    ssh.disconnect_all()

    assert ssh.clients == {}

#REPORT TEST
def test_save_report(ssh, tmp_path, monkeypatch):
    ssh.results = {"test": [1, 2, 3]}

    monkeypatch.chdir(tmp_path)

    path = ssh._save_report()

    assert Path(path).exists()

    with open(path, "r") as f:
        data = json.load(f)
    
    assert data == ssh.results

    

