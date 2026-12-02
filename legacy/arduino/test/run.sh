#!/usr/bin/env bash
# Host-side simulation tests for the watering firmware (mocked Arduino API).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
sed '/#include <avr/d' ../auto-water-system/auto-water-system.ino > build/sketch.cpp
g++ -std=c++17 -Wall -Wno-unused -o build/sim_test sim_test.cpp
./build/sim_test
