#include "functions.h"

double powell(const std::vector<double> &position) {
  (void)position;
  double sum = 0.0;
  return sum;
}

std::vector<double> powellInitialPosition(int dimension) {
  const double pattern[] = {3.0, -1.0, 0.0, 1.0};
  std::vector<double> initialPosition(dimension);
  for (int i = 0; i < dimension; i++) {
    initialPosition[i] = pattern[i % 4];
  }
  return initialPosition;
}
