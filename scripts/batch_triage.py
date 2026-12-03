import argparse
from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.analyze import compute_triage, fft_stats, time_domain_stats


def read_raw_channel(file_path: Path, channel: int) -> np.ndarray:
    df = pd.read_csv(file_path, sep=r"\s+", header=None)
    if df.empty or channel < 0 or channel >= df.shape[1]:
        raise ValueError(f"Invalid data or channel {channel} in {file_path}")
    return pd.to_numeric(df.iloc[:, channel], errors="coerce").dropna().to_numpy(dtype=float)


def save_trend_plot(df: pd.DataFrame, plot_path: Path) -> None:
    plot_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(df["index"], df["anomaly_score"], label="Anomaly Score", linewidth=1.5)
    ax.axhline(25.0, linestyle="--", label="WATCH Threshold (25)")
    ax.axhline(60.0, linestyle="--", label="ALERT Threshold (60)")
    ax.set_title("IMS 2nd_test Batch Anomaly Score Trend")
    ax.set_xlabel("Snapshot Index (0..N-1)")
    ax.set_ylabel("Anomaly Score")
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(plot_path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Batch triage over IMS 2nd_test directory")
    parser.add_argument(
        "--input-dir",
        default=r"C:\LGE\work\ims_project\raw_ims\IMS\2nd_test\2nd_test",
        help="Path to 2nd_test raw files folder",
    )
    parser.add_argument("--channel", type=int, default=0, help="0-based channel column index")
    parser.add_argument("--fs", type=float, default=20000.0, help="Sampling rate in Hz")
    parser.add_argument("--output-csv", default="outputs/batch_summary.csv", help="Output CSV path")
    parser.add_argument("--output-plot", default="outputs/batch_trend.png", help="Output trend PNG path")
    args = parser.parse_args()

    files = sorted([p for p in Path(args.input_dir).iterdir() if p.is_file()])
    if not files:
        raise FileNotFoundError(f"No files found in {args.input_dir}")

    base_sig = read_raw_channel(files[0], args.channel)
    base_stats = {**time_domain_stats(base_sig), **fft_stats(base_sig, fs=args.fs)}

    rows = []
    for idx, fpath in enumerate(files):
        sig = read_raw_channel(fpath, args.channel)
        stats = {**time_domain_stats(sig), **fft_stats(sig, fs=args.fs)}
        triage = compute_triage(base_stats, stats)
        rows.append(
            {
                "index": idx,
                "timestamp_file": fpath.name,
                "rms": stats["rms"],
                "peak": stats["peak"],
                "kurtosis": stats["kurtosis"],
                "spectral_energy": stats["spectral_energy"],
                "dominant_freq_hz": stats["dominant_freq_hz"],
                "anomaly_score": triage["anomaly_score"],
                "status": triage["status"],
            }
        )

    out_path = Path(args.output_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df = pd.DataFrame(rows)
    out_df.to_csv(out_path, index=False)

    plot_path = Path(args.output_plot)
    save_trend_plot(out_df, plot_path)

    print(f"Processed {len(out_df)} files -> {out_path}")
    print(f"Saved trend plot -> {plot_path}")


if __name__ == "__main__":
    main()
