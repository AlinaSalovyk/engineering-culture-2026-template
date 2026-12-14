#!/usr/bin/env python3
"""Перевірка живості сервісу через `/health`: 0, якщо 200 OK, інакше ненульовий код."""

from __future__ import annotations

import sys
import urllib.error
import urllib.request

TIMEOUT = 3.0


def main(argv: list[str]) -> int:
    if len(argv) < 2 or not argv[1].strip():
        print("Використання: python3 tools/healthcheck.py <url>", file=sys.stderr)
        return 2

    base = argv[1].strip().rstrip("/")
    url = f"{base}/health"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as response:
            return 0 if response.status == 200 else 1
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError) as error:
        print(f"Healthcheck failed for {url}: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
