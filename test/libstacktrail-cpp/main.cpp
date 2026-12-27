// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: BSD-3-Clause

#include <iostream>
#include <libstacktrail-cpp/stacktrace.hpp>

int main() { std::cout << stacktrail::stacktrace::current(); }
