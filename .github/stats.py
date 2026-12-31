"""Generate the GitHub profile card from public repository metadata."""
import json
import subprocess
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree

USER = "daniell5g"
WHITE = "#f1f4f7"
BLUE = "#23b5ff"


def text(x, y, value, color=WHITE, size=16, width=None):
    fit = ""
    if width and len(value) * size * 0.62 > width:
        fit = f' textLength="{width}" lengthAdjust="spacingAndGlyphs"'
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}"{fit}>{escape(value)}</text>'


def render(repos):
    projects = [r for r in repos if not r["fork"]]
    total = len(projects)
    counts = Counter(r["language"] for r in projects)
    unknown = counts.pop(None, 0)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    groups = ranked[:3]
    if len(ranked) > 3:
        groups.append(("Other", sum(n for _, n in ranked[3:])))
    if unknown:
        groups.append(("Unclassified", unknown))

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="840" height="164" viewBox="0 0 840 164">',
        '<g font-family="Menlo,Consolas,monospace">',
        '<rect x="1" y="1" width="838" height="162" fill="#0c1118" rx="12" stroke="#293441" stroke-width="2"/>',
        text(29, 38, f"@{USER}", BLUE, 19),
        text(29, 76, f"{len(repos)} public repositories"),
        text(29, 103, f"{total} original projects"),
        text(29, 130, "On GitHub since 2015", "#98a6b8", 14),
        text(375, 38, f"Primary languages · {total} non-forks", BLUE),
    ]
    colors = ["#25b5ff", "#f6d969", "#64dbca", "#b09aff", "#8491a4"]
    start = 375
    cumulative = 0
    for i, (label, count) in enumerate(groups):
        cumulative += count
        end = 375 + round(420 * cumulative / total)
        color = colors[i]
        width = max(0, end - start - 2)
        parts.append(f'<rect x="{start}" y="59" width="{width}" height="10" fill="{color}"/>')
        x = 375 + [0, 164, 324][i % 3]
        y = 100 + i // 3 * 28
        parts.append(text(x, y, "●", color, 15))
        parts.append(text(x + 17, y, f"{label} {count}", WHITE, 14, 106 if i == 2 else 140))
        start = end
    return "".join(parts) + "</g></svg>"


if __name__ == "__main__":
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"users/{USER}/repos?type=owner&per_page=100"
    ]))
    repos = {r["id"]: r for page in pages for r in page if not r["private"]}
    if not repos:
        raise RuntimeError("No public repositories returned")
    svg = render(list(repos.values()))
    ElementTree.fromstring(svg)
    Path("assets/stats.svg").write_text(svg, encoding="utf-8")
    print(f"{len(repos)} public repositories, {sum(not r['fork'] for r in repos.values())} excluding forks")
