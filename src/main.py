"""
main.py - CLI entry point for the Linux-Based Digital Forensics Tool.

Usage:
  python main.py --baseline <path>           Create a new baseline scan
  python main.py --scan <path>               Compare current state to baseline
  python main.py --scan <path> --report      Compare and generate an AI report
  python main.py --baseline <path> --output baseline.json
  python main.py --scan <path> --baseline-file custom_baseline.json --report
"""

import argparse
import sys
import os

# Add the src directory to the path so modules import correctly
sys.path.insert(0, os.path.dirname(__file__))

from scanner import scan_path
from baseline import save_baseline, load_baseline
from comparator import compare_scans, summarize_changes
from reporter import generate_report


def cmd_baseline(args):
    """Create a new baseline scan of the target path."""
    print(f"Creating baseline for: {args.path}")
    scan_data = scan_path(args.path)
    save_baseline(scan_data, args.output)


def cmd_scan(args):
    """Scan the target path and compare against the saved baseline."""
    print(f"Loading baseline: {args.baseline_file}")
    baseline_data = load_baseline(args.baseline_file)

    print(f"\nScanning current state of: {args.path}")
    current_scan = scan_path(args.path)

    diff = compare_scans(baseline_data, current_scan)
    summarize_changes(diff)

    if args.report:
        baseline_created_at = baseline_data.get("created_at", "unknown")
        report_path, _ = generate_report(
            diff,
            baseline_created_at,
            scan_path=args.path,
            output_path=args.report_output,
        )
        print(f"\nFull report saved to: {report_path}")
    else:
        total_changes = len(diff["added"]) + len(diff["deleted"]) + len(diff["modified"])
        if total_changes == 0:
            print("\nNo changes detected. System matches baseline.")
        else:
            print(f"\n{total_changes} change(s) detected. Run with --report to generate AI analysis.")


def main():
    parser = argparse.ArgumentParser(
        description="Linux-Based Digital Forensics File Integrity Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a baseline of /etc
  python main.py --baseline /etc

  # Scan /etc and compare to baseline (no report)
  python main.py --scan /etc

  # Scan /etc and generate an AI forensic report
  python main.py --scan /etc --report

  # Use a custom baseline file location
  python main.py --baseline /home/user/docs --output /tmp/docs_baseline.json
  python main.py --scan /home/user/docs --baseline-file /tmp/docs_baseline.json --report
        """,
    )

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--baseline",
        metavar="PATH",
        dest="path",
        help="Create a new baseline scan of PATH",
    )
    mode.add_argument(
        "--scan",
        metavar="PATH",
        dest="path",
        help="Scan PATH and compare against saved baseline",
    )

    parser.add_argument(
        "--output",
        default="baseline.json",
        help="Baseline output file (used with --baseline, default: baseline.json)",
    )
    parser.add_argument(
        "--baseline-file",
        default="baseline.json",
        help="Baseline file to compare against (used with --scan, default: baseline.json)",
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate an AI-powered forensic report (used with --scan)",
    )
    parser.add_argument(
        "--report-output",
        default=None,
        metavar="FILE",
        help="Output path for the report (default: report_<timestamp>.txt)",
    )

    args = parser.parse_args()

    # Determine which mode was triggered based on which flag was used
    if "--baseline" in sys.argv:
        cmd_baseline(args)
    else:
        cmd_scan(args)


if __name__ == "__main__":
    main()
