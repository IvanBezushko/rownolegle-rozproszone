#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>

#include "helpers/functions.h"
#include "solutions/pso_types.h"
#include <cstdlib>

Result runThreadedPso(FitnessFunction fitness, InitialPositionFunction initialPosition, const PsoParameters &parameters, int threads);

namespace {
constexpr std::size_t argDimension = 1;
constexpr std::size_t argMaxIterations = 2;
constexpr std::size_t argSeed = 3;
constexpr std::size_t argSwarmSize = 4;
constexpr std::size_t argInertiaWeight = 5;
constexpr std::size_t argCognitiveWeight = 6;
constexpr std::size_t argSocialWeight = 7;
constexpr std::size_t argTolerance = 8;
constexpr std::size_t argConvergenceWindow = 9;
constexpr std::size_t argInitialPositionMin = 10;
constexpr std::size_t argInitialPositionMax = 11;
constexpr std::size_t argSelectedFunction = 12;
constexpr std::size_t argMaxVelocity = 13;

enum class TestFunction : std::uint8_t {
  Woods,
  Powell,
};
} // namespace

int main(int argc, char *argv[]) {
  constexpr int defaultDimension = 4;
  constexpr int defaultSwarmSize = 20;
  constexpr long long defaultMaxIterations = 10000;
  constexpr std::uint64_t defaultSeed = 42;
  constexpr double defaultInertiaWeight = 0.5;
  constexpr double defaultCognitiveWeight = 2.0;
  constexpr double defaultSocialWeight = 2.0;
  constexpr double defaultTolerance = 1e-8;
  constexpr int defaultConvergenceWindow = 50;
  constexpr double defaultInitialPositionMin = -0.5;
  constexpr double defaultInitialPositionMax = 0.5;
  constexpr double defaultMaxVelocity = 0.1;
  const std::string defaultSelectedFunction = "woods";

  PsoParameters parameters{
      defaultDimension,
      defaultSwarmSize,
      defaultMaxIterations,
      defaultSeed,
      defaultInertiaWeight,
      defaultCognitiveWeight,
      defaultSocialWeight,
      defaultTolerance,
      defaultConvergenceWindow,
      defaultInitialPositionMin,
      defaultInitialPositionMax,
      defaultMaxVelocity,
  };

  std::string selectedFunctionName = defaultSelectedFunction;

  const std::vector<std::string> args(argv, argv + argc);

  if (args.size() > argDimension) {
    parameters.dimension = std::stoi(args.at(argDimension));
  }
  if (args.size() > argMaxIterations) {
    parameters.maxIterations = std::stoll(args.at(argMaxIterations));
  }
  if (args.size() > argSeed) {
    parameters.seed = std::stoull(args.at(argSeed));
  }
  if (args.size() > argSwarmSize) {
    parameters.swarmSize = std::stoi(args.at(argSwarmSize));
  }
  if (args.size() > argInertiaWeight) {
    parameters.inertiaWeight = std::stod(args.at(argInertiaWeight));
  }
  if (args.size() > argCognitiveWeight) {
    parameters.cognitiveWeight = std::stod(args.at(argCognitiveWeight));
  }
  if (args.size() > argSocialWeight) {
    parameters.socialWeight = std::stod(args.at(argSocialWeight));
  }
  if (args.size() > argTolerance) {
    parameters.tolerance = std::stod(args.at(argTolerance));
  }
  if (args.size() > argConvergenceWindow) {
    parameters.convergenceWindow = std::stoi(args.at(argConvergenceWindow));
  }
  if (args.size() > argInitialPositionMin) {
    parameters.initialPositionMin = std::stod(args.at(argInitialPositionMin));
  }
  if (args.size() > argInitialPositionMax) {
    parameters.initialPositionMax = std::stod(args.at(argInitialPositionMax));
  }
  if (args.size() > argSelectedFunction) {
    selectedFunctionName = args.at(argSelectedFunction);
  }
  if (args.size() > argMaxVelocity) {
    parameters.maxVelocity = std::stod(args.at(argMaxVelocity));
  }

  TestFunction selectedFunction = TestFunction::Woods;
  if (selectedFunctionName == "woods") {
    selectedFunction = TestFunction::Woods;
  } else if (selectedFunctionName == "powell") {
    selectedFunction = TestFunction::Powell;
  } else {
    std::cout << "Nieznana funkcja testowa: " << selectedFunctionName << ". Dozwolone wartosci: woods, powell\n";
    return 1;
  }

  if (parameters.swarmSize <= 0) {
    std::cout << "swarmSize musi byc > 0\n";
    return 1;
  }
  if (parameters.maxIterations <= 0) {
    std::cout << "maxIterations musi byc > 0\n";
    return 1;
  }
  if (parameters.tolerance < 0.0) {
    std::cout << "tolerance nie moze byc ujemna\n";
    return 1;
  }
  if (parameters.convergenceWindow <= 0) {
    std::cout << "convergenceWindow musi byc > 0\n";
    return 1;
  }
  if (parameters.initialPositionMin >= parameters.initialPositionMax) {
    std::cout << "initialPositionMin musi byc mniejsze od initialPositionMax\n";
    return 1;
  }
  if (parameters.maxVelocity <= 0.0) {
    std::cout << "maxVelocity musi byc > 0\n";
    return 1;
  }

  FitnessFunction fitness = nullptr;
  InitialPositionFunction initialPosition = nullptr;

  switch (selectedFunction) {
  case TestFunction::Woods:
    if (parameters.dimension <= 0 || parameters.dimension % 4 != 0) {
      std::cout << "Dla funkcji woods dimension musi byc dodatnia wielokrotnoscia 4\n";
      return 1;
    }
    fitness = woods;
    initialPosition = woodsInitialPosition;
    break;
  case TestFunction::Powell:
    if (parameters.dimension <= 0 || parameters.dimension % 4 != 0) {
      std::cout << "Dla funkcji powell dimension musi byc dodatnia wielokrotnoscia 4\n";
      return 1;
    }
    fitness = powell;
    initialPosition = powellInitialPosition;
    break;
  }

  const char *env = std::getenv("OMP_NUM_THREADS");
  const int threads = env != nullptr ? std::atoi(env) : 1;
  if (threads < 1 || threads > parameters.swarmSize) {
    std::cout << "zla liczba watkow\n";
    return 1;
  }
  const auto start = std::chrono::steady_clock::now();
  Result result = runThreadedPso(fitness, initialPosition, parameters, threads);
  const std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - start;

  std::cout << "bestFitness = " << result.bestFitness << '\n';
  std::cout << "residual = " << std::sqrt(result.bestFitness) << '\n';
  std::cout << "iterations = " << result.iterations << '\n';
  std::cout << "time = " << elapsed.count() << '\n';
  return 0;
}