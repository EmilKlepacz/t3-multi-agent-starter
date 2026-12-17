"""Resolve a T3 task and validate its configuration without changing the checkout."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def resolve(name):
    if not re.fullmatch(r"[A-Za-z0-9_-]+\.md", name, re.I):
        raise ValueError("Expected a Markdown filename without directories")
    matches = [p for p in (ROOT / "tasks").iterdir()
               if p.name.casefold() == name.casefold()]
    if len(matches) != 1 or matches[0].is_symlink() or not matches[0].is_file():
        raise ValueError("Expected one regular task file in tasks/")
    task = matches[0]
    history = task.parent / "history"
    if history.is_symlink() or any(p.name.casefold() == name.casefold()
                                   for p in history.iterdir()):
        raise ValueError("Unsafe history directory or task already archived")
    config = json.loads((ROOT / "agents.json").read_text(encoding="utf-8"))
    if set(config) != {"coder", "reviewer", "maxIterations", "workspace"}:
        raise ValueError("Unexpected or missing configuration keys")
    for role in ("coder", "reviewer"):
        target = config[role]
        if set(target) != {"providerInstanceId", "model"} or not all(
                isinstance(v, str) and v.strip() for v in target.values()):
            raise ValueError(f"Invalid {role} target")
    limit = config["maxIterations"]
    if type(limit) is not int or limit < 1:
        raise ValueError("maxIterations must be a positive integer")
    if config["workspace"] not in ("local", "worktree"):
        raise ValueError("workspace must be local or worktree")
    body = task.read_text(encoding="utf-8")
    branches = re.findall(r"^Branch:[ \t]*(.*)$", body, re.M)
    if len(branches) != 1 or not re.fullmatch(r"(feature|bugfix)/[\w./-]+", branches[0]):
        raise ValueError("Specify one Branch: feature/... or bugfix/...")
    if subprocess.run(["git", "check-ref-format", "refs/heads/" + branches[0]]).returncode:
        raise ValueError(f"Invalid Git branch: {branches[0]}")
    sections = re.split(r"^## (.+)$", body, flags=re.M)
    for heading in ("Requirements", "Acceptance criteria"):
        headings = sections[1::2]
        if headings.count(heading) != 1 or not sections[2 + 2 * headings.index(heading)].strip():
            raise ValueError(f"Expected one nonempty ## {heading} section")
    return dict(config, branch=branches[0], task=str(task.relative_to(ROOT)),
                archive=str((history / task.name).relative_to(ROOT)), brief=body)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/task.py TASK_NAME.md")
    try:
        print(json.dumps(resolve(sys.argv[1]), indent=2))
    except (OSError, ValueError, TypeError) as error:
        sys.exit(f"Invalid task or configuration: {error}")
