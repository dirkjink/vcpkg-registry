# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: BSD-3-Clause

cmake_minimum_required(VERSION 3.28)
project(app LANGUAGES C)

find_package(libstacktrail 1.0 CONFIG REQUIRED)

add_executable(app main.c)
target_link_libraries(app PRIVATE stacktrail::stacktrail)
