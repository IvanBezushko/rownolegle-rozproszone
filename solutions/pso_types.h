#ifndef PSO_TYPES_H
#define PSO_TYPES_H

#include <vector>

// Wspolny typ funkcji testowej dla wszystkich wersji PSO.
using TestFunction = double (*)(const double*, int);

// Wspolny wynik dzialania algorytmu.
struct Result {
    std::vector<double> g;
    double f_g;
    long long t;
    double d_t;
};

#endif
