#!/bin/bash
# Parse/compile-check every GDScript file. Exit 1 on any error.
cd "$(dirname "$0")/.."
fail=0
for f in $(find src tools tests -name '*.gd' | sort); do
  out=$(godot --headless --path . --check-only --script "res://$f" 2>&1 | grep -E "SCRIPT ERROR|Parse Error|Compile Error|at: " | grep -v "^$")
  if echo "$out" | grep -q "ERROR"; then
    echo "== $f"; echo "$out" | head -12; fail=1
  fi
done
exit $fail
