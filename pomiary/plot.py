#!/usr/bin/env python3
"""Z wyniki.csv: tabela median i wykresy S(n,p) = T(n,1) / T(n,p)."""
import csv, statistics
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

times = defaultdict(list)
with open("pomiary/wyniki_rownolegle.csv") as fh:
    for r in csv.DictReader(fh):
        times[r["wersja"], r["funkcja"], int(r["n"]), int(r["p"])].append(float(r["czas"]))
med = {k: statistics.median(v) for k, v in times.items()}

print("wersja funkcja n p T[s] S")
curves = defaultdict(list)
for (ver, func, n, p), t in sorted(med.items()):
    s = med["seq", func, n, 1] / t
    print(ver, func, n, p, f"{t:.3f}", f"{s:.2f}")
    if ver != "seq":
        curves[ver, func].append((n, p, s))

for (ver, func), pts in curves.items():
    plt.figure()
    for n in sorted({x[0] for x in pts}):
        xy = [(p, s) for m, p, s in pts if m == n]
        plt.plot(*zip(*xy), marker="o", label=f"n={n}")
    ps = sorted({x[1] for x in pts})
    plt.plot(ps, ps, "k--", label="idealne")
    plt.xlabel("p")
    plt.ylabel("S(n,p)")
    plt.title(f"{ver}, {func}")
    plt.legend()
    plt.grid(True)
    plt.savefig(f"pomiary/S_{ver}_{func}.png", dpi=150)
    plt.close()
