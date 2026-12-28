#!/usr/bin/env python3
"""Seria pomiarow PSO: dopisuje wyniki do wyniki.csv."""
import csv, os, subprocess

# wersja -> sciezka do programu (dopisz wersje rownolegle, gdy powstana)
PROGRAMS = {"seq": "./pso_main", "watki": "./pso_threads"}
FUNCTIONS = ["woods", "powell"]
SIZES = [1000, 2000, 4000]
THREADS = [1, 2, 3, 4, 6]   # 6 rdzeni fizycznych; wszystkie dziela 240
REPEATS = 5
ITERATIONS = 12000
SWARM = 240
OUT = "pomiary/wyniki_rownolegle.csv"   # uruchamiac z katalogu repo
FIELDS = ["wersja", "funkcja", "n", "p", "powtorzenie", "iteracje", "czas", "f_best"]

new = not os.path.exists(OUT)
with open(OUT, "a", newline="") as fh:
    w = csv.DictWriter(fh, FIELDS)
    if new:
        w.writeheader()
    for rep in range(1, REPEATS + 1):
        for func in FUNCTIONS:
            for n in SIZES:
                for name, path in PROGRAMS.items():
                    for p in ([1] if name == "seq" else THREADS):
                        env = dict(os.environ, OMP_NUM_THREADS=str(p))
                        args = [path, n, ITERATIONS, 42, SWARM, 0.5, 2.0, 2.0,
                                1e-8, 50, -0.5, 0.5, func]
                        res = subprocess.run([str(a) for a in args], env=env,
                                             capture_output=True, text=True, check=True)
                        out = dict(line.split(" = ") for line in res.stdout.splitlines() if " = " in line)
                        w.writerow(dict(wersja=name, funkcja=func, n=n, p=p, powtorzenie=rep,
                                        iteracje=out["iterations"], czas=out["time"],
                                        f_best=out["bestFitness"]))
                        fh.flush()
                        print(name, func, n, p, rep, out["time"])
