#include "pso_seq.h"
#include "../helpers/rng.h"

#include <algorithm>
#include <cmath>
#include <cstddef>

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

    double* x = new double[total];
    double* v = new double[total];
    double* p = new double[total];
    double* f_best = new double[swarm_size];
    double* g = new double[n];
    double* g_old = new double[n];
    std::uint64_t* rng_state = new std::uint64_t[swarm_size];

    // Kazda czastka dostaje osobny poczatkowy stan generatora.
    for (int i = 0; i < swarm_size; i++) {
        rng_state[i] =
            seed ^ (static_cast<std::uint64_t>(i + 1) * 0x9e3779b97f4a7c15ULL);
    }

    for (int i = 0; i < swarm_size; i++) {
        // Wskazniki do wiersza czastek.
        double* xi = x + static_cast<std::size_t>(i) * n;
        double* vi = v + static_cast<std::size_t>(i) * n;
        double* pi = p + static_cast<std::size_t>(i) * n;

        for (int j = 0; j < n; j++) {
            xi[j] = uniform01(rng_state[i]) - 0.5;
        }

        std::fill_n(vi, n, 0.0);

        double f_i = f(xi, n);
        std::copy_n(xi, n, pi);
        f_best[i] = f_i;
    }

    int best_idx = argmin_index(f_best, swarm_size);
    double f_g = f_best[best_idx];
    double* best_row = p + static_cast<std::size_t>(best_idx) * n;
    for (int j = 0; j < n; j++) {
        g[j] = best_row[j];
    }

    int small_steps_count = 0;
    long long t = 0;
    double d_t = 0.0;

    for (long long iter = 1; iter <= T_max; iter++) {
        t = iter;

        // Zapamietujemy g z poczatku iteracji.
        std::copy_n(g, n, g_old);

        // Aktualizacja i ocena czastek.
        for (int i = 0; i < swarm_size; i++) {
            double* xi = x + static_cast<std::size_t>(i) * n;
            double* vi = v + static_cast<std::size_t>(i) * n;
            double* pi = p + static_cast<std::size_t>(i) * n;

            const double r1 = uniform01(rng_state[i]);
            const double r2 = uniform01(rng_state[i]);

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

        // Nowy globalny najlepszy.
        best_idx = argmin_index(f_best, swarm_size);
        const double f_cand = f_best[best_idx];

        // g zmienia sie tylko przy scislej poprawie.
        if (f_cand < f_g) {
            f_g = f_cand;
            const double* best_p = p + static_cast<std::size_t>(best_idx) * n;
            std::copy_n(best_p, n, g);
        }

        // Kryterium Cauchy'ego.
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

    Result result;
    result.g = g;
    result.f_g = f_g;
    result.t = t;
    result.d_t = d_t;

    delete[] x;
    delete[] v;
    delete[] p;
    delete[] f_best;
    delete[] g_old;
    delete[] rng_state;

    return result;
}
