# Bearing Anomaly Triage (NASA IMS 2nd_test)

Automated time-domain and FFT frequency-domain anomaly detection and triage reporting pipeline for NASA IMS bearing run-to-failure vibration datasets.

## Project Structure
- `scripts/make_sample.py`: Extracts baseline and target sample CSVs from raw IMS snapshot files.
- `src/analyze.py`: Computes time-domain metrics (RMS, Peak, Kurtosis) and FFT metrics (Spectral Energy, Dominant Frequency), calculates an anomaly triage score (`NORMAL` / `WATCH` / `ALERT`), and generates `outputs/triage_overview.png` and `outputs/triage_report.md`.
- `scripts/batch_triage.py`: Batch-processes all snapshots in `2nd_test` to export `outputs/batch_summary.csv` and `outputs/batch_trend.png`.

## Quick Start (PowerShell)
python src\analyze.py --baseline data\sample\baseline_normal.csv --target data\sample\target_fault.csv --output-plot outputs\triage_overview.png --output-report outputs\triage_report.md
python scripts\batch_triage.py --channel 0 --output-csv outputs\batch_summary.csv --output-plot outputs\batch_trend.png
