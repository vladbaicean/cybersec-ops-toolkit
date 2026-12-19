# Cybersec Ops Toolkit 2.0

## Overview

Cybersec Ops Toolkit 2.0 is a modular command-line cybersecurity toolkit that simulates real-world defensive, offensive and automation workflows through a unified command-line interface (CLI).

The toolkit follows an object-oriented architecture, where each subcommand represents a separate cybersecurity tool with its own functionality, arguments and options.

## Disclaimer

Use this toolkit only on your own devices, networks or in authorised testing environments.

## Implemented Functionalities

| Tool | Subcommand |
|------|------------|
| File Scanner | `scan` |
| Network Scanner | `net-scan` |
| Packet Sniffer | `sniff` |
| Web Scraper | `scrape` |
| SSH Automation Tool | `ssh` |
| Web Automation Bot | `bot` |
| HTTP Dashboard | `serve` |

## Installation

To install the required dependencies, open a terminal inside the project directory and run the following command.

`pip install -r requirements.txt`

## Running the Toolkit

There are two ways to run the toolkit from the project directory.

Using the CLI module:

`python -m ops.cli <subcommand> <argument>`

Or using the main Python file:

`python main.py <subcommand> <argument>`

Depending on the selected tool, additional arguments and options may be required.

---

## 1. File Scanner (`scan`)

The File Scanner is a defensive cybersecurity tool that recursively scans directories for potentially suspicious or malicious files.

It performs static file analysis by checking file extensions, searching for suspicious patterns within file contents and detecting Base64-encoded content.

The tool accepts a directory as its input and cannot directly scan an individual file. However, the specified directory can contain just one file.

### Features

- Recursive directory scanning.
- Suspicious file extension detection.
- Regex-based pattern detection.
- Base64-encoded content detection.
- Automatic quarantine.
- JSON report generation.

### Usage

`python main.py scan <path_to_target_folder>`

### Example

`python main.py scan tests/file_tests`

### Example output

```json
   [ {
        "file": "D:\\All_Sem2_Labs\\Scripting&CodeAnalisys\\project\\tests\\file_tests\\secret.txt",
        "issues": [
            "Pattern detected: password",
            "Pattern detected: private",
            "Pattern detected: key",
            "Pattern detected: api_key"
        ],
        "timestamp": "2026-04-28T22:37:31.397104"
    }]
```

**Note:** The target directory must contain at least one file. A detected pattern does not necessarily mean that the file is malicious.

---

## 2. Network Scanner (`net-scan`)

The Network Scanner is a network analysis tool that checks one or multiple IP addresses for open ports within an authorised testing environment.

By default, the tool uses a predefined list of commonly used ports. It also supports custom port lists and network ranges specified using CIDR notation.

### Features

- Parallel port scanning.
- Timeout handling and randomisation.
- Support for CIDR ranges.
- Support for custom port lists.
- JSON report generation.

### Example output

```text
[OPEN] 192.168.1.1:80
[OPEN] 192.168.1.1:443
[Report Saved] reports\net_scan_20260429_200351.json

[NETWORK SCAN RESULTS]
192.168.1.1:80 -> open
192.168.1.1:443 -> open

Total open ports: 2
```

---

## 3. Packet Sniffer (`sniff`)

The Packet Sniffer is a lightweight network traffic analyser that captures TCP packets, classifies them and stores information about HTTP and HTTPS packets.

The tool also searches for potential credential leaks within the payloads of unencrypted HTTP packets using regex-based pattern matching.

Once the packet capture is complete, a JSON report containing the packet statistics and the results of the analysis is generated.

### Features

- Captures TCP packets from a selected network interface.
- Identifies HTTP and HTTPS packets and stores information about them.
- Detects potential credential leaks in unencrypted HTTP payloads.
- Collects packet statistics.
- Generates JSON reports.

### Available options

| Option | Description | Default value |
|--------|-------------|---------------|
| `--iface <interface_name>` | Specifies the network interface used for packet capture. | Default network interface |
| `--count <packet_number>` | Specifies the number of packets to capture before stopping and generating a report. | 50 |

### Example usage

**Using the default options**

`python main.py sniff`

**Specifying both the network interface and the packet count**

`python main.py sniff --iface Wi-Fi --count 200`

**Specifying only the packet count and using the default network interface**

`python -m ops.cli sniff --count 150`

### Example output

