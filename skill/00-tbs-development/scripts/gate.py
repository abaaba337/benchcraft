#!/usr/bin/env python3
"""Check a gate record: gates are closed in order, each with a date, a name and evidence.

Usage: gate.py <gates.md>
Exit status: 0 if the record is consistent, 1 if it breaks a rule, 2 if it cannot be read.
"""
import re
import sys
from pathlib import Path

GATES = 10
STATUSES = {"open", "passed"}


def read_gates(text):
    """Return {number: [name, status, date, closed by, evidence]} from the table rows."""
    gates = {}
    for line in text.splitlines():
        # A pipe inside a cell is written \| in Markdown
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if len(cells) == 6 and cells[0].isdigit():
            number = int(cells[0])
            if number in gates:
                raise ValueError(f"gate {number} appears twice")
            gates[number] = cells[1:]
    if sorted(gates) != list(range(1, GATES + 1)):
        raise ValueError(f"expected gates 1 to {GATES}, found {sorted(gates)}")
    return gates


def main():
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        gates = read_gates(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"cannot read the gate record: {error}", file=sys.stderr)
        return 2

    problems = []
    first_open = None
    for number in range(1, GATES + 1):
        name, status, date, closed_by, evidence = gates[number]
        if status not in STATUSES:
            problems.append(f"gate {number} ({name}): unknown status '{status}'")
        elif status == "open":
            first_open = first_open or number
        else:
            if first_open:
                problems.append(f"gate {number} ({name}): passed while gate {first_open} is open")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
                problems.append(f"gate {number} ({name}): no valid date")
            if not closed_by:
                problems.append(f"gate {number} ({name}): 'Closed by' is empty")
            if not evidence:
                problems.append(f"gate {number} ({name}): no evidence")

    for problem in problems:
        print(f"FAIL {problem}")
    if first_open:
        print(f"Open gate: {first_open} ({gates[first_open][0]})")
    elif not problems:
        print(f"All {GATES} gates passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
