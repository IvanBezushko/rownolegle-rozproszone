#include "pso_seq.h"

#include <cmath>
#include <random>
#include <vector>

struct Swarm {
    std::vector<std::vector<double>> positions;
    std::vector<std::vector<double>> velocities;
    std::vector<std::vector<double>> personalBestPositions;
    std::vector<double> personalBestFitness;
    std::vector<double> globalBestPosition;
    double globalBestFitness;
};

static int findBestIndex(const std::vector<double>& fitnessValues) {
    int bestIndex = 0;
    for (int i = 1; i < static_cast<int>(fitnessValues.size()); i++) {
        if (fitnessValues[i] < fitnessValues[bestIndex]) {
            bestIndex = i;
        }
    }
    return bestIndex;
}

static Swarm initializePopulation(TestFunction fitness,
                                  const PsoParameters& parameters,
                                  std::mt19937_64& rng) {
    Swarm swarm;

    swarm.positions.assign(parameters.swarmSize,
                           std::vector<double>(parameters.dimension));
    swarm.velocities.assign(parameters.swarmSize,
                            std::vector<double>(parameters.dimension, 0.0));
    swarm.personalBestPositions.assign(
        parameters.swarmSize, std::vector<double>(parameters.dimension));
    swarm.personalBestFitness.resize(parameters.swarmSize);

    std::uniform_real_distribution<double> initialPositionDistribution(
        parameters.initialPositionMin, parameters.initialPositionMax);

    for (int i = 0; i < parameters.swarmSize; i++) {
        for (int j = 0; j < parameters.dimension; j++) {
            swarm.positions[i][j] = initialPositionDistribution(rng);
        }

        swarm.personalBestPositions[i] = swarm.positions[i];
        swarm.personalBestFitness[i] = fitness(swarm.positions[i]);
    }

    const int bestIndex = findBestIndex(swarm.personalBestFitness);
    swarm.globalBestPosition = swarm.personalBestPositions[bestIndex];
    swarm.globalBestFitness = swarm.personalBestFitness[bestIndex];

    return swarm;
}

static void generateNewPopulation(Swarm& swarm,
                                  TestFunction fitness,
                                  const PsoParameters& parameters,
                                  std::mt19937_64& rng) {
    std::uniform_real_distribution<double> randomDistribution(0.0, 1.0);

    for (int i = 0; i < parameters.swarmSize; i++) {
        const double randomCognitive = randomDistribution(rng);
        const double randomSocial = randomDistribution(rng);

        for (int j = 0; j < parameters.dimension; j++) {
            double& velocity = swarm.velocities[i][j];
            const double position = swarm.positions[i][j];
            const double personalBest = swarm.personalBestPositions[i][j];
            const double globalBest = swarm.globalBestPosition[j];

            velocity = parameters.inertiaWeight * velocity
                     + parameters.cognitiveWeight * randomCognitive
                           * (personalBest - position)
                     + parameters.socialWeight * randomSocial
                           * (globalBest - position);

            swarm.positions[i][j] = position + velocity;
        }

        const double newFitness = fitness(swarm.positions[i]);
        if (newFitness < swarm.personalBestFitness[i]) {
            swarm.personalBestPositions[i] = swarm.positions[i];
            swarm.personalBestFitness[i] = newFitness;
        }
    }
}

static void updateGlobalBest(Swarm& swarm) {
    const int bestIndex = findBestIndex(swarm.personalBestFitness);

    if (swarm.personalBestFitness[bestIndex] < swarm.globalBestFitness) {
        swarm.globalBestFitness = swarm.personalBestFitness[bestIndex];
        swarm.globalBestPosition = swarm.personalBestPositions[bestIndex];
    }
}

static double calculatePositionChange(const std::vector<double>& first,
                                      const std::vector<double>& second) {
    double sum = 0.0;
    for (int j = 0; j < static_cast<int>(first.size()); j++) {
        const double difference = first[j] - second[j];
        sum += difference * difference;
    }
    return std::sqrt(sum);
}

Result seq(TestFunction fitness, const PsoParameters& parameters) {
    std::mt19937_64 rng(parameters.seed);
    Swarm swarm = initializePopulation(fitness, parameters, rng);

    int consecutiveSmallChanges = 0;
    long long iteration = 0;
    double lastChange = 0.0;

    for (long long currentIteration = 1;
         currentIteration <= parameters.maxIterations;
         currentIteration++) {
        iteration = currentIteration;

        const std::vector<double> previousGlobalBest =
            swarm.globalBestPosition;

        generateNewPopulation(swarm, fitness, parameters, rng);
        updateGlobalBest(swarm);
        lastChange = calculatePositionChange(swarm.globalBestPosition,
                                              previousGlobalBest);

        if (lastChange < parameters.tolerance) {
            consecutiveSmallChanges++;
            if (consecutiveSmallChanges >= parameters.convergenceWindow) {
                break;
            }
        } else {
            consecutiveSmallChanges = 0;
        }
    }

    return Result{swarm.globalBestPosition,
                  swarm.globalBestFitness,
                  iteration,
                  lastChange};
}
