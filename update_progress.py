from pathlib import Path
import re

# Repository locations
ROOT = Path(__file__).resolve().parent
THEORY_DIR = ROOT / "Theory"
README = ROOT / "README.md"

# Accept either the correct folder spelling or the earlier "Pratice" spelling.
PRACTICE_DIRS = [ROOT / "Practice", ROOT / "Pratice"]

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


def lesson_file_exists(folder: Path, lesson_number: int) -> bool:
    """Find an .ipynb file whose name starts with Lesson-1, Lesson-01, etc."""
    if not folder.exists():
        return False

    # Matches names such as:
    # Lesson-1(HW)-Python-Basics-Theory.ipynb
    # Lesson-01-Python-Basics-Theory.ipynb
    # Lesson 1 - Python Basics.ipynb
    pattern = re.compile(
        rf"^lesson[-_ ]*0*{lesson_number}(?=$|[-_ (])",
        re.IGNORECASE,
    )

    return any(
        path.is_file()
        and path.suffix.lower() == ".ipynb"
        and pattern.search(path.stem)
        for path in folder.iterdir()
    )


def practice_file_exists(lesson_number: int) -> bool:
    return any(
        lesson_file_exists(folder, lesson_number)
        for folder in PRACTICE_DIRS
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
    rows = [
        "| No. | Topic | Status |",
        "|---:|---|---|",
    ]

    for number, title in LESSONS:
        theory_exists = lesson_file_exists(THEORY_DIR, number)
        practice_exists = practice_file_exists(number)
        status = get_status(theory_exists, practice_exists)
        rows.append(f"| {number:02d} | {title} | {status} |")

    return "\n".join(rows)


def update_readme() -> None:
    if not README.exists():
        raise FileNotFoundError("README.md was not found in the repository root.")

    content = README.read_text(encoding="utf-8")

    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError(
            "README.md must contain these markers around the progress section:\n"
            f"{START_MARKER}\n"
            f"{END_MARKER}"
        )

    start = content.index(START_MARKER) + len(START_MARKER)
    end = content.index(END_MARKER)

    if end < start:
        raise ValueError("The README progress markers are in the wrong order.")

    new_section = "\n\n" + build_progress_table() + "\n\n"
    updated_content = content[:start] + new_section + content[end:]

    if updated_content != content:
        README.write_text(updated_content, encoding="utf-8")
        print("README.md progress table updated successfully.")
    else:
        print("README.md is already up to date.")


if __name__ == "__main__":
    update_readme()
