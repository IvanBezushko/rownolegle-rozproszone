#ifndef PSO_SEQ_H
#define PSO_SEQ_H

#include "pso_types.h"

Result runSequentialPso(FitnessFunction fitness,
                        InitialPositionFunction initialPosition,
                        const PsoParameters &parameters);

#endif
