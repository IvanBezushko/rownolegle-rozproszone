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

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(SRCS) $(HEADERS)
	$(CXX) $(CXXFLAGS) $(SRCS) -o $(TARGET)

clean:
	rm -f $(TARGET)
