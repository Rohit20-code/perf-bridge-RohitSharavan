"""Plot client JTL p95 (10 s windows) alongside dotnet-counters server metrics on one timeline."""

import argparse
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def load_jtl_p95(jtl_path: Path, window_sec: int = 10) -> tuple[pd.Series, float]:
    """Return (p95_by_elapsed_sec, start_epoch_sec)."""
    df = pd.read_csv(jtl_path, usecols=["timeStamp", "elapsed"])
    start_sec = df["timeStamp"].min() / 1000.0
    df["sec"] = (df["timeStamp"] / 1000.0) - start_sec
    df["bucket"] = (df["sec"] // window_sec) * window_sec
    p95 = df.groupby("bucket")["elapsed"].quantile(0.95)
    return p95, start_sec


def load_counters(csv_path: Path) -> pd.DataFrame:
    """Load dotnet-counters CSV and parse timestamps + numeric values."""
    df = pd.read_csv(csv_path)
    df["ts"] = pd.to_datetime(df["Timestamp"], errors="coerce")
    df["val"] = pd.to_numeric(df["Mean/Increment"], errors="coerce")
    return df.dropna(subset=["ts", "val"])


def extract_counter(df: pd.DataFrame, counter_name: str, t0_ts: pd.Timestamp) -> pd.Series:
    """Extract a single counter series indexed by elapsed seconds from t0_ts."""
    sub = df[df["Counter Name"] == counter_name].copy()
    if sub.empty:
        return pd.Series(dtype=float)
    sub["sec"] = (sub["ts"] - t0_ts).dt.total_seconds()
    return sub.set_index("sec")["val"].sort_index()


def plot_timeline(jtl_path: Path, counters_path: Path, out_path: Path, title: str | None) -> None:
    """Create a 4-panel aligned timeline chart."""
    p95, _ = load_jtl_p95(jtl_path)
    cdf = load_counters(counters_path)
    t0_ts = cdf["ts"].min()

    cpu = extract_counter(cdf, "CPU Usage (%)", t0_ts)
    heap = extract_counter(cdf, "GC Heap Size (MB)", t0_ts)
    tpq = extract_counter(cdf, "ThreadPool Queue Length", t0_ts)

    fig, axes = plt.subplots(4, 1, figsize=(10.5, 8.5), sharex=True)
    fig.suptitle(title or f"Client & Server Timeline: {jtl_path.stem}", fontsize=12, fontweight="bold")

    axes[0].plot(p95.index, p95.values, marker="o", color="#E53E3E", linewidth=2)
    axes[0].set_ylabel("Client p95 (ms)")
    axes[0].set_title("Client p95 Response Time (10 s windows)", fontsize=9.5)
    axes[0].grid(True, linestyle="--", alpha=0.5)

    axes[1].plot(cpu.index, cpu.values, color="#2B6CB0", linewidth=1.6)
    axes[1].set_ylabel("CPU (%)")
    axes[1].set_title("Server CPU Usage (%)", fontsize=9.5)
    axes[1].grid(True, linestyle="--", alpha=0.5)

    axes[2].plot(heap.index, heap.values, color="#2F855A", linewidth=1.6)
    axes[2].set_ylabel("GC Heap (MB)")
    axes[2].set_title("Server GC Heap Size (MB)", fontsize=9.5)
    axes[2].grid(True, linestyle="--", alpha=0.5)

    axes[3].plot(tpq.index, tpq.values, color="#805AD5", linewidth=1.6)
    axes[3].set_ylabel("TP Queue")
    axes[3].set_xlabel("Elapsed Time (seconds)")
    axes[3].set_title("Server ThreadPool Queue Length", fontsize=9.5)
    axes[3].grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150)
    plt.close()
    print(f"Saved timeline chart: {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot JTL p95 alongside dotnet-counters CSV.")
    parser.add_argument("jtl", type=Path, help="Path to JMeter .jtl CSV")
    parser.add_argument("counters", type=Path, help="Path to dotnet-counters CSV")
    parser.add_argument("--out", type=Path, default=Path("reports/day07-timeline.png"), help="Output PNG path")
    parser.add_argument("--title", type=str, default=None, help="Optional chart title")
    args = parser.parse_args()
    plot_timeline(args.jtl, args.counters, args.out, args.title)


if __name__ == "__main__":
    main()
