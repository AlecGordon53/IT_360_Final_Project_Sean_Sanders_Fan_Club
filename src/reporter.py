"""
reporter.py - AI-powered analysis and report generation.

Uses an OpenAI-compatible API (configurable via environment variables) pointed
at the school's Sushi AI server (http://sushi.it.ilstu.edu:8080).

Environment variables:
  AI_BASE_URL  - Base URL for the AI server (default: http://sushi.it.ilstu.edu:8080/api)
  AI_API_KEY   - API key for authentication (default: empty, may not be required)
  AI_MODEL     - Model name to use (default: qwen3-vl:235b)
"""

import os
from datetime import datetime


def _build_prompt(diff, baseline_created_at):
    """
    Build the prompt sent to the AI model describing all detected changes.
    """
    lines = [
        "You are a digital forensics analyst. Review the following file system changes",
        f"detected between a baseline (taken {baseline_created_at}) and a current scan.",
        "Identify which changes are high-risk or suspicious (e.g., unexpected permission",
        "escalation, content modification of system files, new executables, deleted logs).",
        "Group your findings by risk level (HIGH / MEDIUM / LOW / INFO) and explain why",
        "each change is notable. Be concise and professional.\n",
        "=== CHANGES DETECTED ===\n",
    ]

    if diff["added"]:
        lines.append(f"ADDED FILES ({len(diff['added'])}):")
        for p in diff["added"]:
            lines.append(f"  + {p}")
        lines.append("")

    if diff["deleted"]:
        lines.append(f"DELETED FILES ({len(diff['deleted'])}):")
        for p in diff["deleted"]:
            lines.append(f"  - {p}")
        lines.append("")

    if diff["modified"]:
        lines.append(f"MODIFIED FILES ({len(diff['modified'])}):")
        for change in diff["modified"]:
            flags = []
            if change["hash_changed"]:
                flags.append("content/hash changed")
            if change["metadata_changed"]:
                flags.append(f"metadata changed: {', '.join(change['metadata_changed'])}")
            lines.append(f"  ~ {change['path']}")
            lines.append(f"      Changes: {', '.join(flags)}")
            b = change["baseline"]
            c = change["current"]
            if change["hash_changed"]:
                lines.append(f"      SHA256 (before): {b.get('sha256')}")
                lines.append(f"      SHA256 (after) : {c.get('sha256')}")
            if "permissions" in change["metadata_changed"]:
                lines.append(f"      Permissions (before): {b.get('permissions')}")
                lines.append(f"      Permissions (after) : {c.get('permissions')}")
            if "owner" in change["metadata_changed"] or "group" in change["metadata_changed"]:
                lines.append(f"      Owner/Group (before): {b.get('owner')}/{b.get('group')}")
                lines.append(f"      Owner/Group (after) : {c.get('owner')}/{c.get('group')}")
        lines.append("")

    lines.append(f"UNCHANGED FILES: {len(diff['unchanged'])}")
    lines.append("\nProvide your forensic analysis and risk assessment below:")

    return "\n".join(lines)


def analyze_with_ai(diff, baseline_created_at):
    """
    Send the diff to an OpenAI-compatible AI server for forensic analysis.
    Returns the AI's response text, or an error message if the call fails.
    """
    try:
        from openai import OpenAI
    except ImportError:
        return (
            "[AI analysis unavailable] The 'openai' package is not installed.\n"
            "Run: pip install openai"
        )

    base_url = os.environ.get("AI_BASE_URL", "http://sushi.it.ilstu.edu:8080/api")
    api_key = os.environ.get("AI_API_KEY", "sushi")
    model = os.environ.get("AI_MODEL", "qwen3-vl:235b")

    client = OpenAI(base_url=base_url, api_key=api_key)
    prompt = _build_prompt(diff, baseline_created_at)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"[AI analysis failed] {e}"


def generate_report(diff, baseline_created_at, scan_path, output_path=None):
    """
    Generate a full forensic report combining the change diff and AI analysis.
    Writes a plain-text report to output_path (default: report_<timestamp>.txt).
    Returns the path to the written report.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    if output_path is None:
        output_path = f"report_{timestamp}.txt"

    print("\nRequesting AI forensic analysis...")
    ai_analysis = analyze_with_ai(diff, baseline_created_at)

    lines = [
        "=" * 70,
        "         DIGITAL FORENSICS FILE INTEGRITY REPORT",
        "=" * 70,
        f"Report Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"Scanned Path     : {scan_path}",
        f"Baseline Taken   : {baseline_created_at}",
        "",
        "-" * 70,
        "CHANGE SUMMARY",
        "-" * 70,
        f"  Files Added    : {len(diff['added'])}",
        f"  Files Deleted  : {len(diff['deleted'])}",
        f"  Files Modified : {len(diff['modified'])}",
        f"  Files Unchanged: {len(diff['unchanged'])}",
        "",
    ]

    if diff["added"]:
        lines += ["-" * 70, "ADDED FILES", "-" * 70]
        for p in diff["added"]:
            lines.append(f"  + {p}")
        lines.append("")

    if diff["deleted"]:
        lines += ["-" * 70, "DELETED FILES", "-" * 70]
        for p in diff["deleted"]:
            lines.append(f"  - {p}")
        lines.append("")

    if diff["modified"]:
        lines += ["-" * 70, "MODIFIED FILES", "-" * 70]
        for change in diff["modified"]:
            lines.append(f"\n  ~ {change['path']}")
            if change["hash_changed"]:
                lines.append(f"    Content changed (hash mismatch)")
                lines.append(f"    SHA256 before: {change['baseline'].get('sha256')}")
                lines.append(f"    SHA256 after : {change['current'].get('sha256')}")
            if change["metadata_changed"]:
                lines.append(f"    Metadata changed: {', '.join(change['metadata_changed'])}")
                for field in change["metadata_changed"]:
                    before = change["baseline"].get(field)
                    after = change["current"].get(field)
                    lines.append(f"      {field}: {before!r} -> {after!r}")
        lines.append("")

    lines += [
        "-" * 70,
        "AI FORENSIC ANALYSIS",
        "-" * 70,
        ai_analysis,
        "",
        "=" * 70,
        "END OF REPORT",
        "=" * 70,
    ]

    report_text = "\n".join(lines)

    with open(output_path, "w") as f:
        f.write(report_text)

    print(f"\nReport written to '{output_path}'.")
    return output_path, report_text
