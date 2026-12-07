import os
import subprocess
import sys
from pathlib import Path


def main() -> int:
    python_module = [sys.executable, "-m"]
    checks = [
        ("Black", [*python_module, "black", "--check", "--diff", "src"]),
        ("Flake8", [*python_module, "flake8", "src", "--extend-ignore=CCR001"]),
        (
            "Когнитивная сложность",
            [
                *python_module,
                "flake8",
                "src",
                "--select=CCR001",
                "--max-cognitive-complexity=7",
            ],
        ),
        ("Pyrefly", ["pyrefly", "check", "--summarize-errors"]),
        ("Vulture", [*python_module, "vulture", "src", "vulture_whitelist.py"]),
        ("Bandit", ["bandit", "-r", "src"]),
        ("pytest", [*python_module, "pytest"]),
    ]

    failed = False
    report_path = Path("static-analysis.md")
    with report_path.open("w", encoding="utf-8") as report:
        report.write("# Статический анализ и тесты\n")
        for title, command in checks:
            print(f"\n{title}", flush=True)
            try:
                result = subprocess.run(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    encoding="utf-8",
                    errors="replace",
                    check=False,
                )
                output, code = result.stdout, result.returncode
            except OSError as error:
                output, code = f"{error}\n", 1

            print(output, end="", flush=True)
            report.write(f"\n## {title}\n\n~~~~text\n{output}")
            report.write(f"\n~~~~\n\nКод завершения `{code}`.\n")
            if code != 0:
                failed = True

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with Path(summary_path).open("a", encoding="utf-8") as summary:
            summary.write(report_path.read_text(encoding="utf-8"))

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
