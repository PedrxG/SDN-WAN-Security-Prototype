import csv
from pathlib import Path
import subprocess
import time

IPTABLES = "/usr/sbin/iptables"
OUTPUT_CSV = Path(__file__).resolve().parent / "traditional-firewall-timing.csv"

RULE = [
    "-s", "10.2.0.0/24",
    "-d", "10.3.0.0/24",
    "-p", "tcp",
    "--dport", "80",
    "-j", "DROP"
]

results = []

for trial in range(1, 11):
    start = time.perf_counter_ns()

    result = subprocess.run(
        [IPTABLES, "-I", "FORWARD", "1"] + RULE,
        capture_output=True,
        text=True
    )

    elapsed_ms = (time.perf_counter_ns() - start) / 1_000_000

    if result.returncode != 0:
        raise RuntimeError(result.stderr)

    results.append((trial, elapsed_ms))

    cleanup = subprocess.run(
        [IPTABLES, "-D", "FORWARD"] + RULE,
        capture_output=True,
        text=True
    )

    if cleanup.returncode != 0:
        raise RuntimeError(cleanup.stderr)

with open(
    OUTPUT_CSV,
    "w",
    newline=""
) as file:
    writer = csv.writer(file)
    writer.writerow(["Trial", "Elapsed_ms"])
    writer.writerows(results)

print("TRADITIONAL FIREWALL TIMING")
for trial, elapsed in results:
    print(f"Trial {trial}: {elapsed:.6f} ms")

print(f"Results saved to {OUTPUT_CSV}")