```json
{
    "stats": {
        "total_packets": 50,
        "http_packets": 0,
        "https_packets": 14,
        "credential_hits": 0
    },
    "captured_packets": [
        {
            "timestamp": "2026-05-01 01:23:57.684500",
            "type": "HTTPS",
            "src": "192.168.91.149",
            "dst": "20.189.173.16",
            "sport": 49620,
            "dport": 443
        }]
}
```

---

## 4. Web Scraper (`scrape`)

The Web Scraper is an automation tool that fetches and parses HTML pages to extract useful information, such as text content, links, metadata and email addresses.

By default, the tool extracts text from `<p>` elements. It also allows targeted content extraction through custom CSS selectors.

The extracted information is displayed in the terminal and saved in a JSON report.

### Features

- Fetches and parses HTML pages using `requests` and `BeautifulSoup`.
- Extracts text content from `<p>` elements or elements matching a custom CSS selector.
- Detects email addresses using regular expressions.
- Extracts links from web pages.
- Extracts page metadata.
- Saves the extracted information in JSON format.
- Formats terminal output using the `rich` module.

### Usage

**Default usage**

`python main.py scrape`

`python -m ops.cli scrape`

**Using a custom CSS selector**

`python main.py scrape --selector <css_selector>`

`python -m ops.cli scrape --selector <css_selector>`

### Example usage

`python main.py scrape https://www.nationalgeographic.com --selector div`

### Example output

<details>
<summary>Click to expand the JSON report</summary>

```json
{
    "url": "https://www.nationalgeographic.com",
    "title": "National Geographic | National Geographic",
    "meta_description": "Explore National Geographic. A world leader in geography, cartography and exploration.",
    "selector": "div",
    "content": [
        "Subscribefor full access to read stories from National Geographic.Latest StoriesThese state parks will show you another side of FloridaTravelThese state parks will show you another side of FloridaWhy cerulean is astonishingly difficult to makeScienceWhy cerulean is astonishingly difficult to make22 breathtaking Nat Geo pictures that will spark your curiosityPhotographyPhoto of the Day22 breathtaking Nat Geo pictures that will spark your curiosity9 of the best family-friendly ways to explore Myrtle BeachTravel9 of the best family-friendly ways to explore Myrtle BeachHow the Triple Crown became horse racing\u2019s biggest prizeHistory & CultureHow the Triple Crown became horse racing\u2019s biggest prizeFlorida\u2019s flamingos are back. Here\u2019s where to see them.TravelFlorida\u2019s flamingos are back. Here\u2019s where to see them.See More8 night sky events to see in MayScienceNight Sky Guide8 night sky events to see in May8 night sky events to see in MayThis tiny little seed is the best way to increase your fiberHealthThis tiny little seed is the best way to increase your fiberThis tiny little seed is the best way to increase your fiberReadThe ice that once saved bowhead whales is vanishing beneath themAnimalsThe ice that once saved bowhead whales is vanishing beneath themThe ice that once saved bowhead whales is vanishing beneath themReadEARTH MONTH 2026Learn how to explore the natural wonders found in your backyard\u2014and put your new knowledge to the test with a series of short quizzes.See more here.WONDER LESSONS: DAY 5Learn how to identify fossilsNational Geographic's Wonder Lessons will teach you how to navigate the stars, spot cloud"
    ],
    "emails": [],
    "links": [
        "https://www.nationalgeographic.com/impact",
        "https://www.nationalgeographic.com/travel/national-parks/article/lake-clark-national-park",
        "https://www.nationalgeographic.com/environment/topic/perpetual-planet",
        "https://www.nationalgeographic.com/health",
        "https://www.nationalgeographic.com/tv/show/94ad3635-e9e4-4d86-923d-bbfdf6f4ef6b",
        "https://www.nationalgeographic.com/travel/national-parks/article/rocky-mountain-national-park"]
}
```

</details>

---

## 5. SSH Automation Tool (`ssh`)

The SSH Automation Tool is a command-line utility that allows the user to establish and manage SSH connections to one or multiple remote hosts.

Unlike the previous tools, the SSH Automation Tool opens an interactive shell that maintains the state of the established connections between commands.

The user can connect to multiple hosts, execute commands on individual, selected or all connected hosts, close existing connections and generate a report containing the results.

### Features

- Interactive shell that maintains connection state between commands.
- Support for multiple simultaneous SSH connections.
- Support for password and private key authentication.
- Execution of multiple commands.
- Management of individual or multiple remote hosts.
- Report generation.

