#ifndef PSO_TYPES_H
#define PSO_TYPES_H

#include <cstdint>
#include <vector>

using TestFunction = double (*)(const std::vector<double>&);

struct Result {
    std::vector<double> bestPosition;
    double bestFitness;
    long long iterations;
    double lastChange;
};

struct PsoParameters {
    int dimension;
    int swarmSize;
    long long maxIterations;
    std::uint64_t seed;
    double inertiaWeight;
    double cognitiveWeight;
    double socialWeight;
    double tolerance;
    int convergenceWindow;
    double initialPositionMin;
    double initialPositionMax;
};

#endif
