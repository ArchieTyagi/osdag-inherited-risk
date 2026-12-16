# Osdag's inherited supply chain risk

I work on Osdag (an open source steel design app in Python) in my FOSSEE internship. For the OpenSSF BEAR project I wanted to try its main question on a project I actually know: does Osdag inherit risk from its dependencies, even the ones it never asked for directly?

## What I did

`osdag_inherited_risk.py` takes Osdag's 6 direct dependencies from its `pyproject.toml` and asks the deps.dev API for:

- each one's full dependency tree on PyPI
- the source repo, OpenSSF Scorecard score and OSV advisory count for every package in that tree

It writes `results/packages.csv` (one row per package) and `results/summary.md`.

```
python3 osdag_inherited_risk.py
```

No installs needed, it only uses the Python standard library.

## What I found (Dec 16, 2026)

- 6 direct dependencies turn into 17 packages
- 4 of 17 have no Scorecard result at all. 3 of them are PyQt5 and its parts, which is Osdag's whole GUI. PyQt5 isn't developed on GitHub, so Scorecard can't check it
- charset-normalizer is missing for a different reason: it does have a GitHub repo, but deps.dev has no Scorecard result for it. So "no score" can mean two different things
- 2 packages score below 5/10: pylatex (3.3), which Osdag uses to write its design reports, and PyYaml (4.8)
- the check that fails most is CII-Best-Practices (12 of 13 scored packages), then Pinned-Dependencies (8 of 13)
- requests, certifi, urllib3, idna and charset-normalizer are pulled in by two different direct dependencies (requests and PyGithub). Small, but it's the "shared weak points" idea
- 0 known OSV advisories at the versions resolved

## What this doesn't cover (yet)

- it uses the latest version of each package, not what's really installed on an Osdag machine. A Syft SBOM of a real Osdag install would fix that, and older versions might have advisories
- anything Osdag installs only through conda isn't in `pyproject.toml`, so it isn't counted
- deps.dev had no dependency graph for PyYaml 6.0.5, so it's counted alone
- "below 5/10" is my own threshold. The BEAR project lists thresholds as an open question
- one project and 17 packages is tiny. The point was to learn the question and the data, not to answer it
