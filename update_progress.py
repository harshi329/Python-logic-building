from pathlib import Path
import re

# Repository paths
ROOT = Path(__file__).resolve().parent
THEORY_DIR = ROOT / "Theory"
PRACTICE_DIR = ROOT / "Practice"
README = ROOT / "README.md"

# Keep lesson titles in the same order as your learning roadmap.
LESSONS = [
    (1, "Introduction to Python & Basic Syntax"),
    (2, "Input, Output & Type Conversion"),
    (3, "Conditional Statements"),
    (4, "Looping Statements"),
    (5, "Pattern Programming"),
    (6, "Strings"),
    (7, "Lists and Arrays"),
    (8, "Tuples, Sets & Dictionaries"),
    (9, "Functions"),
    (10, "Recursion"),
    (11, "Searching and Sorting"),
    (12, "Object-Oriented Programming"),
    (13, "Exception Handling"),
    (14, "File Handling"),
    (15, "Advanced Python Concepts"),
    (16, "Data Structures & Algorithms"),
]

START_MARKER = "<!-- PROGRESS-START -->"
END_MARKER = "<!-- PROGRESS-END -->"


def has_lesson_file(folder: Path, lesson_number: int) -> bool:
    """Return True if the folder contains an .ipynb file for this lesson."""
    if not folder.exists():
        return False

    prefix = f"Lesson-{lesson_number:02d}"
    return any(
        path.is_file()
        and path.suffix.lower() == ".ipynb"
        and path.name.startswith(prefix)
        for path in folder.iterdir()
    )


def get_status(theory_exists: bool, practice_exists: bool) -> str:
    if theory_exists and practice_exists:
        return "✅ Completed"
    if theory_exists:
        return "📘 Theory uploaded"
    if practice_exists:
        return "📝 Practice uploaded"
    return "⏳ Upcoming"


def build_progress_table() -> str:
    lines = [
        "| No. | Topic | Status |",
        "|---:|---|---|",
    ]

    for number, title in LESSONS:
        theory_exists = has_lesson_file(THEORY_DIR, number)
        practice_exists = has_lesson_file(PRACTICE_DIR, number)
        status = get_status(theory_exists, practice_exists)
        lines.append(f"| {number:02d} | {title} | {status} |")

    return "\n".join(lines)


def update_readme() -> None:
    if not README.exists():
        raise FileNotFoundError(
            "README.md was not found. Run this script from your repository."
        )

    content = README.read_text(encoding="utf-8")

    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError(
            "Add the progress markers to README.md around the learning roadmap table:\n"
            f"{START_MARKER}\n"
            "(the progress table will be generated here)\n"
            f"{END_MARKER}"
        )

    start = content.index(START_MARKER) + len(START_MARKER)
    end = content.index(END_MARKER)

    if end < start:
        raise ValueError("README progress markers are in the wrong order.")

    updated_section = "\n\n" + build_progress_table() + "\n\n"
    updated_content = content[:start] + updated_section + content[end:]

    if updated_content != content:
        README.write_text(updated_content, encoding="utf-8")
        print("README.md progress table updated.")
    else:
        print("README.md is already up to date.")


if __name__ == "__main__":
    update_readme()
