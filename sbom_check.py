"""Check what is really installed, using a Syft SBOM, against what deps.dev resolved.

Step 1 (osdag_inherited_risk.py) used the latest version of each package.
This step reads a CycloneDX SBOM made by Syft from a real Osdag install and asks:
- which Python packages are really installed, and at which versions
- are they older than the versions deps.dev resolved
- do the installed versions have known OSV advisories

Run:
  syft dir:<path to the Osdag environment> -o cyclonedx-json=results/osdag-sbom.cdx.json
  python3 sbom_check.py results/osdag-sbom.cdx.json
Writes: results/sbom-check.md
"""
import csv
import json
import os
import sys
import urllib.request
from datetime import date


def norm(name):
    return name.lower().replace("_", "-").replace(".", "-")


def same(a, b):
    def key(v):
        parts = v.split(".")
        while len(parts) > 1 and parts[-1] == "0":
            parts.pop()
        return parts
    return key(a) == key(b)


def pypi_packages(sbom):
    pkgs = {}
    for c in sbom.get("components", []):
        purl = c.get("purl", "")
        if purl.startswith("pkg:pypi/") and c.get("version"):
            pkgs[norm(c["name"])] = c["version"]
    return pkgs


def osv_batch(pkgs):
    names = sorted(pkgs)
    queries = [{"package": {"name": n, "ecosystem": "PyPI"}, "version": pkgs[n]} for n in names]
    found = {}
    for i in range(0, len(queries), 500):
        body = json.dumps({"queries": queries[i:i + 500]}).encode()
        req = urllib.request.Request("https://api.osv.dev/v1/querybatch", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            res = json.load(r)["results"]
        for n, r in zip(names[i:i + 500], res):
            ids = [v["id"] for v in r.get("vulns", [])]
            if ids:
                found[n] = ids
    return found


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sbom = json.load(open(sys.argv[1]))
    installed = pypi_packages(sbom)
    resolved = {}
    if os.path.exists("results/packages.csv"):
        for row in csv.DictReader(open("results/packages.csv")):
            resolved[norm(row["package"])] = row
    vulns = osv_batch(installed)

    tree = [n for n in resolved if n in installed]
    missing = [n for n in resolved if n not in installed]
    older = [n for n in tree if not same(installed[n], resolved[n]["version"])]

    lines = [
        f"# What is really installed: Syft SBOM check ({date.today()})",
        "",
        f"- SBOM file: {os.path.basename(sys.argv[1])} ({sbom.get('bomFormat', '?')} {sbom.get('specVersion', '?')})",
        f"- Python packages in the SBOM: {len(installed)}",
        f"- Packages from the deps.dev tree found in the SBOM: {len(tree)} of {len(resolved)}",
        "- Packages from the deps.dev tree not found in the SBOM: " + (", ".join(missing) or "none"),
        f"- Installed at a different version than deps.dev resolved: {len(older)}",
    ]
    lines += [f"  - {n}: installed {installed[n]}, deps.dev used {resolved[n]['version']}" for n in older]
    lines += [
        f"- Installed packages with known OSV advisories at the installed version: {len(vulns)}",
    ]
    lines += [f"  - {n} {installed[n]}: {', '.join(ids)}" for n, ids in sorted(vulns.items())]
    extra = sorted(n for n in installed if n not in resolved)
    lines += [
        "",
        f"## Installed but not in the deps.dev tree ({len(extra)})",
        "",
        "These come from the rest of the environment (build tools, conda packages, other projects), "
        "not from Osdag's pyproject.toml, so the first step couldn't see them.",
        "",
        ", ".join(f"{n} {installed[n]}" for n in extra) or "none",
    ]
    os.makedirs("results", exist_ok=True)
    open("results/sbom-check.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:12 + len(older) + len(vulns)]))


if __name__ == "__main__":
    main()
