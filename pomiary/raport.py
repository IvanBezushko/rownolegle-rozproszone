#!/usr/bin/env python3
"""Z pomiary/surowe.csv: wykresy i uzupelnienie docs/etap_1/Etap_1.tex. Uruchamiac raz, na czystym szablonie."""
import csv, re, statistics
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator, FuncFormatter, LogLocator, NullFormatter

DOC = "docs/etap_1/Etap_1.tex"
IMG = "docs/etap_1/img"
NAMES = {"woods": "Woods", "powell": "Powell"}

rows = list(csv.DictReader(open("pomiary/surowe.csv")))


def sel(series, **kw):
    return [r for r in rows if r["seria"] == series and all(r[k] == str(v) for k, v in kw.items())]


def times(series, **kw):
    return [float(r["czas"]) for r in sel(series, **kw)]


def med(series, **kw):
    return statistics.median(times(series, **kw))


def pl(x, d=3):
    return f"{x:.{d}f}".replace(".", "{,}")


def sci(x):
    x = float(x)
    if x == 0:
        return "$0$"
    if 0.01 <= x < 10000:
        return f"${x:.4g}$".replace(".", "{,}")
    m, e = f"{x:.2e}".split("e")
    return f"${m.replace('.', '{,}')}\\cdot 10^{{{int(e)}}}$"


def table(caption, spec, head, body):
    return ("\\begin{table}[H]\n\\centering\n\\caption{" + caption + "}\n\\begin{tabular}{" + spec +
            "}\n\\toprule\n" + head + "\\\\\n\\midrule\n" + "".join(l + "\\\\\n" for l in body) +
            "\\bottomrule\n\\end{tabular}\n\\end{table}\n")


def figure(name, caption):
    return ("\\begin{figure}[H]\n\\centering\n\\includegraphics[width=0.8\\textwidth]{img/" + name +
            "}\n\\caption{" + caption + "}\n\\end{figure}\n")


def grid():
    ax = plt.gca()
    ax.set_axisbelow(True)
    ax.grid(True, which="major", alpha=0.45)
    ax.grid(True, which="minor", alpha=0.18, linewidth=0.6)


def log_axis(axis, subs=(1, 2, 5)):
    axis.set_major_locator(LogLocator(base=10, subs=subs, numticks=100))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    axis.set_minor_locator(LogLocator(base=10, subs=range(1, 10), numticks=100))
    axis.set_minor_formatter(NullFormatter())


def plot(name, series, key, values, xlabel, log=False):
    plt.figure(figsize=(7, 4.2))
    for f in NAMES:
        t = [times(series, funkcja=f, **{key: v}) for v in values]
        y = [statistics.median(a) for a in t]
        err = [[m - min(a) for m, a in zip(y, t)], [max(a) - m for m, a in zip(y, t)]]
        plt.errorbar(values, y, yerr=err, marker="o", capsize=3, label=NAMES[f])
    ax = plt.gca()
    if log:
        plt.xscale("log")
        plt.yscale("log")
        log_axis(ax.yaxis)
        log_axis(ax.xaxis)
        ax.set_xticks(values, [str(v) for v in values])
    else:
        ax.set_xticks(values)
        ax.xaxis.set_minor_locator(AutoMinorLocator(2))
        ax.yaxis.set_major_locator(plt.MultipleLocator(1))
        ax.yaxis.set_minor_locator(AutoMinorLocator(4))
    plt.xlabel(xlabel)
    plt.ylabel("czas [s] (mediana, zakres min-max)")
    grid()
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{IMG}/{name}", dpi=160)
    plt.close()


SIZES = [500, 1000, 2000]
NS = [100, 500, 1000, 2000, 4000, 7000, 10000]
SW = [30, 60, 120, 240, 480]
FLAGS = ["-O0", "-O1", "-O2", "-O3", "-O3 -march=native"]
plot("czas_n.png", "rozmiar", "n", NS, "wymiar problemu n", log=True)
plot("czas_czastki.png", "czastki", "czastki", SW, "liczba cząstek")

