"""Run once after cloning:  python tools/setup_git.py

Registers the 'nbstrip' git filter used in .gitattributes, so notebook outputs
are never committed (avoids merge conflicts between the two authors).
"""
import subprocess
import sys

python = sys.executable.replace("\\", "/")
subprocess.run(["git", "config", "filter.nbstrip.clean",
                f'"{python}" tools/strip_notebook_outputs.py'], check=True)
subprocess.run(["git", "config", "filter.nbstrip.smudge", "cat"], check=True)
subprocess.run(["git", "config", "filter.nbstrip.required", "true"], check=True)
print("Git filter 'nbstrip' configured with", python)
