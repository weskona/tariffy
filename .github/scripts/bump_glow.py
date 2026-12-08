"""Bump manifest to the next pre-release (beta or release candidate) and add Glow entries to both changelogs."""
import datetime
import json
import re
import sys
from pathlib import Path

tag = sys.argv[1]
root = Path(__file__).resolve().parents[2]
manifest = root / "custom_components/tariffy/manifest.json"
data = json.loads(manifest.read_text(encoding="utf-8"))
m = re.fullmatch(r"(\d+\.\d+\.\d+)(?:-(beta|rc)\.(\d+))?", data["version"])
if not m:
    sys.exit(f"unexpected version {data['version']}")
kind = m.group(2) or "beta"
if m.group(3):
    new = f"{m.group(1)}-{kind}.{int(m.group(3)) + 1}"
else:
    major, minor, patch = (int(x) for x in m.group(1).split("."))
    new = f"{major}.{minor}.{patch + 1}-beta.1"
if int(new.rsplit(".", 1)[1]) > 9:
    sys.exit("pre-release number would exceed 9")
text = manifest.read_text(encoding="utf-8").replace(
    f'"version": "{data["version"]}"', f'"version": "{new}"'
)
manifest.write_text(text, encoding="utf-8")
today = datetime.date.today().isoformat()
entries = {
    "CHANGELOG.md": (
        f"{'Release candidate' if kind == 'rc' else 'Beta'} of the next version. Please report problems with the bug report form and mention this exact version.",
        f"- **Glow card updated to {tag}** (community card by deepblue120, panel *Tariffy Glow*).",
    ),
    "custom_components/tariffy/CHANGELOG.md": (
        f"{'Release Candidate' if kind == 'rc' else 'Beta'} der nächsten Version. Bitte melde Probleme mit dem Fehlerformular und nenne genau diese Version.",
        f"- **Glow-Karte auf {tag} aktualisiert** (Community-Karte von deepblue120, Panel *Tariffy Glow*).",
    ),
}
for name, (intro, line) in entries.items():
    p = root / name
    t = p.read_text(encoding="utf-8")
    block = f"## [{new}] - {today}\n\n{intro}\n\n### Changed\n\n{line}\n\n"
    t = t.replace("## [Unreleased]\n\n", f"## [Unreleased]\n\n{block}", 1)
    p.write_text(t, encoding="utf-8")
print(new)
