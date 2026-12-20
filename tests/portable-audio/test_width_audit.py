"""Exercise the audit on a synthetic 64-bit pointer and a layout check."""
from pathlib import Path
import csv
import subprocess
import sys
import tempfile
import unittest

AUDIT = Path(__file__).resolve().parents[2] / "tools" / "audit_host_width.py"


class AuditTest(unittest.TestCase):
    def test_width_and_layout(self):
        with tempfile.TemporaryDirectory() as root:
            module = Path(root) / "src" / "sample"
            module.mkdir(parents=True)
            (module / "width.c").write_text("int narrow(void *p) { return (int)p; }")
            (module / "layout.c").write_text("typedef char check[sizeof(void*) == 4 ? 1 : -1];")
            (module / "clean.c").write_text("int clean(void) { return 0; }")
            result = subprocess.run([sys.executable, AUDIT], cwd=root, capture_output=True,
                                    text=True, check=True)
            rows = list(csv.DictReader(result.stdout.splitlines()))
            self.assertEqual([row["category"] for row in rows], ["error", "warning"])
            self.assertIn("3 units, 1 failed, 1 pointer-width warnings", result.stderr)


if __name__ == "__main__":
    unittest.main()
