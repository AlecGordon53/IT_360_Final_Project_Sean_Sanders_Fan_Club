"""
scanner.py - Collects file metadata and cryptographic hashes for a given path.
"""

import os
import hashlib
import stat
import pwd
import grp
from datetime import datetime


def compute_hashes(filepath):
    """
    Compute MD5, SHA-256, and SHA-512 hashes for a file.
    Returns a dict with all three hashes, or None values if the file can't be read.
    """
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    sha512 = hashlib.sha512()

    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                md5.update(chunk)
                sha256.update(chunk)
                sha512.update(chunk)
        return {
            "md5": md5.hexdigest(),
            "sha256": sha256.hexdigest(),
            "sha512": sha512.hexdigest(),
        }
    except (PermissionError, OSError) as e:
        return {"md5": None, "sha256": None, "sha512": None, "error": str(e)}


def get_file_metadata(filepath):
    """
    Gather stat-based metadata for a file: permissions, owner, group, timestamps, size.
    """
    try:
        st = os.stat(filepath)

        # Resolve owner and group names; fall back to numeric IDs if names unavailable
        try:
            owner = pwd.getpwuid(st.st_uid).pw_name
        except KeyError:
            owner = str(st.st_uid)

        try:
            group = grp.getgrgid(st.st_gid).gr_name
        except KeyError:
            group = str(st.st_gid)

        return {
            "size_bytes": st.st_size,
            "permissions": oct(stat.S_IMODE(st.st_mode)),
            "owner": owner,
            "group": group,
            "uid": st.st_uid,
            "gid": st.st_gid,
            "modified": datetime.fromtimestamp(st.st_mtime).isoformat(),
            "accessed": datetime.fromtimestamp(st.st_atime).isoformat(),
            "created": datetime.fromtimestamp(st.st_ctime).isoformat(),
        }
    except (PermissionError, OSError) as e:
        return {"error": str(e)}


def scan_path(target_path):
    """
    Recursively scan a file or directory.
    Returns a dict mapping each file path to its metadata and hashes.
    """
    results = {}

    # Normalize to absolute path
    target_path = os.path.abspath(target_path)

    if os.path.isfile(target_path):
        paths_to_scan = [target_path]
    elif os.path.isdir(target_path):
        paths_to_scan = []
        for root, dirs, files in os.walk(target_path):
            # Sort for consistent ordering
            dirs.sort()
            for filename in sorted(files):
                paths_to_scan.append(os.path.join(root, filename))
    else:
        raise ValueError(f"Path does not exist or is not accessible: {target_path}")

    print(f"Scanning {len(paths_to_scan)} file(s) in '{target_path}'...")

    for filepath in paths_to_scan:
        metadata = get_file_metadata(filepath)
        hashes = compute_hashes(filepath)
        results[filepath] = {**metadata, **hashes}
        print(f"  [OK] {filepath}")

    return results
