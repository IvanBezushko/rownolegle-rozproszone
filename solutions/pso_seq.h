#ifndef PSO_SEQ_H
#define PSO_SEQ_H

#include "pso_types.h"
#include <cstdint>

Result seq(TestFunction f, int n, int swarm_size,
           double w, double c1, double c2,
           double eps, int K, long long T_max,
           std::uint64_t seed);

#endif