plt.figure(figsize=(7, 4.2))
for i, f in enumerate(NAMES):
    values = [med("flagi", funkcja=f, flagi=g) for g in FLAGS]
    bars = plt.bar([x + 0.4 * i - 0.2 for x in range(len(FLAGS))], values, 0.4, label=NAMES[f])
    plt.bar_label(bars, labels=[f"{v:.2f}".replace(".", ",") for v in values], padding=2, fontsize=8)
plt.xticks(range(len(FLAGS)), FLAGS)
plt.yscale("log")
plt.ylim(1, 120)
log_axis(plt.gca().yaxis)
grid()
plt.gca().grid(False, axis="x", which="both")
plt.ylabel("czas [s] (skala log.)")
plt.legend()
plt.tight_layout()
plt.savefig(f"{IMG}/czas_flagi.png", dpi=160)
plt.close()

plt.figure(figsize=(7, 5.6))
ITS = [1, 100, 500, 2000, 12000]
for f, style in (("woods", "o-"), ("powell", "s--")):
    for n in (4, 40, 1000):
        y = [max(float(sel("zbieznosc", funkcja=f, n=n, max_iter=i)[0]["f_best"]), 1e-30) for i in ITS]
        plt.plot(ITS, y, style, label=f"{NAMES[f]}, n={n}")
plt.xscale("log")
plt.yscale("log")
log_axis(plt.gca().xaxis)
plt.gca().set_xticks([1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 12000],
                     ["1", "2", "5", "10", "20", "50", "100", "200", "500", "1000", "2000", "5000", "12000"])
plt.xticks(fontsize=8)
plt.gca().yaxis.set_major_locator(LogLocator(base=10, numticks=100))
plt.gca().yaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10), numticks=1000))
plt.gca().yaxis.set_minor_formatter(NullFormatter())
plt.yticks(fontsize=8)
plt.xlabel("liczba iteracji")
plt.ylabel("f_best (obcięte od dołu do 1e-30)")
grid()
plt.legend(ncol=2, fontsize=8)
plt.tight_layout()
plt.savefig(f"{IMG}/zbieznosc.png", dpi=160)
plt.close()


def results(f):
    body = []
    for n in SIZES:
        t = times("glowna", funkcja=f, n=n)
        r = sel("glowna", funkcja=f, n=n)[0]
        body.append(f"{n} & 1 & {pl(statistics.median(t))} & {pl(min(t))}--{pl(max(t))} & "
                    f"{sci(r['f_best'])} & {sci(r['residuum'])} & --- & ---")
    return table(f"Czasy wykonania dla funkcji {NAMES[f]} (kryterium Cauchy'ego, limit 12000 iteracji, 240 cząstek, mediana z 5 powtórzeń)",
                 "rrrcrrcc",
                 "$n$ & $p$ & $T_{sekw}$ [s] & min--max [s] & $f_{best}$ & residuum & $T_{rown}$ [s] & $S$", body)


extra = "\\subsection{Czas w funkcji wymiaru problemu}\n"
extra += table("Czas sekwencyjny dla 1200 iteracji (mediana z 3 powtórzeń)", "rrr",
               "$n$ & Woods [s] & Powell [s]",
               [f"{n} & {pl(med('rozmiar', funkcja='woods', n=n))} & {pl(med('rozmiar', funkcja='powell', n=n))}" for n in NS])
extra += figure("czas_n.png", "Czas w funkcji wymiaru problemu (skale logarytmiczne)")
extra += "\\subsection{Czas w funkcji liczby cząstek}\n"
extra += table("$n=1000$, 1200 iteracji (mediana z 3 powtórzeń)", "rrr", "Cząstki & Woods [s] & Powell [s]",
               [f"{s} & {pl(med('czastki', funkcja='woods', czastki=s))} & {pl(med('czastki', funkcja='powell', czastki=s))}" for s in SW])
