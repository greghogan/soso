"""Build one Code Craze guide and its reproducible offline exercises."""

import csv
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from shared.build_paths import event_output
from soso.site.package_distributions import zipped


CHECKER = """\
from copy import deepcopy
import importlib
import json
from pathlib import Path
import sys

directory = Path(__file__).resolve().parent
module = importlib.import_module('starter')
tests = json.loads((directory / 'cases.json').read_text(encoding='utf-8'))
public_only = '--public' in sys.argv[1:]
passed = tried = 0
for task in tests:
    function = getattr(module, task['name'])
    cases = task['public'] + ([] if public_only else task['edge'])
    for arguments, expected in cases:
        tried += 1
        try:
            result = function(*deepcopy(arguments))
        except Exception as exc:
            print(f"{task['name']}{tuple(arguments)!r}: {type(exc).__name__}: {exc}")
            continue
        if type(result) is type(expected) and result == expected:
            passed += 1
        else:
            print(f"{task['name']}{tuple(arguments)!r}: expected {expected!r}, got {result!r}")
print(f"{passed}/{tried} cases passed")
raise SystemExit(0 if passed == tried else 1)
"""


def write_practice(event):
    runtime = event_output(event) / "web/interactives"
    source = event / "source"
    quiz = json.loads((source / "quiz.json").read_text())
    tasks = json.loads((source / "code-tasks.json").read_text())
    with (root / "events/code-craze-b/2027/assets/data/iris.csv").open() as data:
        rows = [row for row in csv.reader(data) if row]
    iris = [[int(round(float(row[2]) * 10)), row[4] == "Iris-virginica"]
            for number, row in enumerate(rows, 1) if number % 5 == 0 and row[4] != "Iris-setosa"]
    assert len(rows) == 150 and len(iris) == 20

    def excerpt(task, names):
        return {key: task[key] for key in names}

    # Keep the browser lesson, Python archive and grader on the same case contract.
    practice = {
        "rounds": quiz, "iris": iris,
        "tasks": [excerpt(task, ("signature", "description", "public")) for task in tasks],
    }
    (runtime / "practice-data.js").write_text(
        "const codeCrazePractice = " + json.dumps(practice, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8"
    )
    tests = [excerpt(task, ("name", "public", "edge")) for task in tasks]
    catalog = "Code Craze Python rehearsal\n\n" + "\n\n".join(
        task["signature"] + "\n" + task["description"] for task in tasks
    )
    instructions = (
        "Science Olympiad Study Omnibrary · Code Craze, 2027\n"
        "Practice text: CC BY 4.0. https://creativecommons.org/licenses/by/4.0/\n"
        "Python source: Apache 2.0. https://www.apache.org/licenses/LICENSE-2.0\n\n"
        "Read tasks.txt. Edit starter.py in this directory.\n"
        "Run python3 check_practice.py to grade local cases.\n"
        "Run python3 check_practice.py --public to practice just the public examples.\n"
    )
    common = {
        "README.txt": instructions.encode(),
        "tasks.txt": catalog.encode(),
        "cases.json": (json.dumps(tests, ensure_ascii=False, indent=2) + "\n").encode(),
        "check_practice.py": CHECKER.encode(),
    }
    starter = "\n\n\n".join(task.get("starter", f"def {task['signature']}:\n    raise NotImplementedError")
                             for task in tasks)
    solution = "\n\n\n".join(task["solution"] for task in tasks)
    for label, program in (("starters", starter), ("solutions", solution)):
        payload = {**common, "starter.py": (program + "\n").encode()}
        (runtime / f"python-{label}.zip").write_bytes(zipped(payload))


def main():
    event = Path(os.environ["SOSO_EVENT_DIR"])
    subprocess.run([sys.executable, str(root / "shared/build_thermo.py"), *sys.argv[1:]], check=True)
    write_practice(event)


if __name__ == "__main__":
    main()
