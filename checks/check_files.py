"""Quick check for every change: tables can be read, programs have no syntax error, and no private file is in the repository."""
import ast, csv, io, json, re, shutil, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
listed = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, text=True, check=True).stdout
problems = []
PRIVATE = re.compile(r"(^|/)(config\.php|\.env|imports_flows\.parquet|crm_dataset_imports_hs07\.csv\.gz|imports_study_codes_flows\.csv\.gz|preliminary_2025\.csv)$")

for name in filter(None, listed.split("\0")):
    path = root / name
    if not path.exists():
        continue
    if PRIVATE.search(name):
        problems.append(f"{name}: must not be in the repository")
    elif path.suffix == ".csv":
        text = path.read_text(encoding="utf-8-sig").split("\nNotes:")[0]
        rows = csv.reader(io.StringIO(text), delimiter="|" if "|" in text.split("\n", 1)[0] else ",")
        head = next(rows, [])
        for n, row in enumerate(rows, 2):
            if row and len(row) != len(head):
                problems.append(f"{name}, line {n}: {len(row)} columns, the first line has {len(head)}")
                break
    elif path.suffix == ".json":
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append(f"{name}: {error}")
    elif path.suffix == ".py":
        try:
            ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError as error:
            problems.append(f"{name}: {error}")
    else:
        tool = {".js": ["node", "--check"], ".php": ["php", "-l"]}.get(path.suffix)
        if tool and shutil.which(tool[0]):
            run = subprocess.run([*tool, path], capture_output=True, text=True)
            if run.returncode:
                problems.append(f"{name}: {(run.stderr or run.stdout).strip()[:300]}")

print("\n".join(problems) or "All files are fine.")
sys.exit(bool(problems))
