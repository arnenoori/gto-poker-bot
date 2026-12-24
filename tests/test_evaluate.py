import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).parent.parent


class EvaluateTest(unittest.TestCase):
    def test_the_readme_command_runs_from_any_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            command = [sys.executable, REPO / "evaluate.py", "--hands", "200", "--save", "chart.png"]
            run = subprocess.run(command, cwd=folder, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("Fixed strategy against trained model", run.stdout)
            self.assertTrue(Path(folder, "chart.png").exists())


if __name__ == "__main__":
    unittest.main()
