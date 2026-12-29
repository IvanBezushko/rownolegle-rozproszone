#include "pcg_random.hpp"
#include "pso_seq.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <limits>
#include <pthread.h>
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

static void generateNewPopulation(Swarm &swarm, FitnessFunction fitness, const PsoParameters &parameters, int first, int last) {
  std::uniform_real_distribution<double> randomDistribution(0.0, 1.0);
  const double maxVelocity = parameters.maxVelocity;
  const int dimension = parameters.dimension;

  const auto &globalBest = swarm.globalBestPosition;

  for (int i = first; i < last; ++i) {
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

// Watki: kazdy liczy staly, ciagly zakres czastek. gbest i kryterium liczy watek glowny miedzy barierami.
struct Shared {
  Swarm *swarm;
  FitnessFunction fitness;
  const PsoParameters *parameters;
  pthread_barrier_t start;
  pthread_barrier_t done;
  bool stop;
  int threads;
};

struct WorkerArg {
  Shared *shared;
  int id;
};

static void computeRange(Shared &shared, int id) {
  const long long size = shared.parameters->swarmSize;
  generateNewPopulation(*shared.swarm,
                        shared.fitness,
                        *shared.parameters,
                        static_cast<int>(size * id / shared.threads),
                        static_cast<int>(size * (id + 1) / shared.threads));
}

static void *worker(void *raw) {
  WorkerArg *arg = static_cast<WorkerArg *>(raw);
  Shared &shared = *arg->shared;
  while (true) {
    pthread_barrier_wait(&shared.start);
    if (shared.stop) {
      break;
    }
    computeRange(shared, arg->id);
    pthread_barrier_wait(&shared.done);
  }
  return nullptr;
}

Result runThreadedPso(FitnessFunction fitness, InitialPositionFunction initialPosition, const PsoParameters &parameters, int threads) {
  Swarm swarm = initializePopulation(fitness, initialPosition, parameters);

  Shared shared{};
  shared.swarm = &swarm;
  shared.fitness = fitness;
  shared.parameters = &parameters;
  shared.stop = false;
  shared.threads = threads;
  pthread_barrier_init(&shared.start, nullptr, threads);
  pthread_barrier_init(&shared.done, nullptr, threads);

  std::vector<pthread_t> handles(threads);
  std::vector<WorkerArg> args(threads);
  for (int t = 1; t < threads; t++) {
    args[t] = WorkerArg{&shared, t};
    if (pthread_create(&handles[t], nullptr, worker, &args[t]) != 0) {
      std::abort();
    }
  }

  int consecutiveSmallChanges = 0;
  long long iteration = 0;
  double lastCauchyChange = 0.0;

  for (long long currentIteration = 1; currentIteration <= parameters.maxIterations; currentIteration++) {
    iteration = currentIteration;
    const std::vector<double> previousGlobalBest = swarm.globalBestPosition;

    pthread_barrier_wait(&shared.start);
    computeRange(shared, 0);
    pthread_barrier_wait(&shared.done);

    updateGlobalBest(swarm, parameters);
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

  shared.stop = true;
  pthread_barrier_wait(&shared.start);
  for (int t = 1; t < threads; t++) {
    pthread_join(handles[t], nullptr);
  }
  pthread_barrier_destroy(&shared.start);
  pthread_barrier_destroy(&shared.done);

  return Result{swarm.globalBestPosition, swarm.globalBestFitness, iteration, lastCauchyChange};
}
