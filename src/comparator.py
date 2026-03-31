"""
comparator.py - Compare a current scan against a saved baseline to detect changes.

Change categories:
  - ADDED    : file exists now but was not in the baseline
  - DELETED  : file was in the baseline but no longer exists
  - MODIFIED : file exists in both but hash or metadata has changed
  - UNCHANGED: file is identical in both scans
"""


def _hash_changed(baseline_file, current_file):
    """Return True if any hash value differs between the two file records."""
    for algo in ("sha256", "sha512", "md5"):
        b = baseline_file.get(algo)
        c = current_file.get(algo)
        # Only compare if both sides have a hash value
        if b is not None and c is not None and b != c:
            return True
    return False


def _metadata_changed(baseline_file, current_file):
    """
    Return a list of metadata fields that changed.
    Ignores 'accessed' (atime) since reads alone update it.
    """
    watch_fields = ["permissions", "owner", "group", "uid", "gid", "size_bytes", "modified"]
    changes = []
    for field in watch_fields:
        if baseline_file.get(field) != current_file.get(field):
            changes.append(field)
    return changes


def compare_scans(baseline_data, current_scan):
    """
    Diff a baseline dict (from baseline.load_baseline) against a fresh scan dict.

    Returns a dict with four keys:
      added, deleted, modified, unchanged
    Each value is a list of file paths, except 'modified' which is a list of
    dicts containing the path and details of what changed.
    """
    baseline_files = baseline_data.get("files", {})

    baseline_set = set(baseline_files.keys())
    current_set = set(current_scan.keys())

    added = sorted(current_set - baseline_set)
    deleted = sorted(baseline_set - current_set)
    unchanged = []
    modified = []

    for filepath in sorted(baseline_set & current_set):
        bf = baseline_files[filepath]
        cf = current_scan[filepath]

        hash_diff = _hash_changed(bf, cf)
        meta_diff = _metadata_changed(bf, cf)

        if hash_diff or meta_diff:
            change_detail = {
                "path": filepath,
                "hash_changed": hash_diff,
                "metadata_changed": meta_diff,
                "baseline": {
                    "sha256": bf.get("sha256"),
                    "permissions": bf.get("permissions"),
                    "owner": bf.get("owner"),
                    "group": bf.get("group"),
                    "size_bytes": bf.get("size_bytes"),
                    "modified": bf.get("modified"),
                },
                "current": {
                    "sha256": cf.get("sha256"),
                    "permissions": cf.get("permissions"),
                    "owner": cf.get("owner"),
                    "group": cf.get("group"),
                    "size_bytes": cf.get("size_bytes"),
                    "modified": cf.get("modified"),
                },
            }
            modified.append(change_detail)
        else:
            unchanged.append(filepath)

    return {
        "added": added,
        "deleted": deleted,
        "modified": modified,
        "unchanged": unchanged,
    }


def summarize_changes(diff):
    """Print a human-readable summary of changes to stdout."""
    print("\n=== Change Summary ===")
    print(f"  Added   : {len(diff['added'])}")
    print(f"  Deleted : {len(diff['deleted'])}")
    print(f"  Modified: {len(diff['modified'])}")
    print(f"  Unchanged: {len(diff['unchanged'])}")

    if diff["added"]:
        print("\n[+] New files:")
        for p in diff["added"]:
            print(f"    {p}")

    if diff["deleted"]:
        print("\n[-] Deleted files:")
        for p in diff["deleted"]:
            print(f"    {p}")

    if diff["modified"]:
        print("\n[~] Modified files:")
        for change in diff["modified"]:
            flags = []
            if change["hash_changed"]:
                flags.append("content changed")
            if change["metadata_changed"]:
                flags.append(f"metadata: {', '.join(change['metadata_changed'])}")
            print(f"    {change['path']} ({'; '.join(flags)})")
