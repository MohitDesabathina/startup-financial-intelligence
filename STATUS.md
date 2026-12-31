# Development notes

GitHub records December 30, 2026 (UTC) as the creation date of this repository. Earlier commit dates include reconstructed milestones and cannot establish the original development timeline.

Earlier work logs refer to “Agent 2.” The [documentation change](https://github.com/MohitDesabathina/startup-financial-intelligence/commit/acf351e16183a0586d39141a9dcc91af313c96fa) preserves the original wording in its diff. That label does not identify the author of individual code changes.

OpenAI Codex assisted with documentation and CI configuration. See the [workflow](.github/workflows/ci.yml) for the checks it runs and [GitHub Actions](https://github.com/MohitDesabathina/startup-financial-intelligence/actions/workflows/ci.yml) for results by commit. The [benchmark notes](BENCHMARK.md) describe the available measurements.

## Historical log

The entries below retain the original build notes. Pending tasks, local paths and packaging results reflect those runs. Some referenced files are outside this repository. Follow the [README](README.md) for current instructions.

# IMPLEMENTING | New Python application. Next resolve dependencies and test core model.
Python 3.14.11 setup.py 23 pinned packages and React 18.3.1 exit 0 evidence/setup.log. Implemented model, registry, FastAPI, and tests. Next verify.bat full.
verify.bat full 6 passed 1 httpx deprecation warning in 15.51s evidence/full.log. OSV 25 checked. Next UI and restart.
bench.py 500 measured saves p50 19.55ms. Fixed sign of deficit bars and negative zero. probe.py exit 0 1.659 and 4.897s full scenario persisted. Visually checked both themes. node ../../.tools-reverse/keyboard24.cjs exit 0 evidence/key.log. cache_test.py missing and modified React rejected. Next clean release.
Clean .release/0a61dd0 setup passed, fast exit 2. Cache fixture tried to decode a Windows accented path as UTF-8. Correction 1 compare expected ASCII bytes directly and collect a named pytest test. Next rerun clean release.
 
## VERIFYING | independent audit pending
Fast 6 passed, populated test reserved for full. Full 7 passed. Test client deprecation warning. Compared ZIP contents to manifest. Both launcher runs verified full forecast equality. OSV scan returned no matches for 25 queries.
Windows Lite via pwsh -NoProfile -File release.ps1 in .release/5f1c50e/Test é. Live STATUS updated after packaging. See FAANG-REVIEW-DRAFT.md for limitations.
setup .\setup.bat offline exit=0 seconds=13.821733
fast .\verify.bat fast exit=0 seconds=8.2768913
full .\verify.bat full exit=0 seconds=12.2811741
launcher .\.venv\Scripts\python.exe probe.py exit=0 seconds=12.1975457
Both ZIPs SHA-256 2C31F0B1781AEAFE3C554E979BD6BBDC2BF034C34C2D5D80463F9E878F15282F
Unchanged source manifest SHA-256 61E57784799D9EAE8F3DC5E07A61E6FEB2E7834966B9FD9EDD270B0C50999E1B
The original ZIPs and TRANSFER.sha256 predate these changes.
