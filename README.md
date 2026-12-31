# Runway · Startup Financial Intelligence

Model a startup’s cash needs from customer cohorts, billing and collection delays. The Python forecast keeps amounts in integer cents and separates financing inflows from earnings, so positive profit can still coincide with a cash shortfall.

[Implementation](simulation.py) · [Tests](test_liquidity.py) · [Architecture](ARCHITECTURE.md) · [Benchmark](BENCHMARK.md) · [CI runs](https://github.com/MohitDesabathina/startup-financial-intelligence/actions/workflows/ci.yml)

[Regression test](https://github.com/MohitDesabathina/startup-financial-intelligence/blob/b094938e69dd6cc08592c01099aa21b1e2b3e5d0/test_liquidity.py#L20) · A later funding round must not hide an earlier cash shortfall.

> **Project history.** Published on GitHub in December 2026. The commit history includes reconstructed milestones. [Development notes](STATUS.md) explain the dates and the scope of the tests.

## Local setup

Windows x64 with Python 3.14.11. Set PYTHON to the pinned interpreter, run setup.bat, verify.bat fast, verify.bat full and run.bat. Open the printed loopback URL and stop with Ctrl+C. Mac scripts use sh setup.sh, sh verify.sh fast, sh verify.sh full and sh run.sh. macOS not runtime-verified. The lock only covers the resolved Windows wheels. Platform-specific dependencies may need additional Mac hashes.
Use setup.bat offline after restoring verified .runtime/vendor and .runtime/wheels. On checksum failure preserve the damaged cache for inspection and restore a separate known good copy. Reproduce release.ps1 with Git, PowerShell 7, Edge and PYTHON configured. The simulator is intended for one trusted workstation without authentication. Back up .runtime after shutdown. Preserve damaged databases and restore a known good copy separately.

Save a scenario and select a month or bar. Change the assumptions and name to save another scenario. Switch among the latest 40 saved scenarios. POST /runs with JSON, an X-Lab header set to local, and a unique key of 32 lowercase hexadecimal digits. See /openapi.json for all fields. GET /runs lists the recent IDs. GET /runs/{id} returns the signed-cent statements and cohort revenue detail. Repeated keys with conflicting inputs return 409. Invalid input returns 422.
Synthetic company with opening cash $350,000 and debt $50,000. Monthly cost is payroll, $6,500 overhead, 20% of revenue and an optional month-six charge. Customers per cohort are rounded after churn. Receivables equal one quarter of monthly sales. Debt pays down by $2,000 monthly with 0.5% monthly interest. Equipment purchases in months 1 and 13 depreciate over 12 months. Post-round founder and employee ownership scale proportionally. A cost flag means expenses exceed 135% of the prior three-month median. Runway ends at the first negative month. Subsequent deficits model funding needs. Net burn excludes financing. Figures omit tax, defaults, options and multiple rounds.

## Cohort retention and revenue forecasts
Forecast v2 calculates each cohort as original subscribers × (1 − monthly churn) raised to age in months, rounded half up at that age. Funding delay moves month 4 to 7. Acquisition stress rounds 75% of new customers half up. Churn stress adds five percentage points capped at 100%. Combined stress applies all three. No scenario probabilities are assumed. Compare a scenario against another saved forecast or a stress path, choose a month and inspect the cash bridge. CSV exports the scenario. Pre-funding gap covers month ends before the raise, or the full horizon with no raise. Break-even subscribers use month 24 fixed costs, interest and depreciation divided by per-customer gross profit, rounded up. Saved older scenarios keep their original calculations.
