#!/usr/bin/env bash
# Host-side unit tests for the ESPHome safety controller (esphome/tree_watering.h).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
g++ -std=c++17 -Wall -Wextra -o build/controller_test controller_test.cpp
./build/controller_test

python3 voice_test.py
