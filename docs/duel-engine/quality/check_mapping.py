"""Reconcile a reviewed inventory and test mapping against a CI results CSV."""
import argparse
import csv
from pathlib import Path


def rows(path, fields):
    """Reject missing headers, empty reports and blank required values."""
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != fields.split():
            raise ValueError(f"{path}: expected columns {fields}")
        data = list(reader)
    if not data:
        raise ValueError(f"{path}: empty report")
    for number, row in enumerate(data, 2):
        if None in row or not all(v and v.strip() for v in row.values()):
            raise ValueError(f"{path}:{number}: invalid row")
    return data


def check(inventory, mapping, results, revision):
    """Require every mapped test to pass on the identified revision."""
    functions = rows(inventory, "function configuration")
    expected = {(r["function"], r["configuration"]) for r in functions}
    if len(expected) != len(functions):
        raise ValueError("Duplicate function in inventory")
    runs = {}
    for row in rows(results, "configuration test revision status evidence"):
        key = row["configuration"], row["test"]
        if key in runs or row["revision"] != revision:
            raise ValueError(f"Duplicate or stale run: {key}")
        if row["status"] != "PASS":
            raise ValueError(f"Non-passing run: {key}")
        runs[key] = row
    seen = set()
    links = set()
    for row in rows(mapping, "function configuration test contract counterexample"):
        fn = row["function"], row["configuration"]
        test = row["configuration"], row["test"]
        if test not in runs or (fn, test) in links:
            raise ValueError(f"Missing run or duplicate mapping: {fn}, {test}")
        seen.add(fn)
        links.add((fn, test))
    if seen != expected:
        raise ValueError(f"Inventory mismatch: {sorted(seen ^ expected)}")
    return len(expected), len(links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inventory", "mapping", "results", "revision"):
        parser.add_argument(name)
    args = parser.parse_args()
    try:
        print("Verified functions and links:", check(**vars(args)))
    except ValueError as error:
        parser.error(str(error))
