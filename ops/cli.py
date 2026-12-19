import argparse
import shlex
from rich import print
from rich.console import Console
from ops.files import FileScanner
from ops.net import NetworkScanner
from ops.sniff import PacketSniffer
from ops.scrape import WebScraper
from ops.ssh import SSHAutomationTool
from ops.web_auto import WebBot
from ops.serve import load_reports, load_screenshots, generate_email, start_server

#FILE SCANNER WRAPPER FUNCTION
def scan_file(args):
    scanner = FileScanner(args.path)
    console = Console()

    try:
        console.print("[cyan][*]Starting file scan...[/cyan]")
        scanner.scan()
        console.print("[green][!]File scan completed[/green]")
        console.print("[bold green][!]Report saved[!][/bold green]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
    
#NETWORK SCANNER WRAPPER FUNCTION
def net_scan(args):
    try:
        ports = None

        if args.ports:
            ports = [int(p) for p in args.ports.split(",") if p.strip().isdigit()]
            
        scanner = NetworkScanner(args.cidr, ports=ports)
        console = Console()

        console.print("[cyan][*]Starting network scan...[/cyan]")
        results = scanner.scan()
        console.print("[green][!]Network scan completed[/green]")

        console.print("\n[NETWORK SCAN RESULTS]")
        for r in results:
            print(f"{r['ip']}:{r['port']} -> {r['status']}")
            
        console.print(f"\nTotal open ports: {len(results)}")

        console.print("[bold green][!]Report saved[!][/bold green]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
    
#PACKET SNIFFER WRAPPER FUNCTION
def sniff_start(args):
    sniffer = PacketSniffer(interface=args.iface, packet_limit=args.count)
    console = Console()

    try:
        console.print("[cyan][*]Starting packet sniffing...[/cyan]")
        sniffer.start()
        console.print("[green][!]Packet sniffing completed[/green]")
        path = sniffer._save_report()
        console.print(f"[bold green][!]Report saved to: {path}[/bold green]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
    
#WEB SCRAPER WRAPPER
def scrape_start(args):
    scraper = WebScraper(args.url, selector=args.selector)
    console = Console()

    try:
        scraper.scrape()
        console.print("[bold green][!]Report Saved[!][/bold green]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


#SSH TOOL WRAPPER FUNCTION AND HANDLER FUNCTIONS
def ssh_shell():
    ssh = SSHAutomationTool()
    console = Console()

    console.print("[green][*]Starting SSH Automation Tool interactive shell. Type 'help' or 'exit'[/green]")

    while True:
        try:    
            raw_input = input("ssh> ").strip()

            if not raw_input:
                continue
                
            parts = shlex.split(raw_input)
            cmd = parts[0]

            if cmd == "exit":
                console.print("[yellow][*]Exiting SSH Automation Tool interactive shell...[/yellow]")
                break

            if cmd == "help":
                console.print("Commands: connect <--host [host_list]> <--username [username_list]> <--passwd [password_list] | --key>, " \
                                         "run <--host [host_list] | --all> [command_list], " \
                                         "disconnect <--host [host_list] | --all>," \
                                         " report," \
                                         " exit"
                                )
                console.print("[cyan][!]NOTE: Don't forget to report changes before exiting the shel[!][/cyan]")
                continue

            if cmd == "connect":
                connect_handler(parts, ssh, console)
                
            elif cmd == "run":
                run_handler(parts, ssh, console)
                
            elif cmd == "disconnect":
                disconnect_handler(parts, ssh, console)
                
            elif cmd == "report":
                console.print("[green][*]Creating results report...[/green]")
                path = ssh._save_report()
                console.print(f"[green][!]Report saved to {path}[/green]")
                
            else:
                console.print("[red]Error: Unknown Command[/red]")

        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
    
def connect_handler(parts, ssh, console):
    parser = argparse.ArgumentParser(prog="connect", add_help=False)

    parser.add_argument("--host", nargs="+", required=True)
    parser.add_argument("--username", nargs="+", required=True)

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--key", nargs="+")
    group.add_argument("--passwd", nargs="+")

    try:
        args = parser.parse_args(parts[1:])

    except SystemExit:
        return
        
    hosts = args.host
    usernames = args.username
    passwords = args.passwd
    keys = args.key

    def normalize_credentials(value):
        if not value:
            return None
        if len(value) == 1:
            return value * len(hosts)
        else:
            return value
        
    usernames = normalize_credentials(usernames)
    passwords = normalize_credentials(passwords)
    keys = normalize_credentials(keys)

    if usernames and len(usernames) != len(hosts):
        console.print("[red]Username mismatch[/red]")
        return
        
    if passwords and len(passwords) != len(hosts):
        console.print("[red]Password mismatch[/red]")
        return
        
    if keys and len(keys) != len(hosts):
        console.print("[red]Key mismatch[/red]")
        return
        
    console.print(f"[cyan][*]Connecting to: {hosts}[/cyan]")

    try:
        ssh.connect(hosts, usernames, passwords, keys)

        connected_list = list(ssh.clients.keys())
        failed_list = []
        for h in hosts:
            if ssh.results[h]["status"] == "failed":
                failed_list.append(h)

        console.print(f"[green][!]Connected: {connected_list}[/green]")
        console.print(f"[red][!]Failed: {failed_list}[/red]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
    
def run_handler(parts, ssh, console):
    parser = argparse.ArgumentParser(prog="run", add_help=False)

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true")
    group.add_argument("--host", nargs="+")
    parser.add_argument("--cmd", nargs="+", required=True)

    try:
        args = parser.parse_args(parts[1:])
        
    except SystemExit:
        return
        
    hosts = list(ssh.clients.keys()) if args.all else args.host
    hosts_unknown = []

    if not hosts:
        console.print("[red]No hosts detected[/red]")
        return
        
    for h in hosts:
        if h not in ssh.clients:
            hosts_unknown.append(h)

    console.print(f"[red][*]Cannot execute commands on: {hosts_unknown} - Not connected.[/red]")
    console.print(f"[cyan][*]Executing {args.cmd} on connected hosts[/cyan]")

    try:
        commands_executed = ssh._execute_command_ssh(hosts, args.cmd)
        console.print(f"[green][*]Commands executed: {commands_executed['success']}[/green]")
        console.print(f"[red][*]Commands failed: {commands_executed['fail']}[/red]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
    
def disconnect_handler(parts, ssh, console):
    parser = argparse.ArgumentParser(prog="disconnect", add_help=False)

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true")
    group.add_argument("--host", nargs="+")

    try:
        args = parser.parse_args(parts[1:])
        
    except SystemExit:
        return   

    try:
        if args.all:
            if ssh.clients:
                ssh.disconnect_all()
                console.print("[yellow][*]Disconnected from all hosts[/yellow]")
            else:
                console.print("[red][*]No hosts connected[/red]")
        else:
            disconnected = []

            for h in args.host:
                if h in ssh.clients:
                    ssh._disconnect_ssh(h)
                    disconnected.append(h)
                else:
                    console.print(f"[red]Host not connected: {h}[/red]")     

            if disconnected:
                console.print(f"[yellow][*]Disconnected: {disconnected}[/yellow]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
    
#WEB AUTOMATION BOT WRAPPER FUNCTION
def bot_run(url):
    bot = WebBot()
    console = Console()

    url = str(url)

    try:
        console.print("[cyan][*] Starting browser...[/cyan]")
        bot.start_browser()
        console.print("[green][+] Browser Started[/green]")

        console.print(f"[cyan][*] Opening: {url}[/cyan]")
        info = bot.open_url(url)
        console.print(f"[green][+] Loaded: {info['title']}[/green]")

        console.print("[cyan][*] Extracting data...[/cyan]")
        bot.extract_headings()
        bot.extract_paragraphs()
        bot.extract_links()

        console.print("[cyan][*] Taking screenshot...[/cyan]")
        screenshot = bot.take_screenshot()
        console.print(f"[green][+] Screenshot saved to: {screenshot}[/green]")

        console.print("[cyan][*] Creating report...[/cyan]")
        report = bot.create_report()
        console.print(f"[green][!] Report saved to: {report}[/green]")

        console.print("[bold green][!] DONE [!][/bold green]")
        
    except Exception as e:
        console.print(f"[bold red][!!!] Error: {e}[/bold red]")
        
    finally:
        console.print("[bold yellow][*] Closing browser...[/bold yellow]")
        bot.quit_browser()
        console.print("[bold yellow][!] CLOSED [!][/bold yellow]")
    
#HTTP DAHSBOARD TOOL WRAPPER FUNCTION
def dashboard_run():
    console = Console()

    try:
        console.print("[cyan][*] Loading reports and screenshots...[/cyan]")
        reports = load_reports()
        screenshots = load_screenshots()

        console.print("[cyan][*] Generating email summary...[/cyan]")
        generate_email(reports, screenshots)

        console.print("[cyan][*] Starting server...[/cyan]")
        start_server()
        console.print("[bold green][*] Results loaded at: http://localhost:8080[/bold green]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")



def main():
    parser = argparse.ArgumentParser(description="Cybersec Ops Toolkit")
    subparsers = parser.add_subparsers(dest="command")

    #FILE SCANNER COMMAND
    scan_parser = subparsers.add_parser("scan", help="Scan files for threats")
    scan_parser.add_argument("path", help="Target directory to scan")
    
    #NETWORK SCANNER COMMAND
    net_parser = subparsers.add_parser("net-scan", help="Scan network ports in CIDR range")
    net_parser.add_argument("cidr", help="CIDR range (e.g 192.168.1.0/24)")
    net_parser.add_argument("--ports", help="Comma-separated ports (e.g 80,443,8080)", default=None)

    #PACKET SNIFFER COMMAND
    sniff_parser = subparsers.add_parser("sniff", help="Sniff network packets")
    sniff_parser.add_argument("--iface", help="Network interface (e.g Wi-Fi, Ethernet)", default=None)
    sniff_parser.add_argument("--count", help="Number of packets to capture", type=int, default=50)
    
    #WEB SCRAPER COMMAND
    scrape_parser = subparsers.add_parser("scrape", help="Scrape website content")
    scrape_parser.add_argument("url", help="Target URL (e.g https://example.com)")
    scrape_parser.add_argument("--selector", help="CSS selector (e.g div.article, p)", default=None)

    #SSH TOOL COMMAND
    subparsers.add_parser("ssh", help="Starts the SSH Automation Tool interactive shell")

    #WEB AUTOMATION BOT COMMAND
    bot_parser = subparsers.add_parser("bot", help="Start the Web Automation Bot and produces a report")
    bot_parser.add_argument("--url", required=True, help="Target URL (e.g https://example.com)")

    #HTTP DASHBOARD TOOL
    subparsers.add_parser("serve", help="Start the HTTP Dashboard and display reports")

    args = parser.parse_args()

    #COMMAND USAGE

    #FILE SCANNER
    if args.command == "scan":
        scan_file(args)
    
    #NETWORK SCANNER
    elif args.command == "net-scan":
        net_scan(args)

    #PACKET SNIFFER
    elif args.command == "sniff":
        sniff_start(args)

    #WEB SCRAPER
    elif args.command == "scrape":
        scrape_start(args)
    
    #SSH TOOL
    elif args.command == "ssh":
        ssh_shell()
    
    #WEB AUTOMATION BOT
    elif args.command == "bot":
        bot_run(args.url)
    
    #HTTP DASHBOARD TOOL:
    elif args.command == "serve":
        dashboard_run()
        
    else:
        parser.print_help()

    
if __name__ == "__main__":
    main()