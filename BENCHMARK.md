# Scenario saves

Windows x64 Core i5-12500T, Python 3.14.11, SQLite WAL. Create 1,000 populated 24-month forecasts then measure 500 more with variable acquisition counts. Includes model, JSON serialization, hashing, insert, readback and commit. Excludes HTTP. Raw nanoseconds in `evidence/hot.csv`. Sorted nearest ranks 250, 475, 495 give p50 19.5500 ms, p95 45.6507 ms, p99 77.1317 ms. Single writer, one run.

## Generate a new sample

After `setup.bat`, use Command Prompt in the project root. The script needs an existing output directory and replaces files with the same names. Save any earlier results separately.

```bat
if not exist evidence mkdir evidence
.venv\Scripts\python.exe bench.py
```

The checkout contains the harness and the historical summary above. The original raw files are not committed. Sort the new `elapsed_ns` column and divide the selected values by 1,000,000 to compare milliseconds. The timer includes an in-transaction readback and the commit, with no separate read from a second connection.

## Independent local run on December 31, 2026

The [new sample](docs/hot.csv) comes from the same project harness on a shared Intel Core i5-12500T workstation with 16 GB RAM and Windows build 26300. This run used CPython 3.12.14, NumPy 2.3.5 and Pydantic 2.14.3. The release uses a different Python environment. After 1,000 preload calls, the next 500 saves took 20.8300, 39.7230 and 52.2729 ms at p50, p95 and p99. SQLite 3.53.1 ran locally. Treat timings from different environments as separate observations.
