#include "pso_seq.h"
#include "pcg_random.hpp"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <random>
#include <vector>

struct Swarm {
  std::vector<std::vector<double>> positions;
  std::vector<std::vector<double>> velocities;
  std::vector<std::vector<double>> personalBestPositions;
  std::vector<double> personalBestFitness;
  std::vector<double> globalBestPosition;
  double globalBestFitness = std::numeric_limits<double>::max();
  std::vector<pcg64> rngs;
};

static int findBestIndex(const std::vector<double> &fitnessValues, int swarmSize) {
  int bestIndex = 0;
  for (int i = 1; i < swarmSize; i++) {
    if (fitnessValues.at(i) < fitnessValues.at(bestIndex)) {
      bestIndex = i;
    }
  }
  return bestIndex;
}

static inline double calculateVelocity(double velocity,
                                       const PsoParameters &parameters,
                                       const double randomCognitive,
                                       const double personalBest,
                                       const double position,
                                       const double randomSocial,
                                       const double globalBest) {
  return (parameters.inertiaWeight * velocity) + (parameters.cognitiveWeight * randomCognitive * (personalBest - position)) +
         (parameters.socialWeight * randomSocial * (globalBest - position));
}

static Swarm initializePopulation(FitnessFunction fitness, InitialPositionFunction initialPosition, const PsoParameters &parameters) {
  Swarm swarm;

  swarm.positions.assign(parameters.swarmSize, std::vector<double>(parameters.dimension));
  swarm.velocities.assign(parameters.swarmSize, std::vector<double>(parameters.dimension, 0.0));
  swarm.personalBestPositions.assign(parameters.swarmSize, std::vector<double>(parameters.dimension));
  swarm.personalBestFitness.resize(parameters.swarmSize);
  swarm.rngs.reserve(parameters.swarmSize);
  for (int i = 0; i < parameters.swarmSize; i++) {
    swarm.rngs.emplace_back(parameters.seed, static_cast<std::uint64_t>(i));
  }

  std::uniform_real_distribution<double> initialPositionDistribution(parameters.initialPositionMin, parameters.initialPositionMax);

  swarm.positions.at(0) = initialPosition(parameters.dimension);

  for (int i = 1; i < parameters.swarmSize; i++) {
    for (int j = 0; j < parameters.dimension; j++) {
      swarm.positions.at(i).at(j) = initialPositionDistribution(swarm.rngs.at(i));
    }
  }

  for (int i = 0; i < parameters.swarmSize; i++) {
    swarm.personalBestPositions.at(i) = swarm.positions.at(i);
    swarm.personalBestFitness.at(i) = fitness(swarm.positions.at(i));
  }

  const int bestIndex = findBestIndex(swarm.personalBestFitness, parameters.swarmSize);
  swarm.globalBestPosition = swarm.personalBestPositions.at(bestIndex);
  swarm.globalBestFitness = swarm.personalBestFitness.at(bestIndex);

  return swarm;
}

static void generateNewPopulation(Swarm &swarm, FitnessFunction fitness, const PsoParameters &parameters) {
  std::uniform_real_distribution<double> randomDistribution(0.0, 1.0);
  const double maxVelocity = parameters.maxVelocity;
  const int swarmSize = parameters.swarmSize;
  const int dimension = parameters.dimension;

  const auto &globalBest = swarm.globalBestPosition;

  for (int i = 0; i < swarmSize; ++i) {
    pcg64 &particleRng = swarm.rngs.at(i);

    auto &velocities = swarm.velocities.at(i);
    auto &positions = swarm.positions.at(i);
    const auto &personalBest = swarm.personalBestPositions.at(i);

    for (int j = 0; j < dimension; ++j) {
      const double randomCognitive = randomDistribution(particleRng);
      const double randomSocial = randomDistribution(particleRng);

      double &velocity = velocities.at(j);
      double &position = positions.at(j);
      velocity =
          std::clamp(calculateVelocity(velocity, parameters, randomCognitive, personalBest.at(j), position, randomSocial, globalBest.at(j)),
                     -maxVelocity,
                     maxVelocity);
      position += velocity;
    }

    const double newFitness = fitness(positions);
    if (newFitness < swarm.personalBestFitness.at(i)) {
      swarm.personalBestPositions.at(i) = positions;
      swarm.personalBestFitness.at(i) = newFitness;
    }
  }
}

static void updateGlobalBest(Swarm &swarm, const PsoParameters &parameters) {
  const int bestIndex = findBestIndex(swarm.personalBestFitness, parameters.swarmSize);

  if (swarm.personalBestFitness.at(bestIndex) < swarm.globalBestFitness) {
    swarm.globalBestFitness = swarm.personalBestFitness.at(bestIndex);
    swarm.globalBestPosition = swarm.personalBestPositions.at(bestIndex);
  }
}

static double calculateCauchyChange(const std::vector<double> &first, const std::vector<double> &second, const int dimension) {
  double sum = 0.0;
  for (int j = 0; j < dimension; j++) {
    const double difference = first.at(j) - second.at(j);
    sum += difference * difference;
  }
  return std::sqrt(sum);
}

Result runSequentialPso(FitnessFunction fitness, InitialPositionFunction initialPosition, const PsoParameters &parameters) {
  Swarm swarm = initializePopulation(fitness, initialPosition, parameters);

  int consecutiveSmallChanges = 0;
  long long iteration = 0;
  double lastCauchyChange = 0.0;

  for (long long currentIteration = 1; currentIteration <= parameters.maxIterations; currentIteration++) {
    iteration = currentIteration;

    const std::vector<double> previousGlobalBest = swarm.globalBestPosition;

    generateNewPopulation(swarm, fitness, parameters);
    updateGlobalBest(swarm, parameters);
    // Kryterium Cauchy'ego: norma roznicy globalnego bestu miedzy iteracjami.
    lastCauchyChange = calculateCauchyChange(swarm.globalBestPosition, previousGlobalBest, parameters.dimension);

    if (lastCauchyChange < parameters.tolerance) {
      consecutiveSmallChanges++;
      if (consecutiveSmallChanges >= parameters.convergenceWindow) {
        break;
      }
    } else {
      consecutiveSmallChanges = 0;
    }
  }

  return Result{swarm.globalBestPosition, swarm.globalBestFitness, iteration, lastCauchyChange};
}