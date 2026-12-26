"""Builds and runs the story ledger's own checks (story/test_ledger.cpp) with each C++ compiler found."""
import os
import shutil
import subprocess
import tempfile
import unittest

STORY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "story")
FLAGS = ["-std=c++17", "-O1", "-fno-exceptions", "-fno-rtti", "-Wall", "-Wextra", "-Wpedantic", "-Wshadow", "-Wconversion", "-Wsign-conversion", "-Werror"]


class StoryLedger(unittest.TestCase):
    def test_every_compiler(self):
        found = [c for c in ("g++", "clang++") if shutil.which(c)]
        if not found:
            self.skipTest("no C++ compiler here")
        for compiler in found:
            with self.subTest(compiler=compiler), tempfile.TemporaryDirectory() as folder:
                out = os.path.join(folder, "ledger_checks")
                subprocess.run([compiler, *FLAGS, os.path.join(STORY, "test_ledger.cpp"), os.path.join(STORY, "ledger.cpp"), "-o", out], check=True)
                run = subprocess.run([out], capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)


if __name__ == "__main__":
    unittest.main()
