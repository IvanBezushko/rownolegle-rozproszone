#!/usr/bin/env python3
"""Serie pomiarowe wersji sekwencyjnej PSO. Uruchamiac w kontenerze, w katalogu repo."""
import csv, os, subprocess, time

OUT = "pomiary"
FUNCS = ["woods", "powell"]
FIELDS = ["seria", "funkcja", "n", "czastki", "max_iter", "tol", "flagi", "powt",
          "iteracje", "czas", "czas_zewn", "f_best", "residuum"]
BASE = "-std=c++17 -isystem helpers/pcg"
SRC = "main.cpp solutions/pso_seq.cpp helpers/woods.cpp helpers/powell.cpp"
BINS = {}


def build(flags):
    if flags not in BINS:
        path = f"/tmp/pso{len(BINS)}"
        subprocess.run(f"g++ {BASE} {flags} {SRC} -o {path}", shell=True, check=True)
        BINS[flags] = path
    return BINS[flags]


fh = open(f"{OUT}/surowe.csv", "w", newline="")
writer = csv.DictWriter(fh, FIELDS)
writer.writeheader()


def run(series, func, n, swarm=240, iters=12000, tol=0, flags="-O2", rep=1):
    args = [build(flags), n, iters, 42, swarm, 0.5, 2.0, 2.0, tol, 50, -0.5, 0.5, func]
    start = time.perf_counter()
    res = subprocess.run([str(a) for a in args], capture_output=True, text=True, check=True)
    outer = time.perf_counter() - start
    out = dict(l.split(" = ") for l in res.stdout.splitlines() if " = " in l)
    writer.writerow(dict(seria=series, funkcja=func, n=n, czastki=swarm, max_iter=iters, tol=tol,
                         flagi=flags, powt=rep, iteracje=out["iterations"], czas=out["time"],
                         czas_zewn=f"{outer:.6f}", f_best=out["bestFitness"], residuum=out["residual"]))
    fh.flush()
    print(series, func, n, swarm, iters, flags, rep, out["time"], flush=True)


# A: glowna seria (kryterium Cauchy'ego wlaczone, limit 12000 iteracji)
for rep in range(1, 6):
    for f in FUNCS:
        for n in (1000, 2000, 4000):
            run("glowna", f, n, tol=1e-8, rep=rep)
# B: czas w funkcji n
for rep in range(1, 4):
    for f in FUNCS:
        for n in (100, 500, 1000, 2000, 4000, 7000, 10000):
            run("rozmiar", f, n, iters=1200, rep=rep)
# C: czas w funkcji liczby czastek
for rep in range(1, 4):
    for f in FUNCS:
        for s in (30, 60, 120, 240, 480):
            run("czastki", f, 1000, swarm=s, iters=1200, rep=rep)
# D: flagi kompilatora
for rep in range(1, 4):
    for f in FUNCS:
        for flags in ("-O0", "-O1", "-O2", "-O3", "-O3 -march=native"):
            run("flagi", f, 1000, iters=1200, flags=flags, rep=rep)
# E: kryterium Cauchy'ego dla malych n (duze n sa w serii glownej)
for f in FUNCS:
    for n in (4, 40, 100):
        run("cauchy", f, n, tol=1e-8)
# F: jakosc rozwiazania w funkcji liczby iteracji
for f in FUNCS:
    for n in (4, 40, 1000):
        for it in (1, 100, 500, 2000, 12000):
            run("zbieznosc", f, n, iters=it)
print("KONIEC")
