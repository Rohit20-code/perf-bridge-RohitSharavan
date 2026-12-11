"""Compute median Lighthouse metrics and top insights from JSON run files."""

import json
import statistics
import sys
from pathlib import Path


def summarize_runs(runs_dir: Path) -> None:
    files = sorted(runs_dir.glob("*.report.json"))
    if not files:
        files = sorted(runs_dir.glob("*.json"))
    if not files:
        print(f"No JSON files found in {runs_dir}")
        sys.exit(1)

    groups: dict[str, list[dict]] = {}
    for f in files:
        # Expect naming like <page>-<device>-<n>.report.json or <page>-<device>-<n>.json
        stem = f.name.replace(".report.json", "").replace(".json", "")
        parts = stem.rsplit("-", 1)
        key = parts[0] if len(parts) == 2 and parts[1].isdigit() else stem
        data = json.loads(f.read_text(encoding="utf-8"))
        audits = data.get("audits", {})
        perf = data.get("categories", {}).get("performance", {})

        def num(audit_id: str) -> float:
            return float(audits.get(audit_id, {}).get("numericValue", 0.0) or 0.0)

        ttfb = 0.0
        lcp_bd = audits.get("lcp-breakdown-insight", {}).get("details", {})
        for item in lcp_bd.get("items", []):
            if item.get("subpart") == "timeToFirstByte" or "first byte" in str(item.get("label", "")).lower():
                ttfb = float(item.get("duration", 0.0) or 0.0)
                break
        if ttfb == 0.0:
            ttfb = num("server-response-time")

        groups.setdefault(key, []).append(
            {
                "score": round((perf.get("score") or 0.0) * 100.0, 1),
                "fcp": num("first-contentful-paint"),
                "lcp": num("largest-contentful-paint"),
                "tbt": num("total-blocking-time"),
                "cls": num("cumulative-layout-shift"),
                "si": num("speed-index"),
                "ttfb": ttfb,
                "audits": audits,
            }
        )

    print("| Page & Device | Runs | Score | FCP (ms) | LCP (ms) | TBT (ms) | CLS | Speed Index (ms) | TTFB (ms) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for key, items in sorted(groups.items()):
        med = lambda field: statistics.median([x[field] for x in items])
        print(
            f"| {key} | {len(items)} | {med('score'):.0f} | {med('fcp'):.0f} | "
            f"{med('lcp'):.0f} | {med('tbt'):.0f} | {med('cls'):.3f} | "
            f"{med('si'):.0f} | {med('ttfb'):.0f} |"
        )

    print("\n### Top Savings / Insights (Run 1 of each group)")
    for key, items in sorted(groups.items()):
        audits = items[0]["audits"]
        savings = []
        for aid, a in audits.items():
            ov = a.get("details", {}).get("overallSavingsMs") or 0
            ob = a.get("details", {}).get("overallSavingsBytes") or 0
            if (ov > 0 or ob > 0) and (a.get("score") is None or a.get("score") < 0.9):
                savings.append((ov, ob, a.get("title", aid), aid))
        savings.sort(reverse=True)
        print(f"\n**{key}:**")
        for ov, ob, title, aid in savings[:3]:
            print(f"- {title} (`{aid}`): {ov:.0f} ms / {ob/1024:.1f} KiB")


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("lighthouse/runs")
    summarize_runs(target)
