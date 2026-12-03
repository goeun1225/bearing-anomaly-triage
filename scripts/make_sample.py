import argparse
from pathlib import Path
import pandas as pd

def main():
    parser = argparse.ArgumentParser(description="Extract lightweight sample CSV from IMS snapshot file.")
    parser.add_argument("--input", required=True, help="Path to raw IMS file")
    parser.add_argument("--output", required=True, help="Path to output CSV file")
    parser.add_argument("--channel", type=int, default=0, help="0-based channel column index")
    parser.add_argument("--rows", type=int, default=20480, help="Number of rows to extract")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        raise FileNotFoundError(f"Input file not found: {in_path}")

    df = pd.read_csv(in_path, sep=r"\s+", header=None, nrows=args.rows)
    if df.empty:
        raise ValueError(f"Input file is empty: {in_path}")
    if args.channel < 0 or args.channel >= df.shape[1]:
        raise IndexError(f"Channel {args.channel} out of range (available columns: 0..{df.shape[1]-1})")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df = pd.DataFrame({f"ch_{args.channel}": df.iloc[:, args.channel]})
    out_df.to_csv(out_path, index=False)
    print(f"Saved {len(out_df)} rows to {out_path}")

if __name__ == "__main__":
    main()
