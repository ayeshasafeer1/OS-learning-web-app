CXX      = g++
CXXFLAGS = -std=c++17 -Wall -Wextra -Iinclude
SRC      = $(wildcard src/*.cpp)
TARGET   = bin/os_sim

all: $(TARGET)

$(TARGET): $(SRC) $(wildcard include/*.h)
	@mkdir -p bin
	$(CXX) $(CXXFLAGS) $(SRC) -o $(TARGET)

test: all
	@bash tests/run_tests.sh

clean:
	rm -rf bin

.PHONY: all test clean
