#!/usr/bin/env python3
"""Validate RoboAd plugin manifests, zero-auth invariants, skills, and versions.

Standard library only.

Usage:
  python3 scripts/validate_manifests.py
  python3 scripts/validate_manifests.py --tag v0.1.0
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_MCP_URL = "https://mcp.roboad.ai/mcp"
EXPECTED_REGISTRY_NAME = "ai.roboad/mcp"
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")

VERSIONED_MANIFESTS = (
    ".antigravity-plugin/plugin.json",
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".grok-plugin/plugin.json",
    "gemini-extension.json",
    "server.json",
)


def _load_json(rel_path: str) -> dict:
    path = ROOT / rel_path
    if not path.is_file():
        raise AssertionError(f"Missing required manifest: {rel_path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_all(*, expected_tag: str | None = None) -> list[str]:
    errors: list[str] = []

    versions: dict[str, str] = {}
    for rel in VERSIONED_MANIFESTS:
        try:
            data = _load_json(rel)
        except Exception as exc:
            errors.append(str(exc))
            continue
        ver = data.get("version")
        if not isinstance(ver, str) or not SEMVER_RE.match(ver):
            errors.append(f"{rel}: invalid semver version {ver!r}")
        else:
            versions[rel] = ver

    unique_versions = set(versions.values())
    if len(unique_versions) != 1:
        errors.append(f"Version mismatch across manifests: {versions}")

    if expected_tag:
        stripped = expected_tag.removeprefix("v")
        if unique_versions and stripped not in unique_versions:
            errors.append(
                f"Tag {expected_tag!r} does not match manifest versions {sorted(unique_versions)}"
            )

    for rel in (".mcp.json", "mcp_config.json", "gemini-extension.json", "mcp.codex.json"):
        expected = {"url": EXPECTED_MCP_URL}
        if rel != "mcp_config.json":
            expected["type"] = "http"
        if rel == "mcp.codex.json":
            expected["extensions"] = {"com.openai": {"auth": {"type": "none"}}}
        if _load_json(rel).get("mcpServers") != {"roboad": expected}:
            errors.append(f"{rel}: expected only the public RoboAd server without credentials")

    for rel in (".codex-plugin/plugin.json", ".grok-plugin/plugin.json"):
        config = "./mcp.codex.json" if rel.startswith(".codex-plugin") else "./.mcp.json"
        if _load_json(rel).get("mcpServers") != config:
            errors.append(f"{rel}: use {config}")
    codex = _load_json(".codex-plugin/plugin.json")
    if len(codex["interface"]["shortDescription"]) > 30:
        errors.append("OpenAI subtitle must be 30 characters or fewer")
    capabilities = codex["interface"].get("capabilities")
    if not isinstance(capabilities, list) or not capabilities or not all(
        isinstance(item, str) and item.strip() for item in capabilities
    ):
        errors.append("OpenAI requires a list of capabilities")
    cases = codex["extensions"]["com.openai"]["review"]["test_cases"]
    if len(cases["positive"]) != 5 or len(cases["negative"]) != 3:
        errors.append("Expected five positive and three negative review cases")
    if not (ROOT / "assets/roboad-r.png").is_file():
        errors.append("Missing directory icon")

    # Claude marketplace entry
    marketplace = _load_json(".claude-plugin/marketplace.json")
    plugins = marketplace.get("plugins")
    if not isinstance(plugins, list) or not any(
        isinstance(p, dict) and p.get("name") == "roboad" for p in plugins
    ):
        errors.append(".claude-plugin/marketplace.json: missing roboad plugin entry")

    # Official MCP Registry server.json
    server = _load_json("server.json")
    if server.get("name") != EXPECTED_REGISTRY_NAME:
        errors.append(f"server.json: expected name={EXPECTED_REGISTRY_NAME}, got {server.get('name')!r}")
    desc = server.get("description", "")
    if not isinstance(desc, str) or not (1 <= len(desc) <= 100):
        errors.append(f"server.json: description length must be 1..100 chars (got {len(desc)})")
    remotes = server.get("remotes")
    if not isinstance(remotes, list) or not any(
        isinstance(r, dict)
        and r.get("type") == "streamable-http"
        and r.get("url") == EXPECTED_MCP_URL
        for r in remotes
    ):
        errors.append(f"server.json: missing streamable-http remote for {EXPECTED_MCP_URL}")

    # Skill frontmatter check
    skill_path = ROOT / "skills/roboad-site-scan/SKILL.md"
    if not skill_path.is_file():
        errors.append("Missing skills/roboad-site-scan/SKILL.md")
    else:
        text = skill_path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "name: roboad-site-scan\n" not in text:
            errors.append("skills/roboad-site-scan/SKILL.md: missing valid YAML frontmatter name")
        if "description:" not in text.split("---", 2)[1]:
            errors.append("skills/roboad-site-scan/SKILL.md: missing YAML frontmatter description")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default=None, help="Optional release tag (e.g. v0.1.0)")
    args = parser.parse_args()

    errors = validate_all(expected_tag=args.tag)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print("validate_manifests: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
