# IT_360_Final_Project
A linux based digital forensics tool that is designed to generate hash values, timestamps, permission and ownership properties as well as any changes made. AI will be used to highlight any high risk changes, as well as generate a report on the findings.

## Team Members
- Alec Gordon
- Chris Vandergriff
- Matt Huska

## Project Idea
This project involves us creating a Linux based forensics tool that monitors file integrity and detects system changes. The purpose of this tool is to help the user identify potential system tampering by tracking changes to files over time. This tool is designed to support forensic investigations by collecting and reporting evidence. The tool begins by creating a baseline of selected files and directories. During this initial scan, it records hash values, file permissions, ownership information, and timestamps for each file. This baseline serves as a trusted reference point and is stored in a read only format to preserve its integrity. All future scans will rely on this baseline to determine whether changes have been made. Any differences will be flagged and recorded. After the data is collected, AI will be used to generate a report summarizing and highlighting any findings.

## Video Presentation
*Link will be added after recording.*

---

## Features
- **Baseline scanning** — records SHA-256, SHA-512, and MD5 hashes alongside file permissions, ownership, and timestamps
- **Change detection** — compares any subsequent scan to the baseline and classifies files as Added, Deleted, Modified, or Unchanged
- **AI forensic analysis** — sends detected changes to the Sushi AI server to identify high-risk modifications and assign risk levels (HIGH / MEDIUM / LOW / INFO)
- **Report generation** — writes a structured plain-text forensic report for documentation and evidence

---

## Repository Structure
```
├── src/
│   ├── main.py          # CLI entry point
│   ├── scanner.py       # File metadata collection and hashing
│   ├── baseline.py      # Baseline save/load (JSON)
│   ├── comparator.py    # Diff logic between baseline and current scan
│   └── reporter.py      # AI analysis and report generation
├── docs/
│   └── final_report.pdf # Written project report
├── data/                # Sample files for demonstration
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup

### Prerequisites
- Linux (or WSL on Windows)
- Python 3.8 or higher
- Must be connected to the Illinois State University network to reach the Sushi AI server

### Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### AI Configuration (optional)
The tool defaults to the school's Sushi AI server (`http://sushi.it.ilstu.edu:8080/api`) using the `qwen3-vl:235b` model. To override these defaults, set environment variables before running:

```bash
export AI_BASE_URL="http://sushi.it.ilstu.edu:8080/api"
export AI_MODEL="qwen3-vl:235b"
export AI_API_KEY="your-key-if-required"
```

---

## Usage

### Step 1 — Create a baseline
Scan a directory and save the baseline. The baseline file is automatically made read-only to protect its integrity.

```bash
python src/main.py --baseline /path/to/directory
```

This creates `baseline.json` in the current directory.

### Step 2 — Run a comparison scan
Compare the current state of the directory to the baseline:

```bash
python src/main.py --scan /path/to/directory
```

### Step 3 — Generate an AI forensic report
Add `--report` to produce a full AI-analyzed report:

```bash
python src/main.py --scan /path/to/directory --report
```

The report is saved as `report_<timestamp>.txt`.

### Custom baseline file location
```bash
python src/main.py --baseline /etc --output /tmp/etc_baseline.json
python src/main.py --scan /etc --baseline-file /tmp/etc_baseline.json --report
```

---

## Example Output

```
Scanning 42 file(s) in '/home/user/docs'...
  [OK] /home/user/docs/config.txt
  [OK] /home/user/docs/notes.md
  ...

=== Change Summary ===
  Added   : 1
  Deleted : 0
  Modified: 2
  Unchanged: 39

[+] New files:
    /home/user/docs/suspicious_script.sh

[~] Modified files:
    /home/user/docs/config.txt (content changed; metadata: permissions)
    /home/user/docs/notes.md (content changed)

Requesting AI forensic analysis...
Report written to 'report_20260413_142301.txt'.
```
