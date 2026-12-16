# What is really installed: Syft SBOM check (2026-12-17)

- SBOM file: osdagbridge-env-sbom.cdx.json (CycloneDX 1.7)
- Python packages in the SBOM: 103
- Packages from the deps.dev tree found in the SBOM: 16 of 17
- Packages from the deps.dev tree not found in the SBOM: pyqt5-qt5
- Installed at a different version than deps.dev resolved: 8
  - numpy: installed 2.5.4, deps.dev used 2.5.5
  - pygithub: installed 2.10.0, deps.dev used 2.11.0
  - pyyaml: installed 6.0.3, deps.dev used 6.0.5
  - certifi: installed 2026.10.23, deps.dev used 2026.11.20
  - charset-normalizer: installed 3.5.1, deps.dev used 3.5.3
  - cryptography: installed 50.0.2, deps.dev used 51.0.1
  - idna: installed 3.20, deps.dev used 3.22.0
  - pyqt5-sip: installed 12.17.0, deps.dev used 12.20.1
- Installed packages with known OSV advisories at the installed version: 2
  - lxml 4.9.1: GHSA-vfmq-68hx-4jfw, PYSEC-2026-87
  - tornado 6.6: GHSA-5cjw-f85j-cv6r

## Installed but not in the deps.dev tree (87)

These come from the rest of the environment (build tools, conda packages, other projects), not from Osdag's pyproject.toml, so the first step couldn't see them.

aiohappyeyeballs 2.7.1, aiohttp 3.14.5, aiosignal 1.4.0, annotated-types 0.8.0, attrs 26.1.0, autocommand 2.2.2, backports-tarfile 1.2.0, backports-zstd 1.8.0, brotli 1.2.1, click 8.5.1, click-plugins 1.1.1.2, cligj 0.7.2, contourpy 1.4.0, cycler 0.12.1, deprecated 3.0.1, et-xmlfile 2.0.0, fiona 1.10.1, fonttools 4.68.0, frozenlist 1.8.0, h2 4.4.1, hpack 4.2.0, hyperframe 6.1.0, importlib-metadata 8.7.1, jaraco-context 6.1.0, jaraco-functools 4.4.0, jaraco-text 4.0.0, kiwisolver 1.5.1, lark 1.3.1, loguru 0.7.3, lxml 4.9.1, markdown 3.11.3, matplotlib 3.11.2, more-itertools 10.8.0, msgpack 1.2.4, multidict 7.2.1, munkres 1.1.4, navcube 1.1.0, openpyxl 3.1.5, openseespy 3.8.0.0, openseespymac 3.8.0.0, opsvis 1.3.7, ordered-set 4.1.0, osdag 0.0.0, osdagbridge 1.0.0, packaging 26.3, pandas 3.1.1, pillow 13.0.0, pip 26.2.2, platformdirs 4.4.0, ply 3.11, propcache 0.5.4, pydantic 2.14.3, pydantic-core 2.50.4, pynput 1.8.2, pyobjc-core 13.0, pyobjc-framework-applicationservices 12.2.1, pyobjc-framework-cocoa 13.0, pyobjc-framework-coretext 12.2.2, pyobjc-framework-quartz 13.0, pyparsing 3.3.3, pyside6 6.9.3, pysocks 1.7.1, python-dateutil 4.0.0, python-xlib 0.33, regex 2021.4.4, scipy 1.18.1, setuptools 84.2.1, shapely 2.2.0, shiboken6 6.9.3, sip 6.17.2, six 1.17.0, svgwrite 1.4.3, toml 0.10.2, tomli 2.5.0, tornado 6.6, typing-extensions 4.16.0, typing-inspection 0.4.5, tzdata 2026.6, unicodedata2 18.0.0, vtk 9.5.1, wheel 0.48.0, wrapt 2.5.2, wslink 2.6.0, xarray 2026.9.0, xmlschema 1.6.4, yarl 1.25.1, zipp 4.1.2
