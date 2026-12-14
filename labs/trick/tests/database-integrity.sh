#!/usr/bin/env bash
set -euo pipefail
container="${1:?target container is required}"
db_args=(--protocol=socket --socket=/run/mysqld/mysqld.sock -uroot)

assert_count() {
  local query="$1" expected="$2" label="$3" actual
  actual="$(docker exec "$container" mariadb "${db_args[@]}" -Nse "$query")"
  if [ "$actual" != "$expected" ]; then
    echo "Trick database invariant failed: $label expected $expected, got $actual" >&2
    exit 1
  fi
}

assert_count "SELECT COUNT(*) FROM payroll_db.challenge_flags" 1 "database Flag"
assert_count "SELECT COUNT(*) FROM payroll_db.users" 1 "payroll administrator"
assert_count "SELECT COUNT(*) FROM payroll_db.department" 3 "departments"
assert_count "SELECT COUNT(*) FROM payroll_db.position" 3 "positions"
assert_count "SELECT COUNT(*) FROM payroll_db.employee" 12 "employees"
assert_count "SELECT COUNT(*) FROM payroll_db.attendance" 12 "attendance records"
assert_count "SELECT COUNT(*) FROM payroll_db.payroll" 12 "payroll records"
assert_count "SELECT COUNT(*) FROM payroll_db.payroll_items" 12 "payroll line items"
assert_count "SELECT COUNT(*) FROM payroll_db.employee_allowances" 0 "unused employee allowance links"
assert_count "SELECT COUNT(*) FROM payroll_db.employee_deductions" 0 "unused employee deduction links"
echo "PASS: Trick MariaDB Flag, employee and payroll fixtures are complete; unused link tables remain empty."
