"""Summarize a JMeter CSV .jtl file per label and write a summary CSV."""

import argparse
from pathlib import Path
import pandas as pd


def summarize_group(df: pd.DataFrame) -> dict:
    """Compute summary statistics matching JMeter HTML dashboard conventions."""
    count = int(len(df))
    if count == 0:
        return {}
    start_ms = df["timeStamp"].min()
    end_ms = (df["timeStamp"] + df["elapsed"]).max()
    window_s = max((end_ms - start_ms) / 1000.0, 0.001)
    err_count = int((df["success"].astype(str).str.lower() != "true").sum())
    return {
        "samples": count,
        "errors": err_count,
        "error_pct": round((err_count / count) * 100.0, 2),
        "avg_ms": round(float(df["elapsed"].mean()), 2),
        "p90_ms": round(float(df["elapsed"].quantile(0.90)), 2),
        "p95_ms": round(float(df["elapsed"].quantile(0.95)), 2),
        "p99_ms": round(float(df["elapsed"].quantile(0.99)), 2),
        "max_ms": round(float(df["elapsed"].max()), 2),
        "throughput_rps": round(count / window_s, 2),
    }


def analyze_jtl(jtl_path: Path, skip_seconds: float, out_csv: Path | None) -> pd.DataFrame:
    """Load a .jtl CSV, optionally drop ramp-up, summarize by label, and save CSV."""
    df = pd.read_csv(jtl_path)
    if skip_seconds > 0 and not df.empty:
        cutoff = df["timeStamp"].min() + (skip_seconds * 1000.0)
        df = df[df["timeStamp"] >= cutoff]

    rows = []
    for label, grp in df.groupby("label", sort=True):
        stats = summarize_group(grp)
        if stats:
            rows.append({"label": label, **stats})

    total_stats = summarize_group(df)
    if total_stats:
        rows.append({"label": "Total", **total_stats})

    summary_df = pd.DataFrame(rows)
    if out_csv is None:
        run_name = jtl_path.stem
        out_csv = Path("reports") / f"{run_name}-summary.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    summary_df.to_csv(out_csv, index=False)
    return summary_df


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a JMeter .jtl CSV file.")
    parser.add_argument("jtl", type=Path, help="Path to the .jtl CSV file")
    parser.add_argument("--skip-seconds", type=float, default=0.0, help="Seconds to skip from start (ramp-up)")
    parser.add_argument("--out", type=Path, default=None, help="Output summary CSV path")
    args = parser.parse_args()

    summary_df = analyze_jtl(args.jtl, args.skip_seconds, args.out)
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()
