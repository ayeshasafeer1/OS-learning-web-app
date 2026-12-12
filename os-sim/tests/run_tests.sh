#!/bin/bash
# For each tests/NAME.in, run the engine with the args in NAME.args and compare to NAME.out
pass=0; fail=0
for in in tests/*.in; do
  name="${in%.in}"
  args=$(cat "$name.args")
  actual=$(./bin/os_sim $args < "$in")
  if [ "$actual" == "$(cat "$name.out")" ]; then
    echo "PASS $name"; pass=$((pass+1))
  else
    echo "FAIL $name"; fail=$((fail+1))
  fi
done
echo "$pass passed, $fail failed"
[ $fail -eq 0 ]
