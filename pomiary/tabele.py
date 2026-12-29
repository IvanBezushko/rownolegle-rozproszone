#!/usr/bin/env python3
"""Wizualny podzial tabel w Etap_1.tex (zmienia wyglad, nie dane). Uruchamiac po raport.py, raz."""
import re

DOC = "docs/etap_1/Etap_1.tex"
tex = open(DOC, encoding="utf-8").read()
assert "tabglowa" not in tex, "tabele sa juz sformatowane"

tex = tex.replace(r"\begin{document}", r"""\usepackage{colortbl,multirow}
\definecolor{tabglowa}{HTML}{1F4E79}
\definecolor{tabsekw}{HTML}{D6E4F0}
\definecolor{tabpopr}{HTML}{E2F0D9}
\definecolor{tabrown}{HTML}{FCE4D6}
\definecolor{tabpas}{HTML}{F2F2F2}

\begin{document}""", 1)

B = r"\textbf"


def head(text, width=1, spec="|c|", color="tabglowa"):
    white = r"\color{white}" if color == "tabglowa" else ""
    return rf"\multicolumn{{{width}}}{{{spec}}}{{\cellcolor{{{color}}}{white}{B}{{{text}}}}}"


def rows_of(body):
    body = body.replace(r"\hline", "").replace(r"\toprule", "").replace(r"\midrule", "").replace(r"\bottomrule", "")
    return [[c.strip() for c in r.split("&")] for r in body.split("\\\\") if r.strip()]


def zebra(i):
    return "\\rowcolor{tabpas} " if i % 2 else ""


def build(spec, header, lines):
    return ("\\renewcommand{\\arraystretch}{1.3}\n\\begin{tabular}{" + spec + "}\n\\hline\n" + header +
            "".join(lines) + "\\end{tabular}")


def plain(spec, names, data):
    header = " & ".join(head(n) for n in names) + "\\\\\n\\hline\n"
    return build(spec, header, [zebra(i) + " & ".join(r) + "\\\\\n\\hline\n" for i, r in enumerate(data)])


def results(data):
    header = (head("Zadanie", 2) + " & " + head("Sekwencyjnie", 2, "c|", "tabsekw") + " & " +
              head("Poprawność", 2, "c|", "tabpopr") + " & " + head("Równolegle", 2, "c|", "tabrown") + "\\\\\n\\hline\n" +
              " & ".join([head("$n$"), head("$p$"),
                          head("$T$ [s]", color="tabsekw", spec="c|"), head("min--max [s]", color="tabsekw", spec="c|"),
                          head("$f_{best}$", color="tabpopr", spec="c|"), head("residuum", color="tabpopr", spec="c|"),
                          head("$T$ [s]", color="tabrown", spec="c|"), head("$S$", color="tabrown", spec="c|")]) +
              "\\\\\n\\hline\n")
    lines = []
    for i, r in enumerate(data):
        r = list(r)
        r[0], r[2] = B + "{" + r[0] + "}", B + "{" + r[2] + "}"
        lines.append(zebra(i) + " & ".join(r) + "\\\\\n\\hline\n")
    return build("|r|c|r|c|r|r|c|c|", header, lines)


def two_functions(first, data):
    header = (rf"\cellcolor{{tabglowa}} & " + head("Czas [s]", 2, "c|") + "\\\\\n\\cline{2-3}\n" +
              rf"\multirow{{-2}}{{*}}{{\cellcolor{{tabglowa}}\color{{white}}{B}{{{first}}}}} & " +
              head("Woods", color="tabsekw") + " & " + head("Powell", color="tabrown") + "\\\\\n\\hline\n")
    return build("|l|r|r|", header, [zebra(i) + " & ".join(r) + "\\\\\n\\hline\n" for i, r in enumerate(data)])


def cauchy(data):
    header = " & ".join(head(n) for n in ["Funkcja", "$n$", "Iteracje", "Czas [s]", "$f_{best}$", "residuum"]) + "\\\\\n\\hline\n"
    lines = []
    for name, color in (("Woods", "tabsekw"), ("Powell", "tabrown")):
        group = [r for r in data if r[0] == name]
        for i, r in enumerate(group):
            label = ""
            # multirow w ostatnim wierszu bloku, zeby tlo komorek go nie zaslonilo
            if i == len(group) - 1:
                label = rf"\multirow{{-{len(group)}}}{{*}}{{{B}{{{name}}}}}"
            end = "\\hline\\hline\n" if i == len(group) - 1 else "\\cline{2-6}\n"
            lines.append(rf"\cellcolor{{{color}}}{label} & " + " & ".join(r[1:]) + "\\\\\n" + end)
    return build("|c|r|r|r|r|r|", header, lines)


def convert(m):
    table = m.group(0)
    tab = re.search(r"\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})*)\}(.*?)\\end\{tabular\}", table, re.S)
    data = rows_of(tab.group(2))
    cap = re.search(r"\\caption\{(.*)\}", table).group(1)
    if cap.startswith("Parametry"):
        new = plain("|p{5cm}|p{9.5cm}|", ["Parametr", "Wartość / opis"], data[1:])
    elif cap.startswith("Konfiguracja"):
        new = plain("|p{5cm}|p{9.5cm}|", ["Element", "Konfiguracja"], data)
    elif cap.startswith("Czasy wykonania"):
        new = results(data[1:])
    elif cap.startswith("Czas sekwencyjny"):
        new = two_functions("$n$", data[1:])
    elif "1200 iteracji" in cap:
        first = data[0][0]
        new = two_functions(first, data[1:])
    elif cap.startswith("Zakończenie"):
        new = cauchy(data[1:])
    else:
        raise SystemExit("nieznana tabela: " + cap)
    return table[:tab.start()] + new + table[tab.end():]


tex, n = re.subn(r"\\begin\{table\}\[H\].*?\\end\{table\}", convert, tex, flags=re.S)
open(DOC, "w", encoding="utf-8", newline="\n").write(tex)
print("tabele:", n)
