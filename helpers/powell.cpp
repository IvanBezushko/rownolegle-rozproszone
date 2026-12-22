#include "functions.h"

#include <array>
#include <cstddef>

double powell(const std::vector<double> &position) {
  constexpr std::size_t blockSize = 4;
  constexpr double firstTermCoefficient = 10.0;
  constexpr double secondTermScale = 5.0;
  constexpr double thirdTermCoefficient = 2.0;
  constexpr double fourthTermScale = 10.0;

  double sum = 0.0;
  const std::size_t iterations = position.size() / blockSize;
  for (std::size_t i = 0; i < iterations; i++) {
    const std::size_t base = i * blockSize;
    const double x1 = position.at(base);
    const double x2 = position.at(base + 1);
    const double x3 = position.at(base + 2);
    const double x4 = position.at(base + 3);

    const double firstTerm = x1 + (firstTermCoefficient * x2);
    const double secondTerm = x3 - x4;
    const double thirdTerm = x2 - (thirdTermCoefficient * x3);
    const double fourthTerm = x1 - x4;

    const double thirdTermSq = thirdTerm * thirdTerm;
    const double fourthTermSq = fourthTerm * fourthTerm;

    sum += (firstTerm * firstTerm) + (secondTermScale * secondTerm * secondTerm) + (thirdTermSq * thirdTermSq) +
           (fourthTermScale * fourthTermSq * fourthTermSq);
  }
  return sum;
}

std::vector<double> powellInitialPosition(const int dimension) {
  constexpr int patternSize = 4;
  constexpr std::array<double, patternSize> pattern{3.0, -1.0, 0.0, 1.0};

  std::vector<double> initialPosition(dimension);
  for (int i = 0; i < dimension; i++) {
    initialPosition.at(i) = pattern.at(i % patternSize);
  }
  return initialPosition;
}