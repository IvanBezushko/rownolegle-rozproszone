rownolegle-rozproszone
Projekt PRRUZ — optymalizacja globalna algorytmem roju cząstek (PSO).
Struktura
```text
.
├── main.cpp                 # wejście programu i parametry
├── helpers/
│   ├── functions.h          # deklaracje funkcji testowych
│   ├── woods.cpp            # funkcja testowa Woods
│   ├── powell.cpp           # funkcja testowa Powell
│   └── pcg/                 # biblioteka PCG
│       ├── pcg_random.hpp
│       ├── pcg_extras.hpp
│       └── pcg_uint128.hpp
├── solutions/
│   ├── pso_types.h          # wspólny Result, PsoParameters i typy funkcji
│   ├── pso_seq.h            # interfejs wersji sekwencyjnej
│   └── pso_seq.cpp          # implementacja wersji sekwencyjnej
├── compile_flags.txt        # flagi dla clangd
└── Makefile
```
Zależności (PCG)
Projekt używa biblioteki PCG (`pcg64`) jako generatora liczb pseudolosowych — każda cząstka otrzymuje własny, niezależny strumień (`pcg64(seed, particleIndex)`).
Nagłówki (`pcg_random.hpp`, `pcg_extras.hpp`, `pcg_uint128.hpp`) pochodzą z repozytorium `imneme/pcg-cpp`.

Budowanie i uruchomienie
```bash
make
./pso_main [dimension] [maxIterations] [seed] [swarmSize] [inertiaWeight] [cognitiveWeight] [socialWeight] [tolerance] [convergenceWindow] [initialPositionMin] [initialPositionMax] [selectedFunction] [maxVelocity] 
```
Przykład:
```bash
./pso_main 8 1000 42
```
Przykład z pełną listą argumentów:
```bash
./pso_main 4 10000 42 20 0.5 2.0 2.0 1e-8 50 -0.5 0.5 woods 0.1
```
## Parametry wywołania

| Pozycja | Parametr | Typ | Wartość domyślna | Warunek |
| --- | --- | --- | --- | --- |
| 1 | `dimension` | `int` | `4` | dodatnia wielokrotność 4 (`> 0` i `% 4 == 0`) |
| 2 | `maxIterations` | `long long` | `10000` | `> 0` |
| 3 | `seed` | `uint64_t` | `42` | — |
| 4 | `swarmSize` | `int` | `20` | `> 0` |
| 5 | `inertiaWeight` | `double` | `0.5` | — |
| 6 | `cognitiveWeight` | `double` | `2.0` | — |
| 7 | `socialWeight` | `double` | `2.0` | — |
| 8 | `tolerance` | `double` | `1e-8` | `>= 0.0` |
| 9 | `convergenceWindow` | `int` | `50` | `> 0` |
| 10 | `initialPositionMin` | `double` | `-0.5` | `< initialPositionMax` |
| 11 | `initialPositionMax` | `double` | `0.5` | `> initialPositionMin` |
| 12 | `selectedFunction` | `string` | `woods` | `woods`, `powell` |
| 13 | `maxVelocity` | `double` | `0.1` | `> 0` |

Wyjście
Program wypisuje wynik dla funkcji testowej:
```text
bestFitness = <wartość>
residual = <pierwiastek z bestFitness>
```