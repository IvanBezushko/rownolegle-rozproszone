CXX = g++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra

TARGET = pso_seq
SRCS = main.cpp \
       solutions/pso_seq.cpp \
       helpers/rng.cpp \
       helpers/woods.cpp \
       helpers/powell.cpp

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(SRCS)
	$(CXX) $(CXXFLAGS) $(SRCS) -o $(TARGET)

clean:
	rm -f $(TARGET)
