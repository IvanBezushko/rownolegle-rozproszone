#include "functions.h"

#include <cstddef>

double woods(const std::vector<double> &position) {
  double sum = 0.0;
  for (std::size_t i = 0; i + 3 < position.size(); i += 4) {
    const double a = position[i], b = position[i + 1], c = position[i + 2], d = position[i + 3];
    sum += 100 * (b - a * a) * (b - a * a) + (1 - a) * (1 - a) + 90 * (d - c * c) * (d - c * c) + (1 - c) * (1 - c) +
           10 * (b + d - 2) * (b + d - 2) + 0.1 * (b - d) * (b - d);
  }
  return sum;
}

std::vector<double> woodsInitialPosition(const int dimension) {
  constexpr double evenInitialValue = -3.0;
  constexpr double oddInitialValue = -1.0;

  std::vector<double> initialPosition(dimension);
  for (int i = 0; i < dimension; i++) {
    initialPosition.at(i) = (i % 2 == 0) ? evenInitialValue : oddInitialValue;
  }
  return initialPosition;
}