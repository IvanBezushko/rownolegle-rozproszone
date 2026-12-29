#!/usr/bin/env python3
"""Wstawia do Etap_1.tex implementacje na watkach i przyspieszenia z pomiary/wyniki_rownolegle.csv.
Uruchamiac raz, po raport.py, tabele.py i poprawki_tekstu.py."""
import csv, re, statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DOC = "docs/etap_1/Etap_1.tex"
NAMES = {"woods": "Woods", "powell": "Powell"}
SIZES = [500, 1000, 2000]
P = [1, 2, 3, 4, 6]
rows = list(csv.DictReader(open("pomiary/wyniki_rownolegle.csv")))


def T(func, n, ver, p):
    return statistics.median(float(r["czas"]) for r in rows
                             if (r["funkcja"], int(r["n"]), r["wersja"], int(r["p"])) == (func, n, ver, p))


def S(func, n, p):
    return T(func, n, "seq", 1) / T(func, n, "watki", p)


def pl(x, d=2):
    return f"{x:.{d}f}".replace(".", "{,}")


for f in NAMES:
    plt.figure(figsize=(7, 4.2))
    for n in SIZES:
        plt.plot(P, [S(f, n, p) for p in P], marker="o", label=f"n={n}")
    plt.plot(P, P, "k--", label="idealne")
    plt.xticks(P)
    plt.xlabel("liczba wątków p")
    plt.ylabel("S(n,p)")
    plt.yticks([1 + 0.5 * i for i in range(11)], [f"{1 + 0.5 * i:g}".replace(".", ",") for i in range(11)])
    plt.minorticks_on()
    plt.gca().set_xticks([1, 2, 3, 4, 5, 6])
    plt.grid(True, which="major", alpha=0.45)
    plt.grid(True, which="minor", alpha=0.18, linewidth=0.6)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"docs/etap_1/img/S_{f}.png", dpi=160)
    plt.close()


def table(f):
    out = ("\\begin{table}[H]\n\\centering\n\\caption{Czasy i przyspieszenie, funkcja " + NAMES[f] +
           " (mediana z 3 powtórzeń)}\n\\renewcommand{\\arraystretch}{1.2}\n\\begin{tabular}{|r|l|r|r|r|r|r|r|}\n\\hline\n"
           "\\rowcolor{tabsekw} $n$ & & sekw. & $p=1$ & $p=2$ & $p=3$ & $p=4$ & $p=6$\\\\\n\\hline\n")
    for n in SIZES:
        out += (f"\\textbf{{{n}}} & $T$ [s] & {pl(T(f, n, 'seq', 1))} & " +
                " & ".join(pl(T(f, n, "watki", p)) for p in P) + "\\\\\n\\cline{2-8}\n")
        out += ("\\rowcolor{tabpas} & $S(n,p)$ & --- & " + " & ".join(f"\\textbf{{{pl(S(f, n, p))}}}" for p in P) +
                "\\\\\n\\hline\n")
    return out + "\\end{tabular}\n\\end{table}\n"


def figure(f):
    return ("\\begin{figure}[H]\n\\centering\n\\includegraphics[width=0.75\\textwidth]{img/S_" + f +
            ".png}\n\\caption{Przyspieszenie $S(n,p)$, funkcja " + NAMES[f] + "}\n\\end{figure}\n")


tex = open(DOC, encoding="utf-8").read().replace("\r\n", "\n")
assert "S_woods.png" not in tex, "watki sa juz wstawione"


def sub(old, new):
    global tex
    assert tex.count(old) == 1, (old, tex.count(old))
    tex = tex.replace(old, new)


def between(start, end, new):
    global tex
    a = tex.index(start)
    b = tex.index(end, a)
    tex = tex[:a] + new + tex[b:]


sub("Implementacja równoległa z użyciem <narzędzie 1>;", "Implementacja równoległa z użyciem wątków POSIX (\\texttt{pthread});")

code = open("solutions/pso_threads.cpp", encoding="utf-8").read().replace("\r\n", "\n")
frag = code[code.index("static void computeRange"):code.index("Result runThreadedPso")].strip()
loop = code[code.index("    pthread_barrier_wait(&shared.start);\n    computeRange(shared, 0);"):
            code.index("    lastCauchyChange = calculateCauchyChange")].rstrip()
loop = "\n".join(l[4:] for l in loop.split("\n"))
between("\\subsection{Narzędzie 1: [nazwa]}", "\\subsection{Narzędzie 2: [nazwa]}", r"""\subsection{Narzędzie 1: wątki POSIX}
\subsubsection{Podział pracy}
Rój dzielony jest na $p$ ciągłych zakresów cząstek o równej wielkości (240 dzieli się przez 1, 2, 3, 4 i 6).
Wątki tworzone są raz, przed pętlą iteracji; wątek główny również liczy swój zakres. Każdy wątek aktualizuje
prędkości, pozycje, wartości funkcji i najlepsze pozycje lokalne tylko swoich cząstek.
\subsubsection{Synchronizacja i współdzielenie danych}
Każdą iterację wyznaczają dwie bariery (\texttt{pthread\_barrier\_t}): start i koniec obliczeń. Między nimi
wątki piszą wyłącznie do danych własnych cząstek, a $g$ tylko czytają. Najlepsze rozwiązanie globalne
i kryterium Cauchy'ego liczy wątek główny po barierze końcowej, więc blokady nie są potrzebne.
Każda cząstka ma własny generator liczb losowych, a remisy w $g$ rozstrzyga niższy indeks, dlatego
wynik i liczba iteracji są identyczne jak w wersji sekwencyjnej dla każdego $p$.
\subsubsection{Implementacja}
\begin{listing}[H]
\caption{Fragment implementacji -- wątki}
\label{lst:threads-impl}
\begin{minted}[linenos, breaklines, fontsize=\small]{c++}
""" + frag + "\n\n// iteracja w watku glownym\n" + loop + r"""
\end{minted}
\end{listing}
\subsubsection{Problemy i rozwiązania}
Tworzenie wątków w każdej iteracji dawałoby narzut przy kilku tysiącach iteracji, dlatego zastosowano
stałą pulę wątków i bariery. Zakończenie pętli sygnalizuje flaga odczytywana po barierze startowej.

""")

