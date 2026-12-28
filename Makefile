CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra -isystem helpers/pcg

TARGET = pso_main
SRCS = main.cpp \
       solutions/pso_seq.cpp \
       helpers/woods.cpp \
       helpers/powell.cpp

HEADERS = solutions/pso_seq.h \
          solutions/pso_types.h \
          helpers/functions.h \
          helpers/pcg/pcg_random.hpp \
          helpers/pcg/pcg_extras.hpp \
          helpers/pcg/pcg_uint128.hpp

THREADS_SRCS = main_threads.cpp \
               solutions/pso_threads.cpp \
               helpers/woods.cpp \
               helpers/powell.cpp

.PHONY: all clean

all: $(TARGET) pso_threads

$(TARGET): $(SRCS) $(HEADERS)
	$(CXX) $(CXXFLAGS) $(SRCS) -o $(TARGET)

# liczba watkow: OMP_NUM_THREADS
pso_threads: $(THREADS_SRCS) $(HEADERS)
	$(CXX) $(CXXFLAGS) -pthread $(THREADS_SRCS) -o pso_threads

clean:
	rm -f $(TARGET) pso_threads
