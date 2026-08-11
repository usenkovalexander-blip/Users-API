#!/usr/bin/env python3
"""Проверка всех эндпоинтов Users API."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from typing import Any
from uuid import uuid4


class ApiTestError(Exception):
    pass


def api_request(
    method: str,
    url: str,
    body: dict[str, Any] | None = None,
) -> tuple[int, dict[str, Any] | str | None]:
    data = None
    headers = {"Accept": "application/json"}

    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            raw = response.read().decode("utf-8")
            status = response.status
    except urllib.error.HTTPError as exc:
        status = exc.code
        raw = exc.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise ApiTestError(f"Не удалось подключиться к {url}: {exc.reason}") from exc

    if not raw:
        return status, None

    try:
        return status, json.loads(raw)
    except json.JSONDecodeError:
        return status, raw


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"  OK   {name}")
        return
    message = f"  FAIL {name}"
    if detail:
        message += f" — {detail}"
    raise ApiTestError(message)


def run_tests(base_url: str) -> None:
    base = base_url.rstrip("/")
    username = f"test_{uuid4().hex[:8]}"
    user_id: int | None = None

    print(f"Testing API at {base}\n")

    print("1. GET /health")
    status, payload = api_request("GET", f"{base}/health")
    check("status 200", status == 200, f"got {status}")
    check("status ok", isinstance(payload, dict) and payload.get("status") == "ok", str(payload))

    print("2. POST /users")
    status, payload = api_request(
        "POST",
        f"{base}/users",
        {"name": username, "tags": ["vip"], "password": "secret123"},
    )
    check("status 201", status == 201, f"got {status}")
    check("response has id", isinstance(payload, dict) and "id" in payload, str(payload))
    user_id = int(payload["id"])  # type: ignore[index]

    print("3. GET /users/{name}")
    status, payload = api_request("GET", f"{base}/users/{username}")
    check("status 200", status == 200, f"got {status}")
    check("correct name", isinstance(payload, dict) and payload.get("name") == username, str(payload))
    check(
        "tags include vip and new",
        isinstance(payload, dict)
        and "vip" in payload.get("tags", [])
        and "new" in payload.get("tags", []),
        str(payload),
    )

    print("4. POST /users/{user_id}/password")
    status, payload = api_request(
        "POST",
        f"{base}/users/{user_id}/password",
        {"password": "new-secret"},
    )
    check("status 204", status == 204, f"got {status}")

    print("5. POST /users/{user_id}/active")
    status, payload = api_request("POST", f"{base}/users/{user_id}/active")
    check("status 204", status == 204, f"got {status}")

    print("6. GET /active-users")
    status, payload = api_request("GET", f"{base}/active-users")
    check("status 200", status == 200, f"got {status}")
    check(
        "user_id in active list",
        isinstance(payload, dict) and user_id in payload.get("user_ids", []),
        str(payload),
    )

    print("\nAll endpoint checks passed.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Test all Users API endpoints")
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000",
        help="Base URL (default: http://127.0.0.1:8000)",
    )
    args = parser.parse_args()

    try:
        run_tests(args.url)
    except ApiTestError as exc:
        print(f"\n{exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
