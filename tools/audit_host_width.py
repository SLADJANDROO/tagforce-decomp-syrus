"""Report Linux x64 layout errors and explicit pointer-width conversions.

Run from the repository root with GCC. The CSV counts diagnostics per
translation unit, so shared headers can appear multiple times. A clean
syntax check alone cannot establish ABI or runtime compatibility.
"""
import csv
import os
from pathlib import Path
import re
import subprocess
import sys

DIAGNOSTIC = re.compile(r"(.+?):(\d+):(\d+): (error|warning|fatal error): (.*)")
WIDTH_FLAGS = ("-Wpointer-to-int-cast", "-Wint-to-pointer-cast")


def inspect_unit(source):
    command = ["gcc", "-m64", "-std=gnu89", "-DNON_MATCHING", "-Iinclude",
               f"-I{source.parent}", "-fsyntax-only", *WIDTH_FLAGS, str(source)]
    result = subprocess.run(command, capture_output=True, text=True,
                            env={**os.environ, "LC_ALL": "C"})
    rows = []
    for line in result.stderr.splitlines():
        match = DIAGNOSTIC.match(line)
        if not match:
            continue
        path, number, column, kind, message = match.groups()
        if kind == "warning" and not any(flag in message for flag in WIDTH_FLAGS):
            continue
        rows.append((source, source.parent.name, result.returncode, path,
                     number, column, kind, message))
    if result.returncode and not any(row[-2] != "warning" for row in rows):
        raise RuntimeError(result.stderr)
    return rows


def main():
    sources = sorted(Path("src").glob("*/*.c"))
    if not sources:
        sys.exit("Run from the repository root")
    writer = csv.writer(sys.stdout)
    writer.writerow(("translation_unit", "module", "gcc_exit_code", "file",
                     "line", "column", "category", "diagnostic"))
    failed = warnings = 0
    for source in sources:
        rows = inspect_unit(source)
        writer.writerows(rows)
        failed += any(row[2] for row in rows)
        warnings += sum(row[-2] == "warning" for row in rows)
    print(f"{len(sources)} units, {failed} failed, {warnings} pointer-width warnings",
          file=sys.stderr)


if __name__ == "__main__":
    main()
