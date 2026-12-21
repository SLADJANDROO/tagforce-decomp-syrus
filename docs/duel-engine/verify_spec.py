"""Check document structure and traceability. Run with Python 3.11+."""
from pathlib import Path
import csv
import re
import json
import tomllib

root = Path(__file__).resolve().parent
spec = (root / "TF1-Duel-Engine-Specification.md").read_text(encoding="utf-8")
def require(value, message):
    if not value:
        raise ValueError(message)

def rows(pattern):
    return [[v.strip() for v in line.strip("|").split("|")]
            for line in spec.splitlines() if re.match(r"^\| " + pattern + r" \|", line)]

tests = rows(r"T\d+")
requirements = rows(r"DE-\d+")
tasks = rows(r"W\d+")
for table, prefix, count in [(tests,"T",26),(requirements,"DE-",16),(tasks,"W",14)]:
    require([r[0] for r in table] == [f"{prefix}{i:02}" for i in range(1,count+1)],prefix)
ids = {r[0] for r in tests}
for table in (requirements,tasks):
    refs = set()
    for row in table:
        linked = set(re.findall(r"T\d+",row[-1]))
        require(linked and linked <= ids,row[0])
        refs.update(linked)
    require(refs == ids, f"Uncovered tests: {ids-refs}")
seen = set()
with (root/"BACKLOG.csv").open(encoding="utf-8",newline="") as stream:
    ledger = list(csv.DictReader(stream))
require(len(ledger)==len(tasks),"Ledger size mismatch")
for row, item in zip(tasks,ledger):
    deps = row[1].replace("—","")
    require(set(deps.split()) <= seen, row[0]+" dependency order")
    require([item[k] for k in ("id","requires","scope","acceptance","tests")] ==
            [row[0],deps,*row[2:]],row[0]+" ledger mismatch")
    seen.add(row[0])
require(spec.count("```")%2==0,"Unbalanced fences")
for language, body in re.findall(r"```(\w+)\n(.*?)```",spec,re.S):
    if language=="toml":
        tomllib.loads(body)
    if language=="json":
        json.loads(body)
print("16 requirements, 26 tests, 14 work items. Traceability, dependency order, TOML and JSON passed.")
