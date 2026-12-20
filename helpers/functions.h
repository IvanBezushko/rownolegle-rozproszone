#ifndef PSO_FUNCTIONS_H
#define PSO_FUNCTIONS_H

#include <vector>

double woods(const std::vector<double> &position);
double powell(const std::vector<double> &position);

std::vector<double> woodsInitialPosition(int dimension);
std::vector<double> powellInitialPosition(int dimension);

#endif
