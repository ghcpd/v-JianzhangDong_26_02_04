#!/usr/bin/env python3
"""Auto-generated test to verify CI change: replace "3.10-dev" with "3.10".

This script checks that:
 - The workflow file `.github/workflows/test.yml` exists in the same tree
 - The `python-version` matrix contains `"3.10"` (with quotes in the file)
 - It does not contain `3.10-dev`
 - The other expected versions are present: pypy3, 3.6, 3.7, 3.8, 3.9

It writes a pass/fail summary to `logs/test_run.log` (creating the logs/ dir if needed).
"""

from __future__ import annotations

import os
import re
import sys
from typing import List

ROOT = os.path.dirname(os.path.abspath(__file__))
WORKFLOW_PATH = os.path.join(ROOT, ".github", "workflows", "test.yml")
LOGS_DIR = os.path.join(ROOT, "logs")
LOG_FILE = os.path.join(LOGS_DIR, "test_run.log")

EXPECTED_VERSIONS = ["pypy3", "3.6", "3.7", "3.8", "3.9", "3.10"]


def parse_python_versions_from_yaml(content: str) -> List[str]:
    """Extract the python-version list from the workflow YAML line.

    This uses a simple regex to find the first occurrence of the
    `python-version: [ ... ]` bracketed list and returns the items as
    unquoted strings with surrounding whitespace removed.
    """
    m = re.search(r"python-version:\s*\[(.*?)\]", content, re.S)
    if not m:
        return []
    inside = m.group(1)
    # Split on commas not in quotes is fine here because items don't contain commas
    parts = [p.strip() for p in inside.split(",")]
    # Remove surrounding quotes for comparison
    cleaned = [p.strip(' \"\'') for p in parts]
    return cleaned


def main() -> int:
    os.makedirs(LOGS_DIR, exist_ok=True)

    if not os.path.exists(WORKFLOW_PATH):
        msg = f"FAIL: Workflow file not found at {WORKFLOW_PATH}\n"
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(msg)
        print(msg)
        return 1

    with open(WORKFLOW_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    versions = parse_python_versions_from_yaml(content)

    errors = []

    if not versions:
        errors.append("Could not find a python-version array in the workflow file.")
    else:
        # Check presence and absence
        if "3.10-dev" in versions:
            errors.append("Found '3.10-dev' in the python-version list (should be removed).")
        if "3.10" not in versions:
            errors.append("Did not find '3.10' in the python-version list.")
        # Ensure the version is quoted in the file (YAML quirk)
        if '"3.10"' not in content and "'3.10'" not in content:
            errors.append('The version 3.10 is not quoted in the file (should appear as \"3.10\").')
        # Ensure other expected versions exist
        missing = [v for v in EXPECTED_VERSIONS if v not in versions]
        if missing:
            errors.append(f"Missing expected versions from the list: {missing}")

    if errors:
        msg = "FAIL: The workflow change did not meet the requirements.\n"
        msg += "Reasons:\n"
        for e in errors:
            msg += f" - {e}\n"
        msg += f"\nFound python-version items: {versions}\n"
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            f.write(msg)
        print(msg)
        return 1

    # All checks passed
    msg = "PASS: workflow updated correctly. python-version contains '3.10' and does not contain '3.10-dev'.\n"
    msg += f"Found python-version items: {versions}\n"
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(msg)
    print(msg)
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
