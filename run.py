import argparse
from pathlib import Path
import subprocess
import sys

PROMPTS = (
    ("--recipient", "MIM team member email address for this run"),
    ("--incident-id", "Incident ID"),
    ("--meeting-id", "Meeting ID (use NA if unavailable)"),
    ("--severity", "Severity (P1-P4)"),
    ("--confidentiality", "Confidentiality"),
    ("--status", "Incident status (Initial / Update / Resolved, or Open)"),
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the offline MIM pipeline and draft an HTML review email.")
    parser.add_argument("filename", type=Path, help="TXT or canonical JSON transcript from the input folder, or a full path")
    parser.add_argument("--eml-only", action="store_true", help="Save an email draft without Outlook automation")
    parser.add_argument("--send-review", action="store_true", help="Submit the review request through Outlook")
    args = parser.parse_args()
    if args.eml_only and args.send_review:
        parser.error("--send-review cannot be combined with --eml-only")
    workspace = Path(__file__).resolve().parent
    project = workspace / "simple-input-output"
    transcript = args.filename
    if not transcript.is_file() and not transcript.is_absolute():
        transcript = project / "input" / transcript
    if not transcript.is_file():
        parser.error(f"Transcript not found: {args.filename}")
    interpreter = workspace / "venv" / "Scripts" / "python.exe"
    command = [
        str(interpreter) if interpreter.is_file() else sys.executable,
        str(project / "src" / "run_pipeline.py"), "--offline", "--input", str(transcript.resolve()),
    ]
    if args.eml_only:
        command.append("--eml-only")
    if args.send_review:
        command.append("--send-review")
    try:
        for flag, label in PROMPTS:
            value = input(f"{label}: ").strip()
            if not value:
                parser.error(f"{label} is required")
            command.extend([flag, value])
        return subprocess.run(command, check=False).returncode
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "Cancelled.\n")


if __name__ == "__main__":
    sys.exit(main())
