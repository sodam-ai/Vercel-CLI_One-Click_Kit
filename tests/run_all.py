"""Run every test file and print one line per file.  Usage: python tests/run_all.py"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ["test_rules", "test_server", "test_ui", "test_classic", "test_bats", "test_bats_names", "test_node", "test_start"]


def main() -> int:
    failed = []
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for name in NAMES:
        r = subprocess.run([sys.executable, str(HERE / f"{name}.py")], capture_output=True, cwd=HERE, env=env)
        out = r.stdout.decode("utf-8", "replace")
        if r.returncode:
            out += r.stderr.decode("utf-8", "replace")
        lines = [line for line in out.splitlines() if line.strip()]
        print(f"{'OK  ' if r.returncode == 0 else 'FAIL'} {name}: {lines[-1] if lines else ''}", flush=True)
        if r.returncode:
            failed.append(name)
            bad = [line for line in lines if line.startswith("FAIL")] or lines[-25:]
            print("\n".join(bad), flush=True)
    print("all passed" if not failed else f"failed: {', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
