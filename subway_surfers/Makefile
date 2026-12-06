CXX := clang++
CXXFLAGS := -O3 -std=c++20 -shared -fPIC -ffast-math
PYTHON := /Users/ramrupsatpati/Desktop/Python/venv/bin/python

UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Darwin)
    LIB_EXT := .dylib
else
    LIB_EXT := .so
endif

TARGET := cpp_core/libsurfer_engine$(LIB_EXT)

.PHONY: all run clean

all: $(TARGET)

$(TARGET): cpp_core/surfer_engine.cpp cpp_core/surfer_engine.hpp
	$(CXX) $(CXXFLAGS) cpp_core/surfer_engine.cpp -o $(TARGET)

run: $(TARGET)
	$(PYTHON) main.py

clean:
	rm -f cpp_core/libsurfer_engine.*
