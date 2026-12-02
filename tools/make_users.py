"""Generate test users for the performance scripts.

Usage:  py tools/make_users.py [--count 100] [--out data/users.csv]

The output is the same on every run (fixed seed), so users that are already registered in the
application keep matching the file. These are throw-away passwords for local test apps only.
"""
import argparse
import csv
import random
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def make_password(rng):
    """12 characters with upper case, lower case, a digit and a symbol (ASP.NET Identity rules)."""
    required = [rng.choice(string.ascii_uppercase), rng.choice(string.ascii_lowercase),
                rng.choice(string.digits), rng.choice("!@#*_-")]
    rest = [rng.choice(string.ascii_letters + string.digits) for _ in range(8)]
    characters = required + rest
    rng.shuffle(characters)
    return "".join(characters)


def make_users(count, seed=3):
    rng = random.Random(seed)
    for number in range(1, count + 1):
        username = f"perfdata{number:03d}"
        yield username, f"{username}@example.com", make_password(rng)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, default=100)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "users.csv")
    args = parser.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["username", "email", "password"])
        writer.writerows(make_users(args.count))
    print(f"Wrote {args.count} users to {args.out}")


if __name__ == "__main__":
    main()
