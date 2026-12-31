# Scenario saves

Windows x64 Core i5-12500T, Python 3.14.11, SQLite WAL. Create 1,000 populated 24-month forecasts then measure 500 more with variable acquisition counts. Includes model, JSON serialization, hashing, insert, readback and commit. Excludes HTTP. Raw nanoseconds in `evidence/hot.csv`. Sorted nearest ranks 250, 475, 495 give p50 19.5500 ms, p95 45.6507 ms, p99 77.1317 ms. Single writer, one run.

## Generate a new sample

After `setup.bat`, use Command Prompt in the project root. The script needs an existing output directory and replaces files with the same names. Save any earlier results separately.

```bat
if not exist evidence mkdir evidence
.venv\Scripts\python.exe bench.py
```

The checkout contains the harness and the historical summary above. The original raw files are not committed. Sort the new `elapsed_ns` column and divide the selected values by 1,000,000 to compare milliseconds. The timer includes an in-transaction readback and the commit, with no separate read from a second connection.
