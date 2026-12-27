// SPDX-FileCopyrightText: 2026 dirkjink
//
// SPDX-License-Identifier: BSD-3-Clause

#include <libstacktrail/stacktrail.h>
#include <stdio.h>

int main(void) {
  struct stacktrail_state *state =
      stacktrail_create_state(NULL, 0, NULL, NULL);
  stacktrail_print(state, 0, stdout);
  return 0;
}