# tabele 3 i 4: tylko czesc sekwencyjna, przyspieszenia sa w osobnym rozdziale
tex = tex.replace("|r|c|r|c|r|r|c|c|", "|r|c|r|c|r|r|")
tex, k = re.subn(r" & \\multicolumn\{2\}\{c\|\}\{\\cellcolor\{tabrown\}\\textbf\{Równolegle\}\}", "", tex)
assert k == 2
tex, k = re.subn(r" & \\multicolumn\{1\}\{c\|\}\{\\cellcolor\{tabrown\}\\textbf\{\$T\$ \[s\]\}\} & "
                 r"\\multicolumn\{1\}\{c\|\}\{\\cellcolor\{tabrown\}\\textbf\{\$S\$\}\}", "", tex)
assert k == 2
tex, k = re.subn(r" & --- & ---(?=\\\\)", "", tex)
assert k == 6

sub("Proces był przypięty do jednego procesora wirtualnego (\\texttt{--cpuset-cpus=2}).",
    "W serii sekwencyjnej proces był przypięty do jednego procesora wirtualnego (\\texttt{--cpuset-cpus=2}).")
sub("Na obecnym etapie zmierzono wyłącznie wersję sekwencyjną ($p=1$).",
    "Wersję na wątkach zmierzono dla $p\\in\\{1,2,3,4,6\\}$ (6 rdzeni fizycznych, po jednym procesorze wirtualnym\n"
    "na rdzeń: \\texttt{--cpuset-cpus=0,2,4,6,8,10}); wersję sekwencyjną powtórzono w tej samej serii.\n"
    "Każdy pomiar w serii przyspieszeń powtórzono 3 razy.")

flags = list(csv.DictReader(open("pomiary/surowe.csv")))


def F(func, flag):
    return statistics.median(float(r["czas"]) for r in flags
                             if (r["seria"], r["funkcja"], r["flagi"]) == ("flagi", func, flag))


o0 = [F(f, "-O0") / F(f, "-O2") for f in NAMES]
O0 = "--".join(dict.fromkeys(f"{x:.0f}" for x in sorted(o0)))
Ox = f"{max(abs(F(f, g) / F(f, '-O2') - 1) for f in NAMES for g in ('-O1', '-O3')) * 100:.0f}"
a1, a6 = [S(f, n, 6) for f in NAMES for n in SIZES], [S(f, n, 1) for f in NAMES for n in SIZES]
ex_t1, ex_tp = T("woods", 2000, "seq", 1), T("woods", 2000, "watki", 6)
between("\\subsection{Przykładowe obliczenie}", "\\section{Wnioski}", r"""\subsection{Przykładowe obliczenie}
Dla funkcji Woods, $n=2000$, $p=6$; jako $T(n,1)$ przyjęto czas wersji sekwencyjnej:
\[
S(2000,6)=\frac{""" + pl(ex_t1) + "}{" + pl(ex_tp) + "}=" + pl(ex_t1 / ex_tp) + r""".
\]

\subsection{Wyniki przyspieszenia}
""" + table("woods") + figure("woods") + table("powell") + figure("powell") + r"""
\subsection{Analiza wyników}
\begin{itemize}
  \item Na 6 wątkach przyspieszenie wynosi od """ + pl(min(a1)) + " do " + pl(max(a1)) + r""" i na ogół rośnie z $n$,
  ale jest wyraźnie mniejsze od idealnego. Możliwe przyczyny (nie weryfikowano ich osobno) to niższe taktowanie
  przy wielu obciążonych rdzeniach, przepustowość pamięci i praca w maszynie wirtualnej.
  \item Dla $p=1$ czas wersji na wątkach jest zbliżony do sekwencyjnej ($S$ od """ + pl(min(a6)) + " do " + pl(max(a6)) + r""").
  \item We wszystkich pomiarach $f_{best}$ i liczba iteracji były identyczne jak w wersji sekwencyjnej.
  \item Czas rośnie w przybliżeniu liniowo z $n$, liczbą cząstek i liczbą iteracji.
  \item Kompilacja z \texttt{-O0} jest """ + O0 + r""" razy wolniejsza niż \texttt{-O2}, natomiast \texttt{-O1}, \texttt{-O2}
  i \texttt{-O3} różnią się o najwyżej """ + Ox + r"""\%. \texttt{-O3 -march=native} wydłuża czas i dla funkcji Woods zmienia $f_{best}$.
  Wszystkie wersje kompilowano z \texttt{-O2}.
  \item Dla $n=500$--$2000$ kryterium Cauchy'ego nie przerwało obliczeń przed limitem 12000 iteracji.
\end{itemize}

""")
sub("Zmierzono wersję sekwencyjną dla obu funkcji;", "Zmierzono wersję sekwencyjną i wersję na wątkach dla obu funkcji;")
sub("Analiza przyspieszenia zostanie uzupełniona po wykonaniu wersji równoległych.",
    "Wersja na wątkach daje takie same wyniki jak sekwencyjna i na 6 rdzeniach skraca czas około trzykrotnie lub więcej.")
open(DOC, "w", encoding="utf-8", newline="\n").write(tex)
print("OK")
