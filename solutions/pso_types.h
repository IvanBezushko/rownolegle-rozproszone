#ifndef PSO_TYPES_H
#define PSO_TYPES_H

#include <cstdint>
#include <vector>

using FitnessFunction = double (*)(const std::vector<double> &);
using InitialPositionFunction = std::vector<double> (*)(const int dimension);

struct Result {
  std::vector<double> bestPosition;
  double bestFitness;
  long long iterations;
  double lastCauchyChange;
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
  double maxVelocity;
};

#endif