#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
if [[ ! -f originals/USER_SUPPLIED_ORIGINAL_SELECTION.zip ]]; then
  printf '%s\n' 'Only the DEV edition was provided. The full user-supplied original selection is absent.' >&2
  exit 1
fi
python3 - <<'PYCODE'
import zipfile
from pathlib import Path
zip_path=Path('originals/USER_SUPPLIED_ORIGINAL_SELECTION.zip')
out=Path('originals/full_extract').resolve()
out.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(zip_path) as z:
    for item in z.infolist():
        target=(out/item.filename).resolve()
        if not (target==out or out in target.parents):
            raise ValueError('unsafe ZIP path')
        if item.is_dir():target.mkdir(parents=True,exist_ok=True)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            with z.open(item) as src, target.open('wb') as dst:
                import shutil
                shutil.copyfileobj(src,dst)
print('Original assets extracted to originals/full_extract/')
PYCODE
