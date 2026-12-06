"""Static submission audit; full tests are run separately by CI."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["README.md", "SUBMISSION.md", "Dockerfile", "Makefile", "AI_LOG.md", "DEFENSE.md", "RUBRIC_SCORECARD.md", "src", "tests"]
SECTIONS = [f"## {i}." for i in range(1, 9)]


def main() -> int:
    missing = [x for x in REQUIRED if not (ROOT / x).exists()]
    submission = (ROOT / "SUBMISSION.md").read_text()
    pins = (ROOT / "requirements.txt").read_text().splitlines()
    failures = list(missing)
    if len(submission.split()) > 800:
        failures.append("SUBMISSION.md exceeds 800 words")
    if any("==" not in line or line.strip().startswith("#") for line in pins if line.strip()):
        failures.append("dependency is not exactly pinned")
    if any(section not in submission for section in SECTIONS):
        failures.append("submission schema is incomplete")
    test_run = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, capture_output=True, text=True)
    if test_run.returncode:
        failures.append("pytest is not green")
        print(test_run.stdout + test_run.stderr)
    clean = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if clean:
        failures.append("working tree is not clean")
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    print(f"commit SHA: {sha}")
    if failures:
        print("FAIL")
        print("\n".join(f"- {x}" for x in failures))
        return 1
    print("PASS: document layout, word count, pins, and eight sections")
    return 0


if __name__ == "__main__":
    sys.exit(main())
