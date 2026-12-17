import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import task


class TaskTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.history = root / "tasks/history"
        self.history.mkdir(parents=True)
        self.file = root / "tasks/EXAMPLE.MD"
        self.file.write_text((task.ROOT / "TASK_TEMPLATE.md").read_text())
        self.config = root / "agents.json"
        self.settings = json.loads((task.ROOT / "agents.json").read_text())
        self.config.write_text(json.dumps(self.settings))
        override = patch.object(task, "ROOT", root)
        override.start()
        self.addCleanup(override.stop)

    def test_workspace_modes(self):
        for mode in ("local", "worktree"):
            self.settings["workspace"] = mode
            self.config.write_text(json.dumps(self.settings))
            result = task.resolve("example.md")
            self.assertEqual(result["workspace"], mode)
            self.assertEqual(result["archive"], "tasks/history/EXAMPLE.MD")

    def test_invalid_budget(self):
        for limit in (0, -1, True, 1.5):
            self.settings["maxIterations"] = limit
            self.config.write_text(json.dumps(self.settings))
            self.assertRaises(ValueError, task.resolve, self.file.name)

    def test_paths_and_history(self):
        self.assertRaises(ValueError, task.resolve, "../EXAMPLE.MD")
        (self.history / "example.md").touch()
        self.assertRaises(ValueError, task.resolve, self.file.name)

    def test_incomplete_or_invalid_brief(self):
        original = self.file.read_text()
        for bad in ("main", "feature/name with spaces", "feature/../bad"):
            self.file.write_text(original.replace("feature/replace-me", bad))
            with self.assertRaises(ValueError):
                task.resolve(self.file.name)
        self.file.write_text(original.split("## Acceptance criteria")[0])
        self.assertRaises(ValueError, task.resolve, self.file.name)
