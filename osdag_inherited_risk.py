"""How much supply chain risk does Osdag inherit from its dependencies?

Uses the deps.dev API (Google's Open Source Insights), which already joins
PyPI dependency graphs with OpenSSF Scorecard results and OSV advisories.

Run: python3 osdag_inherited_risk.py
Writes: results/packages.csv, results/summary.md
"""
import csv
import json
import os
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date

API = "https://api.deps.dev/v3"
# Osdag's direct dependencies, from [project].dependencies in its pyproject.toml
DIRECT = ["PyQt5", "requests", "pylatex", "numpy", "PyYaml", "PyGithub"]
LOW = 5.0  # my threshold for a "low" Scorecard score (out of 10); an open question in the project


def get(path):
    with urllib.request.urlopen(API + path, timeout=30) as r:
        return json.load(r)


def q(s):
    return urllib.parse.quote(s, safe="")


def default_version(name):
    for v in get(f"/systems/pypi/packages/{q(name)}")["versions"]:
        if v.get("isDefault"):
            return v["versionKey"]["version"]


repo_cache = {}


def scorecard_for(repo):
    if repo not in repo_cache:
        try:
            sc = get(f"/projects/{q(repo)}").get("scorecard")
        except Exception:
            sc = None
        repo_cache[repo] = sc
    return repo_cache[repo]


rows = {}
for direct in DIRECT:
    ver = default_version(direct)
    try:
        graph = get(f"/systems/pypi/packages/{q(direct)}/versions/{q(ver)}:dependencies")
    except Exception:
        # deps.dev has no resolved graph for some versions; count the package itself
        print(f"note: no dependency graph for {direct} {ver}, counting it alone")
        graph = {"nodes": [{"versionKey": {"name": direct, "version": ver}, "relation": "SELF"}]}
    for node in graph["nodes"]:
        name, v = node["versionKey"]["name"], node["versionKey"]["version"]
        key = (name.lower(), v)
        if key in rows:
            rows[key]["pulled_in_by"].add(direct)
            continue
        try:
            info = get(f"/systems/pypi/packages/{q(name)}/versions/{q(v)}")
        except Exception:
            info = {}
        repo = next((l["url"] for l in info.get("links", []) if l.get("label") == "SOURCE_REPO"), "")
        repo = repo.replace("https://", "").replace("http://", "").rstrip("/").removesuffix(".git")
        sc = scorecard_for(repo) if repo.startswith("github.com/") else None
        failed = [c["name"] for c in (sc or {}).get("checks", []) if 0 <= c.get("score", -1) < 5]
        rows[key] = {
            "package": name,
            "version": v,
            "direct": node["relation"] == "SELF",
            "pulled_in_by": {direct},
            "repo": repo,
            "scorecard": (sc or {}).get("overallScore"),
            "advisories": len(info.get("advisoryKeys", [])),
            "weak_checks": failed,
        }

os.makedirs("results", exist_ok=True)
with open("results/packages.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["package", "version", "direct", "pulled_in_by", "repo", "scorecard", "advisories", "weak_checks"])
    for r in sorted(rows.values(), key=lambda r: (not r["direct"], r["package"].lower())):
        w.writerow([r["package"], r["version"], r["direct"], " ".join(sorted(r["pulled_in_by"])),
                    r["repo"], r["scorecard"], r["advisories"], " ".join(r["weak_checks"])])

all_ = list(rows.values())
indirect = [r for r in all_ if not r["direct"]]
scored = [r for r in all_ if r["scorecard"] is not None]
no_score = [r for r in all_ if r["scorecard"] is None]
low = sorted([r for r in scored if r["scorecard"] < LOW], key=lambda r: r["scorecard"])
vuln = [r for r in all_ if r["advisories"]]
checks = Counter(c for r in scored for c in r["weak_checks"])
shared = sorted([r for r in all_ if len(r["pulled_in_by"]) > 1], key=lambda r: -len(r["pulled_in_by"]))

lines = [
    f"# Osdag's inherited supply chain risk ({date.today()})",
    "",
    f"- Direct dependencies: {len(all_) - len(indirect)} ({', '.join(DIRECT)})",
    f"- Packages pulled in indirectly: {len(indirect)}",
    f"- Packages with a Scorecard result: {len(scored)} of {len(all_)}",
    f"- Packages with no Scorecard result (missing data): {len(no_score)}: "
    + (", ".join(r["package"] for r in no_score) or "none"),
    f"- Packages scoring below {LOW}/10: {len(low)}: "
    + (", ".join(f"{r['package']} ({r['scorecard']})" for r in low) or "none"),
    f"- Packages with known OSV advisories at the resolved version: {len(vuln)}: "
    + (", ".join(f"{r['package']} {r['version']} ({r['advisories']})" for r in vuln) or "none"),
    "",
    "## Scorecard checks that score below 5 most often",
    "",
] + [f"- {c}: {n} of {len(scored)} packages" for c, n in checks.most_common(8)] + [
    "",
    "## Packages more than one direct dependency relies on",
    "",
] + ([f"- {r['package']}: pulled in by {', '.join(sorted(r['pulled_in_by']))}" for r in shared] or ["- none"])

open("results/summary.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
