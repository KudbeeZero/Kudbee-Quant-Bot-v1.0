#!/usr/bin/env python3
"""After the hourly push: is every order in this run's journal also in the one on GitHub?

Fails the job if not, which sends the workflow's failure alert. Another run may have pushed since,
so GitHub may hold more orders than this run, never fewer.
"""
import json
import subprocess
import sys


def missing(local: list[dict], remote: list[dict]) -> list[str]:
    return sorted({p["id"] for p in local} - {p["id"] for p in remote})


def main() -> int:
    subprocess.run(["git", "fetch", "-q", "origin", "main"], check=True)
    remote = json.loads(subprocess.check_output(["git", "show", "FETCH_HEAD:data/journal.json"]))
    with open("data/journal.json") as fh:
        lost = missing(json.load(fh), remote)
    print(f"journal on GitHub: {len(remote)} orders, {len(lost)} missing")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main())
