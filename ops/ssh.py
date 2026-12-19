from paramiko import SSHClient, AutoAddPolicy
from paramiko.ssh_exception import AuthenticationException, BadHostKeyException, NoValidConnectionsError, SSHException
from datetime import datetime
from pathlib import Path
import json
import socket
import subprocess
import whois # we need to import the Python whois library because it is crossplatform, while the system whois command isn't.
import os


class SSHAutomationTool:
    def __init__(self):
        self.clients = {}
        self.results = {}

    #Wrapper function for connection and diagnostics:
    def connect(self, hosts, usernames=None, passwords=None, pkey_filenames=None):
        if not hosts:
            raise ValueError("Impossible to connect. No hosts provided")

        for host in hosts:
            self.results.setdefault(host, {})
            self.results[host]["diagnostics"] = self._execute_command_local(host)

        self._connect_ssh(hosts, usernames, passwords, pkey_filenames)

    #SSH Connect function
    def _connect_ssh(self, hosts, usernames=None, passwords=None, pkey_filenames=None):
        for i, host in enumerate(hosts):
            username = usernames[i] if usernames and i < len(usernames) else None
            password = passwords[i] if passwords and i < len(passwords) else None
            pkey_filename = pkey_filenames[i] if pkey_filenames and i < len(pkey_filenames) else None

            if host in self.clients:
                self._disconnect_ssh(host)

            client = SSHClient()
            client.load_system_host_keys()
            client.set_missing_host_key_policy(AutoAddPolicy())

            if not username:
                raise ValueError(f"No username provided for host: {host}")

            if not password and not pkey_filename:
                raise ValueError(f"No authentication method provided for the host: {host}")

            try:
                if password:
                    client.connect(hostname=host, port=22, password=password, username=username, timeout=15)

                elif pkey_filename:
                    client.connect(hostname=host, port=22, key_filename=pkey_filename, username=username, timeout=15)

                self.clients.setdefault(host, client)
                self.results.setdefault(host, {})
                self.results[host]["status"] = "connected"
        
            except AuthenticationException as e:
                self.results.setdefault(host, {}).setdefault("errors", []).append(str(e))
                self.results[host]["status"] = "failed"
                continue
            
            except BadHostKeyException as e:
                self.results.setdefault(host, {}).setdefault("errors", []).append(str(e))
                self.results[host]["status"] = "failed"
                continue
            
            except NoValidConnectionsError as e:
                self.results.setdefault(host, {}).setdefault("errors", []).append(str(e))
                self.results[host]["status"] = "failed"
                continue
            
            except SSHException as e:
                self.results.setdefault(host, {}).setdefault("errors", []).append(str(e))
                self.results[host]["status"] = "failed"
                continue
            
            except socket.timeout as e:
                self.results.setdefault(host, {}).setdefault("errors", []).append(str(e))
                self.results[host]["status"] = "failed"
                continue
            
            except Exception as e:
                self.results.setdefault(host, {}).setdefault("errors", []).append(str(e))
                self.results[host]["status"] = "failed"
                continue
        
        return self.results, self.clients

    #Execute commands on the remote host via SSH
    def _execute_command_ssh(self, hosts, commands):
        commands_executed = {"success": [], "fail": []}

        if not hosts or not commands:
            raise ValueError("Impossible to execute command. No hosts or commands provided")
        
        cmds = [commands] if isinstance(commands, str) else commands
            
        for host in hosts:
            if host not in self.clients:
                continue
            
            self.results.setdefault(host, {}).setdefault("commands", [])
            
            for command in cmds:
                _, stdout, stderr = self.clients[host].exec_command(str(command))

                info = {
                    "timestamp": datetime.now().isoformat(),
                    "command": str(command),
                    "output": stdout.read().decode(errors="ignore"),
                    "errors": stderr.read().decode(errors="ignore"),
                    "exit_status": stdout.channel.recv_exit_status()
                    }
                
                if info["exit_status"] == 0:
                    commands_executed["success"].append(command)
                else:
                    commands_executed["fail"].append(command)

                self.results[host]["commands"].append(info)
        
        return commands_executed

    #Execute local diagnostics commands before connecting to the remote host
    def _execute_command_local(self, host):
        results = {}

        try:
            data = whois.whois(host)
            creation_date = getattr(data, "creation_date", None)
            if isinstance(creation_date, list):
                creation_date = creation_date[0]
            results["whois"] = {
                "registrar": getattr(data, "registrar", None),
                "creation_date": str(creation_date) if creation_date else None
            }
        
        except Exception:
            results["whois"] = None

        try:
            subprocess.run(["nslookup", host], capture_output=True, text=True, check=True)
            results["dns_ok"] = True

        except subprocess.CalledProcessError:
            results["dns_ok"] = False

        try:
            if os.name == "nt": #also to make it more cross-platfrom
                subprocess.run(["ping", "-n", "4", host], capture_output=True, text=True, check=True)
            else:
                subprocess.run(["ping", "-c", "4", host], capture_output=True, text=True, check=True)
            results["ping_ok"] = True
        
        except subprocess.CalledProcessError:
            results["ping_ok"] = False
        
        return results
        
    #SSH Disconnect function
    def _disconnect_ssh(self, host): 
        if host not in self.clients:
            return

        self.clients[host].close()
        del self.clients[host]
        return host
    
    #Disconnect from all hosts function
    def disconnect_all(self):
        hosts = list(self.clients.keys())

        for host in hosts:
            self._disconnect_ssh(host)
        
    #Saving reports
    def _save_report(self):
        reports_dir = Path("reports")
        reports_dir.mkdir(exist_ok=True)

        filename = reports_dir / f"ssh_report_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.json"

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.results, f, indent=4)
        
        return filename