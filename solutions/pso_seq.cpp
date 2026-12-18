#include "pso_seq.h"

#include <algorithm>
#include <cmath>
#include <cstddef>
#include <random>
#include <vector>

static int argmin_index(const double* values, int count) {
    int best = 0;
    for (int i = 1; i < count; i++) {
        if (values[i] < values[best]) {
            best = i;
        }
    }
    return best;
}

Result seq(TestFunction f, int n, int swarm_size,
           double w, double c1, double c2,
           double eps, int K, long long T_max,
           std::uint64_t seed) {

    const auto total = static_cast<std::size_t>(swarm_size) * n;

    std::vector<double> x(total);
    std::vector<double> v(total);
    std::vector<double> p(total);
    std::vector<double> f_best(swarm_size);
    std::vector<double> g(n);
    std::vector<double> g_old(n);

    std::mt19937_64 rng(seed);
    std::uniform_real_distribution<double> init_dist(-0.5, 0.5);
    std::uniform_real_distribution<double> unit_dist(0.0, 1.0);

    for (int i = 0; i < swarm_size; i++) {
        double* xi = x.data() + static_cast<std::size_t>(i) * n;
        double* vi = v.data() + static_cast<std::size_t>(i) * n;
        double* pi = p.data() + static_cast<std::size_t>(i) * n;

        for (int j = 0; j < n; j++) {
            xi[j] = init_dist(rng);
            vi[j] = 0.0;
        }

        const double f_i = f(xi, n);
        std::copy_n(xi, n, pi);
        f_best[i] = f_i;
    }

    int best_idx = argmin_index(f_best.data(), swarm_size);
    double f_g = f_best[best_idx];
    const double* best_row = p.data() + static_cast<std::size_t>(best_idx) * n;
    std::copy_n(best_row, n, g.data());

    int small_steps_count = 0;
    long long t = 0;
    double d_t = 0.0;

    for (long long iter = 1; iter <= T_max; iter++) {
        t = iter;

        std::copy_n(g.data(), n, g_old.data());

        for (int i = 0; i < swarm_size; i++) {
            double* xi = x.data() + static_cast<std::size_t>(i) * n;
            double* vi = v.data() + static_cast<std::size_t>(i) * n;
            double* pi = p.data() + static_cast<std::size_t>(i) * n;

            const double r1 = unit_dist(rng);
            const double r2 = unit_dist(rng);

            for (int j = 0; j < n; j++) {
                vi[j] = w * vi[j]
                      + c1 * r1 * (pi[j] - xi[j])
                      + c2 * r2 * (g_old[j] - xi[j]);

                xi[j] += vi[j];
            }

            const double f_i = f(xi, n);
            if (f_i < f_best[i]) {
                std::copy_n(xi, n, pi);
                f_best[i] = f_i;
            }
        }

        best_idx = argmin_index(f_best.data(), swarm_size);
        const double f_cand = f_best[best_idx];

        if (f_cand < f_g) {
            f_g = f_cand;
            const double* best_p =
                p.data() + static_cast<std::size_t>(best_idx) * n;
            std::copy_n(best_p, n, g.data());
        }

        double sum_sq = 0.0;
        for (int j = 0; j < n; j++) {
            const double diff = g[j] - g_old[j];
            sum_sq += diff * diff;
        }
        d_t = std::sqrt(sum_sq);

        if (d_t < eps) {
            if (++small_steps_count >= K) break;
        } else {
            small_steps_count = 0;
        }
    }

    double* result_g = new double[n];
    std::copy_n(g.data(), n, result_g);
    return Result{result_g, f_g, t, d_t};
}
