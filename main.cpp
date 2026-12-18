#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>

#include "helpers/functions.h"
#include "solutions/pso_seq.h"

int main(int argc, char* argv[]) {
    const double w = 0.5;
    const double c1 = 2.0;
    const double c2 = 2.0;
    const double eps = 1e-8;
    const int K = 50;
    const int swarm_size = 20;

    int n = 4;
    long long T_max = 10000;
    std::uint64_t seed = 42;

    if (argc > 1) n = static_cast<int>(std::strtol(argv[1], nullptr, 10));
    if (argc > 2) T_max = std::strtoll(argv[2], nullptr, 10);
    if (argc > 3) seed = std::strtoull(argv[3], nullptr, 10);

    if (n <= 0 || n % 4 != 0) {
        std::cout << "n musi byc dodatnia wielokrotnoscia 4\n";
        return 1;
    }
    if (T_max <= 0) {
        std::cout << "T_max musi byc > 0\n";
        return 1;
    }

    Result r = seq(woods, n, swarm_size,
                   w, c1, c2, eps, K, T_max, seed);

    std::cout << "f_g = " << r.f_g << '\n';
    std::cout << "residual = " << std::sqrt(r.f_g) << '\n';
    delete[] r.g;
    return 0;
}
