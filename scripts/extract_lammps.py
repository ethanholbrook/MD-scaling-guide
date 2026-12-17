"""Convert LAMMPS Loop time summaries to draft contribution rows."""

import argparse
import csv
import re
import sys
from pathlib import Path

LOOP = re.compile(
    r"^\s*Loop time of (\S+) on (\d+) procs for (\d+) steps with (\d+) atoms"
)
TEMPLATE = Path(__file__).resolve().parents[1] / "contribution_template.csv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument("--nodes", required=True, type=int)
    parser.add_argument("--timestep-fs", required=True, type=float)
    parser.add_argument("--series", required=True, help="Short identifier for this sweep")
    args = parser.parse_args()
    if args.nodes < 1 or not 0 < args.timestep_fs < float("inf"):
        parser.error("Use positive nodes and a positive finite timestep.")

    with TEMPLATE.open(newline="") as template:
        writer = csv.DictWriter(sys.stdout, next(csv.reader(template)))
    writer.writeheader()
    count = 0
    for log in args.logs:
        found = False
        with log.open(errors="replace") as source:
            for line in source:
                match = LOOP.match(line)
                if not match:
                    continue
                seconds, procs, steps, atoms = match.groups()
                if not 0 < float(seconds) < float("inf") or min(int(steps), int(atoms)) < 1:
                    continue
                count += 1
                found = True
                writer.writerow(dict(
                    run_id=f"{args.series}-{args.nodes}n-{count}", series_id=args.series,
                    engine="LAMMPS", nodes=args.nodes, node_basis="user supplied",
                    timestep_fs=args.timestep_fs, timestep_basis="user supplied",
                    timed_steps=steps, atoms=atoms, loop_s=seconds,
                    review_notes=f"Loop reports {procs} procs. Verify MPI layout and run type.",
                    public_release="pending",
                ))
        if not found:
            print(f"No usable loop in {log}", file=sys.stderr)
    return 0 if count else 1


if __name__ == "__main__":
    sys.exit(main())
