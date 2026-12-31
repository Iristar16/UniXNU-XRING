"""Cross-check the 2Q hash implementation with a disposable Git index on Linux."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2q"))
from tree_check import tree_id


def check():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "sample"
        root.mkdir()
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

        def git(*args):
            return subprocess.check_output(["git", "--git-dir", str(Path(tmp) / "objects.git"),
                                            "--work-tree", str(root), *args], cwd=root, env=env).strip().decode()

        git("init", "-q", "--object-format=sha1")
        (root / "a").mkdir()
        (root / "a/file").write_bytes(b"x\n")
        (root / "a.txt").write_bytes(b"")
        (root / "a0").write_bytes(bytes(range(256)))
        (root / "link").symlink_to("a/file")
        previous = None
        for step in range(4):
            if step == 1:
                (root / "a0").chmod(0o755)
            if step == 2:
                (root / "link").unlink()
                (root / "link").symlink_to("./a/file")
            if step == 3:
                (root / "a/file").write_bytes(b"y\n")
            git("add", "-f", "-A")
            actual = tree_id(root)
            if git("write-tree") != actual or actual == previous:
                raise ValueError(f"fixture mismatch at {step}")
            print(step, actual)
            previous = actual


if __name__ == "__main__":
    check()
