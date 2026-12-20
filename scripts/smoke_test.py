#!/usr/bin/env python3
"""Read-only live smoke test for https://mcp.roboad.ai/mcp.

Standard library only. Makes zero paid tool calls (does NOT invoke scan_website):
verifies SEP-1649 server-card, host isolation (404 on /), method enforcement
(405 on GET /mcp), and zero-auth Streamable HTTP tools/list exposing
`scan_website` and `get_site_report`.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

MCP_ORIGIN = "https://mcp.roboad.ai"
MCP_URL = f"{MCP_ORIGIN}/mcp"
SERVER_CARD_URL = f"{MCP_ORIGIN}/.well-known/mcp/server-card.json"
TIMEOUT = 15
USER_AGENT = "roboad-plugin-smoke/1"


def _request(url: str, *, method: str = "GET", body: bytes | None = None, headers: dict[str, str] | None = None) -> tuple[int, str]:
    req_headers = {"User-Agent": USER_AGENT, **(headers or {})}
    req = urllib.request.Request(url, data=body, headers=req_headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def main() -> int:
    failures: list[str] = []

    # 1. SEP-1649 server card
    status, body = _request(SERVER_CARD_URL)
    if status != 200:
        failures.append(f"GET {SERVER_CARD_URL} returned HTTP {status}")
    else:
        card = json.loads(body)
        if card.get("endpoint") != MCP_URL:
            failures.append(f"server-card endpoint mismatch: {card.get('endpoint')!r}")
        if card.get("authentication", {}).get("required") is not False:
            failures.append("server-card must advertise authentication.required=false")

    # 2. Host isolation: marketing root must 404 on mcp.roboad.ai
    root_status, _ = _request(f"{MCP_ORIGIN}/")
    if root_status != 404:
        failures.append(f"Expected 404 on {MCP_ORIGIN}/ for host isolation, got {root_status}")

    # 3. GET /mcp must return 405
    get_status, _ = _request(MCP_URL)
    if get_status != 405:
        failures.append(f"Expected 405 on GET {MCP_URL}, got {get_status}")

    # 4. Zero-auth POST /mcp tools/list
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list",
        "params": {},
    }).encode("utf-8")
    post_status, post_body = _request(
        MCP_URL,
        method="POST",
        body=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    if post_status != 200:
        failures.append(f"POST {MCP_URL} tools/list returned HTTP {post_status}: {post_body[:200]}")
    else:
        parsed = json.loads(post_body)
        tools = [t.get("name") for t in parsed.get("result", {}).get("tools", [])]
        if tools != ["scan_website", "get_site_report"]:
            failures.append(f"Unexpected tool catalog: {tools!r}")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        return 1

    print("smoke_test: OK (server-card, host isolation, GET 405, zero-auth tools/list)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
