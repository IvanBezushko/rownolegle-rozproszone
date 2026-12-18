#ifndef PSO_RNG_H
#define PSO_RNG_H

#include <cstdint>

// Wlasny generator liczb pseudolosowych.
// Kazda czastka ma wlasny stan, dzieki czemu wyniki nie zaleza od kolejnosci watkow.
std::uint64_t splitmix64(std::uint64_t& state);
double uniform01(std::uint64_t& state);

#endif
