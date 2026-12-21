"""Check the documentation package and execute the standalone C17 teaching fixture."""
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import tomllib

root = Path(__file__).resolve().parent
quality = root / "quality"
subprocess.run([sys.executable, "-B", "verify_spec.py"], cwd=root, check=True)
for path in root.rglob("*.md"):
    body = path.read_text(encoding="utf-8")
    if body.count("```") % 2:
        raise ValueError(f"Unclosed fence in {path}")
    for link in re.findall(r"\]\(([^)]+)\)", body):
        if not link.startswith("https://") and not (path.parent / link.split("#")[0]).exists():
            raise ValueError(f"Missing link in {path}: {link}")
    for language, sample in re.findall(r"```(\w+)\n(.*?)```", body, re.S):
        if language == "toml":
            tomllib.loads(sample)
        if language == "json":
            json.loads(sample)

for filename, prefix, count in [
    ("PRODUCT.md", "P", 10),
    ("INTEGRATION-AUDIT.md", "U", 10),
    ("CONTRACTS.md", "C", 21),
    ("MIGRATION-STRATEGY.md", "M", 7),
    ("DUEL-HOST-INTERFACE.md", "H", 6),
    ("DUEL-STATE-MODEL.md", "S", 7),
    ("LOGGING-AND-HOST.md", "L", 6),
    ("C-ENGINEERING-STANDARD.md", "QA-", 10),
]:
    data = (root / filename).read_text(encoding="utf-8")
    ids = re.findall(r"^\| " + prefix + r"(\d+) ", data, re.M)
    if list(map(int, ids)) != list(range(1, count + 1)):
        raise ValueError(f"Check IDs in {filename}")

spec = (root / "TF1-Duel-Engine-Specification.md").read_text(encoding="utf-8")
example = root / "examples" / "sky-dragon"
for name in ("card.toml", "effect-dragon-power.lua"):
    sample = (example / name).read_text(encoding="utf-8")
    if not sample.strip() or sample not in spec:
        raise ValueError(f"Example differs from specification: {name}")
card = tomllib.loads((example / "card.toml").read_text(encoding="utf-8"))
if card["id"] != "lab.sky-dragon" or card["atk"] != 1800:
    raise ValueError("Update the product acceptance fixture")
print("10 product journeys, 10 US sites, 21 contracts and both example files checked.")

subprocess.run([sys.executable, "-B", "-m", "unittest", "test_mapping"], cwd=quality, check=True)
with tempfile.TemporaryDirectory() as work:
    source = quality / "phase_example.c"
    revision = hashlib.sha256(source.read_bytes()).hexdigest()
    binary = Path(work) / "fixture"
    flags = "-std=c17 -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wstrict-prototypes -Werror"
    subprocess.run(["cc", *flags.split(), source, "-o", binary], check=True)
    cases = subprocess.check_output([binary], text=True).splitlines()
    report = Path(work) / "results.csv"
    with report.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["configuration", "test", "revision", "status", "evidence"])
        for case in cases:
            writer.writerow(["c17", case, revision, "PASS", "phase_example.c/" + case])
    subprocess.run([sys.executable, "-B", "check_mapping.py", "inventory.example.csv",
                    "function-tests.example.csv", report, revision], cwd=quality, check=True)
print("Local links, matrices, examples and C17 fixture passed.")
