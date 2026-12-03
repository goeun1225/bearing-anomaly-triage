# Bearing Anomaly Triage (NASA IMS 2nd_test)

Automated time-domain and FFT frequency-domain anomaly detection and triage reporting pipeline for NASA IMS bearing run-to-failure vibration datasets.

## Project Structure
- `scripts/make_sample.py`: Extracts baseline and target sample CSVs from raw IMS snapshot files.
- `src/analyze.py`: Computes time-domain metrics (RMS, Peak, Kurtosis) and FFT metrics (Spectral Energy, Dominant Frequency), calculates an anomaly triage score (`NORMAL` / `WATCH` / `ALERT`), and generates `outputs/triage_overview.png` and `outputs/triage_report.md`.
- `scripts/batch_triage.py`: Batch-processes all snapshots in `2nd_test` to export `outputs/batch_summary.csv` and `outputs/batch_trend.png`.

## Quick Start (PowerShell)
python src\analyze.py --baseline data\sample\baseline_normal.csv --target data\sample\target_fault.csv --output-plot outputs\triage_overview.png --output-report outputs\triage_report.md
python scripts\batch_triage.py --channel 0 --output-csv outputs\batch_summary.csv --output-plot outputs\batch_trend.png

## LLM Usage & Key Prompts

- **Pipeline & Triage Design**: Built an automated vibration anomaly triage pipeline for the NASA IMS `2nd_test` dataset using time-domain features (`RMS`, `Peak`, `Kurtosis`) and FFT frequency-domain features (`Spectral Energy`, `Dominant Frequency`), classifying snapshots into `NORMAL` (< 25), `WATCH` (25–60), and `ALERT` (> 60).
- **Batch Processing & Visualization**: Processed 984 snapshots in batch (`NORMAL`: 779, `WATCH`: 192, `ALERT`: 13) and generated trend plots, comparison charts, and summary reports.
- **Reporting & Limitations**: Aligned outputs for maintenance and design-improvement reporting while documenting channel selection, baseline comparison, and unmodeled operating conditions (such as load and speed) as limitations.

## Troubleshooting & Debugging Log

- **PowerShell Environment Variable Syntax**: Resolved `CommandNotFoundException` caused by running Linux-style `GIT_TRACE=1` prefixes in PowerShell by switching to PowerShell environment variables (`$env:GIT_TRACE="1"`).
- **GitHub Authentication & Remote Push**: Completed browser/credential authentication for `goeun1225/bearing-anomaly-triage` and pushed the `main` branch to the public remote repository.