extra += figure("czas_czastki.png", "Czas w funkcji liczby cząstek")
extra += "\\subsection{Wpływ opcji kompilatora}\n"
extra += table("$n=1000$, 1200 iteracji (mediana z 3 powtórzeń)", "lrr", "Flagi & Woods [s] & Powell [s]",
               [f"\\texttt{{{g}}} & {pl(med('flagi', funkcja='woods', flagi=g))} & {pl(med('flagi', funkcja='powell', flagi=g))}" for g in FLAGS])
extra += figure("czas_flagi.png", "Czas w zależności od opcji kompilatora")
extra += "\\subsection{Kryterium zbieżności Cauchy'ego}\n"
body = []
for f in NAMES:
    for n in (4, 40, 100, 500, 1000, 2000):
        s = "glowna" if n >= 500 else "cauchy"
        r = sel(s, funkcja=f, n=n)[0]
        body.append(f"{NAMES[f]} & {n} & {r['iteracje']} & {pl(med(s, funkcja=f, n=n))} & {sci(r['f_best'])} & {sci(r['residuum'])}")
extra += table("Zakończenie przez kryterium Cauchy'ego (tol $=10^{-8}$, okno 50, limit 12000 iteracji)",
               "lrrrrr", "Funkcja & $n$ & Iteracje & Czas [s] & $f_{best}$ & residuum", body)
extra += "\\subsection{Jakość rozwiązania w funkcji liczby iteracji}\n"
extra += figure("zbieznosc.png", "Najlepsza wartość funkcji celu w funkcji liczby iteracji (240 cząstek)")

tex = open(DOC, encoding="utf-8").read().replace("\r\n", "\n")


def sub(old, new, count=1):
    global tex
    assert tex.count(old) >= 1, old
    tex = tex.replace(old, new, count)


def between(start, end, new):
    global tex
    a = tex.index(start)
    b = tex.index(end, a)
    tex = tex[:a] + new + tex[b:]


sub(r"\newcommand{\dataRaportu}{<data>}", r"\newcommand{\dataRaportu}{29.12.2026}")
between(r"  \item \textbf{Funkcja 1 -- [nazwa]:}", r"\end{enumerate}", r"""  \item \textbf{Funkcja 1 -- Woods:}
  \[
  \begin{aligned}
    f_1(x)=\sum_{i=1}^{n/4}\big[&100(x_{4i-2}-x_{4i-3}^2)^2+(1-x_{4i-3})^2+90(x_{4i}-x_{4i-1}^2)^2\\
    &+(1-x_{4i-1})^2+10(x_{4i-2}+x_{4i}-2)^2+0{,}1(x_{4i-2}-x_{4i})^2\big],
  \end{aligned}
  \]
  $x^{(0)}=(-3,-1,-3,-1,\ldots)$, minimum $f_1=0$ w $x=(1,\ldots,1)$.
  \item \textbf{Funkcja 2 -- Powell (singular):}
  \[
  \begin{aligned}
    f_2(x)=\sum_{i=1}^{n/4}\big[&(x_{4i-3}+10x_{4i-2})^2+5(x_{4i-1}-x_{4i})^2\\
    &+(x_{4i-2}-2x_{4i-1})^4+10(x_{4i-3}-x_{4i})^4\big],
  \end{aligned}
  \]
  $x^{(0)}=(3,-1,0,1,\ldots)$, minimum $f_2=0$ w $x=(0,\ldots,0)$.
""")
a = tex.index("W przypadku przekroczenia dopuszczalnego zakresu")
b = tex.index("Algorytm kończy działanie", a)
tex = tex[:a] + r"""Liczby $r_1,r_2$ losowane są niezależnie dla każdej cząstki i każdego wymiaru z przedziału $[0,1)$.
Każda współrzędna prędkości jest ograniczana do $[-0{,}1;0{,}1]$. Pozycje nie są ograniczane (zadanie bez ograniczeń).

""" + tex[b:]
for old, new in [
    (r"Liczba cząstek & [wartość]", r"Liczba cząstek & 240 (w serii dodatkowej 30--480)"),
    (r"Wymiar problemu & [wartość]", r"Wymiar problemu & 500, 1000, 2000 (w seriach dodatkowych 4--10000)"),
    (r"$\omega$ & [wartość]", r"$\omega$ & 0{,}5"),
    (r"$c_1$, $c_2$ & [wartości]", r"$c_1$, $c_2$ & 2{,}0; 2{,}0"),
    (r"Maksymalna liczba iteracji & [wartość]", r"Maksymalna liczba iteracji & 12000"),
    (r"[opis, w tym kryterium zbieżności]", r"Kryterium Cauchy'ego, tol $=10^{-8}$, okno 50, limit 12000 iteracji. Serie dodatkowe (czas w funkcji $n$, cząstek i flag): stała liczba iteracji (tol $=0$)"),
    (r"Zakres pozycji i prędkości & [zakresy]", r"Zakres pozycji i prędkości & Pozycje początkowe z $[-0{,}5;0{,}5]$ (pierwsza cząstka: $x^{(0)}$), prędkości początkowe 0; w trakcie obliczeń prędkość każdej współrzędnej ograniczona do $[-0{,}1;0{,}1]$, pozycje bez ograniczeń"),
    (r"kryterium \textbf{TODO: DODAĆ NASZ KRYTERIUM}", r"kryterium Cauchy'ego: obliczenia kończą się, gdy $\|g^{(t)}-g^{(t-1)}\|_2<10^{-8}$ przez 50 kolejnych iteracji."),
]:
    sub(old, new)

