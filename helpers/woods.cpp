#include "functions.h"

double woods(const std::vector<double> &position) {
  (void)position;
  double sum = 0.0;
  return sum;
}

std::vector<double> woodsInitialPosition(int dimension) {
  std::vector<double> initialPosition(dimension);
  for (int i = 0; i < dimension; i++) {
    initialPosition[i] = (i % 2 == 0) ? -3.0 : -1.0;
  }
  return initialPosition;
}
