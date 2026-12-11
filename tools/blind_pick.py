"""Pick a random scenario from blind/scenarios.txt, run it, and write the answer to blind/answer.txt."""

import random
import subprocess
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python tools/blind_pick.py blind/scenarios.txt")
        sys.exit(1)

    scenarios_file = Path(sys.argv[1])
    lines = [ln.strip() for ln in scenarios_file.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        print("No scenarios found in", scenarios_file)
        sys.exit(1)

    name, cmd = random.choice(lines).split("|", 1)
    answer_path = Path("blind/answer.txt")
    answer_path.parent.mkdir(parents=True, exist_ok=True)
    answer_path.write_text(f"{name}\n{cmd}\n", encoding="utf-8")

    Path("results").mkdir(parents=True, exist_ok=True)
    jtl = Path("results/blind.jtl")
    if jtl.exists():
        jtl.unlink()

    print("Running blind scenario (answer hidden in blind/answer.txt)...")
    subprocess.run(cmd, shell=True, check=True)
    print("Blind run complete -> results/blind.jtl")


if __name__ == "__main__":
    main()
