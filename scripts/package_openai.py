"""Create a reproducible, allowlisted OpenAI submission bundle."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import argparse

from validate_manifests import ROOT, validate_all

FILES = (
    ".codex-plugin/plugin.json",
    "mcp.codex.json",
    "assets/roboad-r.png",
    "skills/roboad-site-scan/SKILL.md",
    "LICENSE",
)


def package(output: Path) -> None:
    if errors := validate_all():
        raise ValueError(errors)
    with ZipFile(output, "x") as archive:
        for name in FILES:
            entry = ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (ROOT / name).read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    package(parser.parse_args().output)