fb = {(f, n): sci(sel("glowna", funkcja=f, n=n)[0]["f_best"]) for f in NAMES for n in SIZES}
sm = {f: sci(sel("cauchy", funkcja=f, n=4)[0]["f_best"]) for f in NAMES}
sub(r"""\subsection{Weryfikacja poprawności}
TODO""", rf"""\subsection{{Weryfikacja poprawności}}
Obie funkcje mają minimum równe 0, więc jako miarę błędu program wypisuje residuum $\sqrt{{f_{{best}}}}$.
Dla $n=4$ algorytm osiąga $f_{{best}}$ równe {sm['woods']} (Woods) i {sm['powell']} (Powell), co potwierdza
poprawność implementacji na małym zadaniu. Dla dużych $n$ rozwiązanie jest wciąż daleko od minimum
(Woods, $n=2000$: $f_{{best}}=${fb['woods', 2000]}), więc nie należy go traktować jako przybliżenia minimum.
Powtórzenia z tym samym ziarnem dają identyczne $f_{{best}}$.""")

between(r"\begin{tabular}{p{5cm}|p{10cm}}", r"\end{table}", r"""\begin{tabular}{p{5cm}|p{10cm}}
Procesor & Intel Core i5-11400H, 2{,}70 GHz\\ \hline
Liczba rdzeni fizycznych / wątków sprzętowych & 6 / 12\\ \hline
Pamięć RAM & 15{,}7 GB (maszyna wirtualna Dockera: ok. 7{,}6 GiB)\\ \hline
System operacyjny & Windows 11 Home; pomiary w kontenerze Debian 13 (WSL2, Docker 29.8.2)\\ \hline
Kompilator i wersja & g++ 14.4.0\\ \hline
Opcje kompilacji & \texttt{-std=c++17 -O2}\\ \hline
Język programowania & C++17\\ \hline
\end{tabular}
""")
between("Testy przeprowadzono dla obu funkcji", r"\subsection{Pomiar czasu}", r"""Testy przeprowadzono dla obu funkcji i różnych rozmiarów problemu. Dla $n=2000$ i 12000 iteracji
obliczenia sekwencyjne trwają ok. CZAS_MAX s (limit z zasad: 2 minuty). Seria główna: 5 powtórzeń,
serie dodatkowe: 3 powtórzenia (jakość rozwiązania: 1 uruchomienie); podawana jest mediana.
Proces był przypięty do jednego procesora wirtualnego (\texttt{--cpuset-cpus=2}).
Na obecnym etapie zmierzono wyłącznie wersję sekwencyjną ($p=1$).

""")
sub("TODO: Opisać użyty mechanizm pomiaru czasu oraz wskazać, czy pomiar obejmuje inicjalizację, obliczenia, synchronizację i komunikację.",
    r"""Czas mierzony jest w programie zegarem \texttt{std::chrono::steady\_clock} wokół wywołania algorytmu.
Obejmuje inicjalizację roju i obliczenia, nie obejmuje parsowania argumentów ani wypisywania wyników.
Kontrolnie zmierzono też czas całego procesu z zewnątrz: różnica wynosi kilka milisekund.
W wersjach równoległych pomiar powinien obejmować także tworzenie wątków/procesów i synchronizację.""")

