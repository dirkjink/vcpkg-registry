# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause

# A program that uses both ports, see .github/scripts/test-ports.sh.
cmake_minimum_required(VERSION 3.28)
project(test-ports LANGUAGES C CXX)

find_package(libstacktrail 1.0 CONFIG REQUIRED)
find_package(libstacktrail-cpp 0.1 CONFIG REQUIRED)

add_executable(use-c use.c)
target_link_libraries(use-c PRIVATE stacktrail::stacktrail)

add_executable(use-cpp use.cpp)
target_compile_features(use-cpp PRIVATE cxx_std_17)
target_link_libraries(use-cpp PRIVATE stacktrail::stacktrail-cpp)
