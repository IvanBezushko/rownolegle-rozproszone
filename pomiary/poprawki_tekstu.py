import re
p='docs/etap_1/Etap_1.tex'; t=open(p,encoding='utf-8').read().replace('\r\n','\n')
a=t.index("\\texttt{-O3 -march=native} skraca")
b=t.index("\\item",a)
t=t[:a]+r"""\texttt{-O3 -march=native} \textbf{wydłuża} czas (ok. 1{,}7 raza względem \texttt{-O2})
  i dla funkcji Woods daje inne $f_{best}$ (prawdopodobnie przez inne zaokrąglenia, np. instrukcje FMA).
  Wszystkie porównywane wersje muszą więc mieć te same flagi; przyjęto \texttt{-O2}.
"""+"  "+t[b:]
a=t.index("o ich zakończeniu decyduje limit, a nie zbieżność.")+len("o ich zakończeniu decyduje limit, a nie zbieżność.")
t=t[:a]+r"""
  \item Kryterium potrafi też przerwać obliczenia zbyt wcześnie: dla funkcji Woods i $n=100$ po 112 iteracjach
  ($f_{best}\approx 763$), bo najlepsza pozycja nie zmieniała się przez 50 iteracji."""+t[a:]
open(p,'w',encoding='utf-8',newline='\n').write(t)

# liczba powtorzen, uwaga o -O1
t = open(p, encoding='utf-8').read()


def sub(old, new):
    global t
    assert t.count(old) == 1, (old, t.count(old))
    t = t.replace(old, new)


sub("(jakość rozwiązania: 1 uruchomienie)", "(kryterium dla małych $n$ i jakość rozwiązania: 1 uruchomienie)")
sub("przyjęto \\texttt{-O2}.", "przyjęto \\texttt{-O2} (w tym pomiarze \\texttt{-O1} bywa szybsze, ale flaga jest wspólna dla\n  wszystkich wersji).")
open(p, 'w', encoding='utf-8', newline='\n').write(t)