between(r"\subsection{Wyniki dla funkcji 1}", r"\section{Analiza przyspieszenia i skalowalności}",
        r"""Celem optymalizacji jest, aby wektory pozycji cząstek zbiegały do minimum funkcji, w którym jej wartość
wynosi 0 (dla funkcji Woods w punkcie $(1,\ldots,1)$, dla funkcji Powella w punkcie $(0,\ldots,0)$).
Dlatego obok czasów podano $f_{best}$ i residuum $\sqrt{f_{best}}$: im bliżej zera, tym lepsze rozwiązanie.

""" + "\\subsection{Wyniki dla funkcji 1}\n" + results("woods") +
        "\\subsection{Wyniki dla funkcji 2}\n" + results("powell") + extra + "\n")

r = {f: med("rozmiar", funkcja=f, n=10000) / med("rozmiar", funkcja=f, n=1000) for f in NAMES}
o = {f: med("flagi", funkcja=f, flagi="-O0") / med("flagi", funkcja=f, flagi="-O2") for f in NAMES}
o3 = {f: 100 * (1 - med("flagi", funkcja=f, flagi="-O3 -march=native") / med("flagi", funkcja=f, flagi="-O2")) for f in NAMES}
sub(r"""\subsection{Analiza wyników}
TODO""", rf"""\subsection{{Analiza wyników}}
Przyspieszenia nie można jeszcze policzyć, ponieważ nie ma pomiarów wersji równoległych. Dla wersji sekwencyjnej:
\begin{{itemize}}
  \item Czas rośnie w przybliżeniu liniowo z $n$, liczbą cząstek i liczbą iteracji: dziesięciokrotnie większe $n$
  (1000 do 10000) daje czas większy {pl(r['woods'], 1)} raza (Woods) i {pl(r['powell'], 1)} raza (Powell).
  \item Kompilacja z \texttt{{-O0}} jest {pl(o['woods'], 0)}--{pl(o['powell'], 0)} razy wolniejsza niż \texttt{{-O2}}.
  \texttt{{-O3 -march=native}} skraca czas o {pl(o3['powell'], 0)}--{pl(o3['woods'], 0)}\% względem \texttt{{-O2}}.
  Wszystkie porównywane wersje muszą więc mieć te same flagi.
  \item Dla $n=500$--$2000$ kryterium Cauchy'ego zwykle nie przerywa obliczeń przed limitem 12000 iteracji
  (liczbę iteracji podaje tabela w sekcji o kryterium), więc o ich zakończeniu decyduje limit, a nie zbieżność.
\end{{itemize}}""")
sub(r"""\section{Wnioski}
TODO""", r"""\section{Wnioski}
Zmierzono wersję sekwencyjną dla obu funkcji; rozmiary do $n=2000$ mieszczą się w limicie 2 minut.
Koszt obliczeń jest liniowy względem rozmiaru roju i wymiaru, a praca cząstek w iteracji jest niezależna,
co daje podstawę do zrównoleglenia po cząstkach. Dla dużych $n$ przy 240 cząstkach i 12000 iteracji algorytm
nie osiąga minimum, więc czasy opisują koszt obliczeń, a nie czas znalezienia rozwiązania.
Analiza przyspieszenia zostanie uzupełniona po wykonaniu wersji równoległych.""")

sub("CZAS_MAX", f"{max(med('glowna', funkcja=f, n=2000) for f in NAMES):.0f}")
open(DOC, "w", encoding="utf-8", newline="\n").write(tex)
print("OK")
