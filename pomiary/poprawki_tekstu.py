#!/usr/bin/env python3
"""Poprawia opis flag kompilatora i liczby powtorzen. Uruchamiac po raport.py i tabele.py, raz."""
import csv, statistics

DOC = "docs/etap_1/Etap_1.tex"
rows = list(csv.DictReader(open("pomiary/surowe.csv")))


def med(func, flags):
    return statistics.median(float(r["czas"]) for r in rows
                             if (r["seria"], r["funkcja"], r["flagi"]) == ("flagi", func, flags))


ratio = sorted(med(f, "-O3 -march=native") / med(f, "-O2") for f in ("woods", "powell"))
assert ratio[0] > 1, "opis zaklada, ze -march=native wydluza czas"
rng = "--".join(f"{x:.2f}".replace(".", "{,}") for x in ratio)

t = open(DOC, encoding="utf-8").read().replace("\r\n", "\n")
a = t.index("\\texttt{-O3 -march=native} skraca")
b = t.index("\\item", a)
t = t[:a] + r"""\texttt{-O3 -march=native} \textbf{wydłuża} czas (""" + rng + r""" raza względem \texttt{-O2})
  i dla funkcji Woods daje inne $f_{best}$ (prawdopodobnie przez inne zaokrąglenia, np. instrukcje FMA).
  Wszystkie porównywane wersje muszą więc mieć te same flagi; przyjęto \texttt{-O2}.
""" + "  " + t[b:]
old = "(jakość rozwiązania: 1 uruchomienie)"
assert t.count(old) == 1
t = t.replace(old, "(kryterium dla małych $n$ i jakość rozwiązania: 1 uruchomienie)")
open(DOC, "w", encoding="utf-8", newline="\n").write(t)
