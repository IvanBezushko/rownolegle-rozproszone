#include "functions.h"

#include <cstddef>

double woods(const std::vector<double> &position) {
  (void)position;
  double sum = 0.0;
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