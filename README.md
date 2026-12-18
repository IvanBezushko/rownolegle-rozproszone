# rownolegle-rozproszone

Projekt PRRUZ — optymalizacja globalna algorytmem roju cząstek (PSO).

## Struktura

```text
.
├── main.cpp                 # wejście programu i parametry
├── helpers/
│   ├── rng.h / rng.cpp      # wspólny generator liczb pseudolosowych
│   ├── functions.h          # deklaracje funkcji testowych
│   ├── woods.cpp            # funkcja testowa Woods
│   └── powell.cpp           # funkcja testowa Powell
├── solutions/
│   ├── pso_types.h          # wspólny Result i typ funkcji celu
│   ├── pso_seq.h            # interfejs wersji sekwencyjnej
│   └── pso_seq.cpp          # implementacja wersji sekwencyjnej
└── Makefile
```

## Budowanie i uruchomienie

```bash
make
./pso_seq [n] [T_max] [seed]
```

Przykład:

```bash
./pso_seq 8 1000 42
```

Domyślnie: `n = 4`, `T_max = 10000`, `seed = 42`.