### Usage

**1. Open the interactive shell**

`ssh`

**2. Establish an SSH connection**

`connect --host <host_list> --username <username_list> --passwd <password> | --key <path_to_private_key_file>`

**3. Execute commands on the selected hosts**

`run --host <host_list> | --all --cmd <command_list>`

**4. Disconnect from the selected hosts**

`disconnect --host <host_list> | --all`

**5. Generate a report**

`report`

**6. Exit the interactive shell**

`exit`

### Example usage

The following example illustrates an interactive SSH session. The connection details are included for demonstration purposes only.

```text
ssh
connect --host <host> --username user --passwd <password>
run --host <host> --cmd "whoami" "ls -la"
disconnect --host <host>
report
exit
```

### Example output

```json
{
    "1.1.1.1": {
        "diagnostics": {
            "whois": null,
            "dns_ok": true,
            "ping_ok": true
        },
        "status": "connected",
        "commands": [
            {
                "timestamp": "2026-05-08T16:52:33.148520",
                "command": "whoami",
                "output": "user\n",
                "errors": "",
                "exit_status": 0
            }
        ]
    }
}
```

---

## 6. Web Automation Bot (`bot`)

The Web Automation Bot is a command-line utility that takes the URL of a web page as an argument and uses `selenium` to automate browser interaction and extract information from that page.

Once the data extraction is complete, the bot takes a screenshot of the web page and generates a report containing the collected information.

### Features

- Web automation through a single CLI command.
- Extraction of content from HTML elements such as `<p>`, `<h1>`–`<h6>` and `<a>`.
- Automatic screenshot capture.
- Report generation.
- Browser automation using `selenium`.

### Usage

`python -m ops.cli bot --url <web_page_url>`

`python main.py bot --utr <web_page_url>`

### Example usage

`python -m ops.cli bot --url https://nationalgeographic.com`

---

## 7. HTTP Dashboard (`serve`)

The HTTP Dashboard is a complementary tool that provides a web interface for viewing the reports and screenshots generated by the other tools.

By itself, the dashboard does not perform any analysis or generate new reports. It collects the existing reports and screenshots and displays them on a locally hosted web page.

### Features

- Local web-based dashboard.
- Visualisation of previously generated reports.
- Display of captured screenshots.
- Built-in HTTP server.

### Usage

`python -m ops.cli serve`

`python main.py bot serve`

### Example usage

`python -m ops.cli serve`

### Example output

`Starts the http server and opens the dashboard at http://localhost:8080`

---

## Required Modules Checklist

The following table contains the Python modules used throughout the project and the corresponding tools that make use of them.

| Module | Used by |
|--------|---------|
| `re` | `scan`, `scrape`, `sniff` |
| `argparse` | CLI (all tools) |
| `base64` | `scan` |
| `bs4` | `scrape` |
| `fnmatch` | `scan` |
| `shutil` | `scan` |
| `os` | `scan`, `ssh` |
| `datetime` | `scan`, `net-scan`, `scrape`, `serve`, `sniff`, `bot` |
| `pathlib` | `scan`, `net-scan`, `scrape`, `serve`, `sniff`, `bot` |
| `send2trash` | `scan` |
| `socket` | `net-scan`, `ssh` |
| `threading` | `net-scan` |
| `random` | `net-scan` |
| `itertools` | `net-scan` |
| `time` | `net-scan` |
| `json` | `scan`, `net-scan`, `scrape`, `serve`, `sniff`, `bot`, `ssh` |
| `requests` | `scrape` |
| `http` | `serve` |
| `email` | `serve` |
| `scapy` | `sniff` |
| `selenium` | `bot` |
| `paramiko` | `ssh` |
| `subprocess` | `ssh` |
| `whois` | `ssh` |

## Additional Modules

| Module | Used by | Purpose |
|--------|---------|---------|
| `rich` | CLI | Used inside `cli.py` to format terminal output and improve the readability of messages. |
| `ipaddress` | Network Scanner | Used to work with IP addresses and network ranges in CIDR notation. |
| `tabulate` | HTTP Dashboard | Used to format data and generate tables. |
| `shlex` | CLI | Used inside `cli.py` to split and parse shell-like commands while respecting quoted arguments. |
| `whois` | SSH Automation Tool | Used to perform WHOIS lookups across different operating systems. |