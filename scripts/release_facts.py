"""Build _data/release.json from the latest SilkRein release.

Usage: python3 -I scripts/release_facts.py REL_JSON TAG_DIR REGISTRY_JSON OUT_JSON

REL_JSON       the GitHub API's /releases/latest answer for gchen19/SilkRein
TAG_DIR        a folder holding pyproject.toml (packages/silkrein), manifest.json
               (mcpb) and tool_groups.json (evals), fetched at that release's tag
REGISTRY_JSON  the MCP Registry's answer for SilkRein's latest version, or a
               missing or empty file when it has no entry
OUT_JSON       _data/release.json, rewritten. A fact this script can't read is
               warned about and left out, and the page hides it, rather than show
               a value from an older release or fail the build

It also warns about any tool named on the page (_data/capabilities.yml) that the
release doesn't have.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REGISTRY_NAME = "io.github.gchen19/silkrein"


def warn(msg: str) -> None:
    print(f"::warning::{msg}")


def summary_from_notes(body: str, tag: str) -> str:
    """The release notes' first paragraph, on one line. Links that are relative to
    the SilkRein repo are made absolute, since they would break on this site."""
    body = re.sub(r"\]\((?!https?://|#|mailto:)(?:\./)?([^)\s]+)\)",
                  rf"](https://github.com/gchen19/SilkRein/blob/{tag}/\1)", body)
    for para in re.split(r"\n\s*\n", body.strip()):
        para = para.strip()
        if para and not para.startswith("#"):
            text = " ".join(line.strip() for line in para.splitlines())
            kept = [s for s in re.split(r"(?<=[.!?])\s+", text)
                    if not re.search(r"\bbelow\b", s, re.I)]
            return " ".join(kept)
    return ""


def tool_facts(tag: Path) -> dict:
    data = json.loads((tag / "tool_groups.json").read_text(encoding="utf-8"))
    groups = {name: set(g["tools"]) for name, g in data["groups"].items()}
    profiles = {
        name: set(p.get("tools", [])).union(*(groups[g] for g in p["groups"]))
        for name, p in data["profiles"].items()
    }
    everything = set().union(*groups.values())
    facts = {"tools_total": len(everything),
             "profiles": {name: len(tools) for name, tools in profiles.items()}}

    page = Path(__file__).resolve().parent.parent / "_data" / "capabilities.yml"
    named = {t.strip() for line in re.findall(r"tools: \[([^\]]*)\]", page.read_text(encoding="utf-8"))
             for t in line.split(",")}
    for tool in sorted(named - everything):
        warn(f"The page names the tool {tool}, which this release doesn't have")

    config = json.loads((tag / "manifest.json").read_text(encoding="utf-8"))["user_config"]
    on = [key.removeprefix("tools_") for key, v in config.items()
          if key.startswith("tools_") and v.get("default") is True]
    # The page says "design and review", so only give the number while that holds.
    if sorted(on) == ["design", "review"]:
        facts["tools_bundle"] = len(profiles["design"] | profiles["review"])
    else:
        warn(f"The extension now starts with {on}; update the sentence in index.html")
    return facts


def package_facts(tag: Path) -> dict:
    text = (tag / "pyproject.toml").read_text(encoding="utf-8")
    python = re.search(r'^requires-python = ">=(3\.\d+)"', text, re.M)
    if not python:
        raise ValueError("no requires-python in pyproject.toml")
    return {"python_min": python[1], "alpha": ":: 3 - Alpha" in text}


def in_registry(path: Path) -> bool:
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        return False
    return json.loads(path.read_text(encoding="utf-8")).get("server", {}).get("name") == REGISTRY_NAME


def main(rel_path: str, tag_dir: str, registry: str, out_path: str) -> None:
    rel = json.loads(Path(rel_path).read_text(encoding="utf-8"))
    tag = Path(tag_dir)
    version = rel["tag_name"].removeprefix("v")
    mcpbs = [a["name"] for a in rel.get("assets", []) if a["name"].endswith(".mcpb")]
    data = {
        "version": version,
        "url": rel["html_url"],
        "date": rel.get("published_at") or "",
        "mcpb": mcpbs[0] if mcpbs else f"silkrein-{version}.mcpb",
        "summary": summary_from_notes(rel.get("body") or "", rel["tag_name"]),
    }
    for label, read in (("package facts", lambda: package_facts(tag)),
                        ("tool counts", lambda: tool_facts(tag)),
                        ("registry entry", lambda: {"registry": in_registry(Path(registry))})):
        try:
            data.update(read())
        except (OSError, ValueError, KeyError) as e:
            warn(f"Could not read the {label} of SilkRein {rel['tag_name']}: {e}")
    Path(out_path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
