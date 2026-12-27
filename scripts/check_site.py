"""Check the built site: it shows the release's facts, its local files and anchors
exist, and no template code is left. Usage: check_site.py SITE_DIR RELEASE_JSON"""
import json
import re
import sys
from pathlib import Path

site, rel = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
page = (site / "index.html").read_text(encoding="utf-8")
problems = []

wanted = [f">v{rel['version']}", rel["mcpb"]]
if rel.get("tools_total"):
    wanted.append(f"{rel['tools_total']} tools, from requirement to fab files")
if rel.get("summary"):
    wanted.append(f"New in v{rel['version']}:")
problems += [f"the page does not show: {w}" for w in wanted if w not in page]
if rel.get("registry") is not ("<h3>MCP Registry</h3>" in page) and "registry" in rel:
    problems.append("the MCP Registry card doesn't match the registry")
if re.search(r"\{\{|\{%", page):
    problems.append("unrendered Liquid")

ids = set(re.findall(r'\bid="([^"]+)"', page))
problems += [f"no element for #{a}" for a in re.findall(r'href="#([^"]+)"', page) if a not in ids]
for ref in set(re.findall(r'(?:src|href|poster)="/([^"#]+)"', page)):
    if not (site / ref).exists():
        problems.append(f"missing file: /{ref}")
for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
    json.loads(block)
if json.loads((site / "release.json").read_text(encoding="utf-8")).get("version") != rel["version"]:
    problems.append("/release.json is from another release")

for p in problems:
    print(f"::error::{p}")
print(f"Site shows v{rel['version']}, {len(problems)} problems")
sys.exit(bool(problems))
