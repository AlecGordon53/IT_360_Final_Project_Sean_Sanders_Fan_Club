"""
baseline.py - Save and load baseline scan data to/from a JSON file.

The baseline is stored as a plain JSON file. Once written, treat it as
read-only so that future comparison scans can trust it as a reference point.
"""

import json
import os
from datetime import datetime


DEFAULT_BASELINE_FILE = "baseline.json"


def save_baseline(scan_data, output_path=DEFAULT_BASELINE_FILE):
    """
    Write scan results to a JSON baseline file.
    Includes a timestamp so we know when the baseline was taken.
    """
    baseline = {
        "created_at": datetime.now().isoformat(),
        "files": scan_data,
    }

    # If a previous baseline exists, make it writable before overwriting
    if os.path.exists(output_path):
        os.chmod(output_path, 0o644)

    with open(output_path, "w") as f:
        json.dump(baseline, f, indent=2)

    # Make the file read-only to protect baseline integrity
    os.chmod(output_path, 0o444)

    print(f"Baseline saved to '{output_path}' (read-only).")
    print(f"  {len(scan_data)} file(s) recorded.")
    return output_path


def load_baseline(baseline_path=DEFAULT_BASELINE_FILE):
    """
    Load a previously saved baseline JSON file.
    Returns the baseline dict, or raises FileNotFoundError if missing.
    """
    if not os.path.exists(baseline_path):
        raise FileNotFoundError(
            f"No baseline found at '{baseline_path}'. "
            "Run with --baseline first to create one."
        )

    with open(baseline_path, "r") as f:
        baseline = json.load(f)

    print(f"Loaded baseline from '{baseline_path}'.")
    print(f"  Created: {baseline.get('created_at', 'unknown')}")
    print(f"  {len(baseline.get('files', {}))} file(s) in baseline.")
    return baseline
