import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def load_signal(csv_path: Path) -> np.ndarray:
    df = pd.read_csv(csv_path)
    col = df.columns[0]
    values = pd.to_numeric(df[col], errors="coerce").dropna().to_numpy(dtype=float)
    if values.size == 0:
        raise ValueError(f"No valid numeric signal data in {csv_path}")
    return values


def time_domain_stats(x: np.ndarray) -> dict:
    rms = float(np.sqrt(np.mean(x ** 2)))
    peak = float(np.max(np.abs(x)))
    kurtosis = float(np.mean(((x - np.mean(x)) / (np.std(x) + 1e-12)) ** 4))
    return {
        "rms": rms,
        "peak": peak,
        "kurtosis": kurtosis,
    }


def fft_stats(x: np.ndarray, fs: float = 20000.0) -> dict:
    centered = x - np.mean(x)
    n = centered.size
    freqs = np.fft.rfftfreq(n, d=1.0 / fs)
    mag = np.abs(np.fft.rfft(centered)) / n
    spectral_energy = float(np.sum(mag ** 2))
    dom_idx = int(np.argmax(mag[1:]) + 1) if n > 2 else 0
    dominant_freq_hz = float(freqs[dom_idx]) if dom_idx > 0 else 0.0
    return {
        "spectral_energy": spectral_energy,
        "dominant_freq_hz": dominant_freq_hz,
    }


def compute_triage(base: dict, targ: dict) -> dict:
    rms_ratio = targ["rms"] / (base["rms"] + 1e-12)
    peak_ratio = targ["peak"] / (base["peak"] + 1e-12)
    kurt_delta = abs(targ["kurtosis"] - base["kurtosis"])
    energy_ratio = targ["spectral_energy"] / (base["spectral_energy"] + 1e-12)

    score = (
        abs(np.log10(rms_ratio + 1e-12)) * 25.0
        + abs(np.log10(peak_ratio + 1e-12)) * 20.0
        + kurt_delta * 10.0
        + abs(np.log10(energy_ratio + 1e-12)) * 15.0
    )
    score = round(float(score), 2)

    if score >= 60.0:
        status = "ALERT"
    elif score >= 25.0:
        status = "WATCH"
    else:
        status = "NORMAL"

    return {
        "anomaly_score": score,
        "status": status,
        "rms_ratio": round(float(rms_ratio), 6),
        "peak_ratio": round(float(peak_ratio), 6),
        "kurtosis_delta": round(float(kurt_delta), 4),
        "energy_ratio": round(float(energy_ratio), 8),
    }


def save_overview_plot(base_sig: np.ndarray, targ_sig: np.ndarray, fs: float, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    t_base = np.arange(base_sig.size) / fs
    t_targ = np.arange(targ_sig.size) / fs

    f_base = np.fft.rfftfreq(base_sig.size, d=1.0 / fs)
    m_base = np.abs(np.fft.rfft(base_sig - np.mean(base_sig))) / base_sig.size

    f_targ = np.fft.rfftfreq(targ_sig.size, d=1.0 / fs)
    m_targ = np.abs(np.fft.rfft(targ_sig - np.mean(targ_sig))) / targ_sig.size

    fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=False)
    axes[0].plot(t_base, base_sig, label="Baseline (Normal)", alpha=0.8)
    axes[0].plot(t_targ, targ_sig, label="Target (Fault)", alpha=0.8)
    axes[0].set_title("Time-Domain Vibration Signal")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Amplitude")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(f_base, m_base, label="Baseline FFT", alpha=0.8)
    axes[1].plot(f_targ, m_targ, label="Target FFT", alpha=0.8)
    axes[1].set_title("FFT Magnitude Spectrum")
    axes[1].set_xlabel("Frequency (Hz)")
    axes[1].set_ylabel("Magnitude")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def save_report(base: dict, targ: dict, triage: dict, plot_path: Path, report_path: Path) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    content = f"""# Bearing Anomaly Triage Report

## Summary
- **Status:** {triage["status"]}
- **Anomaly Score:** {triage["anomaly_score"]}

## Metrics Comparison
| Metric | Baseline | Target | Comparison |
| :--- | :---: | :---: | :---: |
| RMS | {base["rms"]:.6f} | {targ["rms"]:.6f} | Ratio: {triage["rms_ratio"]} |
| Peak | {base["peak"]:.6f} | {targ["peak"]:.6f} | Ratio: {triage["peak_ratio"]} |
| Kurtosis | {base["kurtosis"]:.4f} | {targ["kurtosis"]:.4f} | Delta: {triage["kurtosis_delta"]} |
| Spectral Energy | {base["spectral_energy"]:.8e} | {targ["spectral_energy"]:.8e} | Ratio: {triage["energy_ratio"]} |
| Dominant Freq (Hz) | {base["dominant_freq_hz"]:.2f} | {targ["dominant_freq_hz"]:.2f} | - |

## Visual Overview
![Overview]({plot_path.as_posix()})
"""
    report_path.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Bearing vibration anomaly analysis CLI")
    parser.add_argument("--baseline", required=True, help="Path to baseline normal CSV")
    parser.add_argument("--target", required=True, help="Path to target signal CSV")
    parser.add_argument("--fs", type=float, default=20000.0, help="Sampling rate in Hz")
    parser.add_argument("--output-plot", default="outputs/triage_overview.png", help="Output PNG path")
    parser.add_argument("--output-report", default="outputs/triage_report.md", help="Output Markdown report path")
    args = parser.parse_args()

    base_sig = load_signal(Path(args.baseline))
    targ_sig = load_signal(Path(args.target))

    base_stats = {**time_domain_stats(base_sig), **fft_stats(base_sig, fs=args.fs)}
    targ_stats = {**time_domain_stats(targ_sig), **fft_stats(targ_sig, fs=args.fs)}
    triage = compute_triage(base_stats, targ_stats)

    plot_path = Path(args.output_plot)
    report_path = Path(args.output_report)
    save_overview_plot(base_sig, targ_sig, fs=args.fs, out_path=plot_path)
    save_report(base_stats, targ_stats, triage, plot_path=plot_path, report_path=report_path)

    print("Baseline stats:", base_stats)
    print("Target stats:", targ_stats)
    print("Triage result:", triage)
    print("Saved plot to:", plot_path)
    print("Saved report to:", report_path)


if __name__ == "__main__":
    main()
