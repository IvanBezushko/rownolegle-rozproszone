#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>

#include "helpers/functions.h"
#include "solutions/pso_seq.h"

int main(int argc, char* argv[]) {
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
        defaultInitialPositionMax
    };

    if (argc > 1) {
        parameters.dimension =
            static_cast<int>(std::strtol(argv[1], nullptr, 10));
    }
    if (argc > 2) {
        parameters.maxIterations = std::strtoll(argv[2], nullptr, 10);
    }
    if (argc > 3) {
        parameters.seed = std::strtoull(argv[3], nullptr, 10);
    }
    if (argc > 4) {
        parameters.swarmSize =
            static_cast<int>(std::strtol(argv[4], nullptr, 10));
    }
    if (argc > 5) {
        parameters.inertiaWeight = std::strtod(argv[5], nullptr);
    }
    if (argc > 6) {
        parameters.cognitiveWeight = std::strtod(argv[6], nullptr);
    }
    if (argc > 7) {
        parameters.socialWeight = std::strtod(argv[7], nullptr);
    }
    if (argc > 8) {
        parameters.tolerance = std::strtod(argv[8], nullptr);
    }
    if (argc > 9) {
        parameters.convergenceWindow =
            static_cast<int>(std::strtol(argv[9], nullptr, 10));
    }
    if (argc > 10) {
        parameters.initialPositionMin = std::strtod(argv[10], nullptr);
    }
    if (argc > 11) {
        parameters.initialPositionMax = std::strtod(argv[11], nullptr);
    }

    if (parameters.dimension <= 0 || parameters.dimension % 4 != 0) {
        std::cout << "dimension musi byc dodatnia wielokrotnoscia 4\n";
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
        std::cout << "initialPositionMin musi byc mniejsze od "
                     "initialPositionMax\n";
        return 1;
    }

    Result result = seq(woods, parameters);

    std::cout << "bestFitness = " << result.bestFitness << '\n';
    std::cout << "residual = " << std::sqrt(result.bestFitness) << '\n';
    return 0;
}
