from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
THEORY_DIR = ROOT / "Theory"
PRACTICE_DIRS = [ROOT / "Practice", ROOT / "Pratice"]
README = ROOT / "README.md"
CHART = ROOT / "progress.png"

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

PROGRESS_START = "<!-- PROGRESS-START -->"
PROGRESS_END = "<!-- PROGRESS-END -->"
DASHBOARD_START = "<!-- DASHBOARD-START -->"
DASHBOARD_END = "<!-- DASHBOARD-END -->"


def lesson_file_exists(folder: Path, lesson_number: int) -> bool:
    """Find a lesson notebook directly inside a folder."""
    if not folder.exists():
        return False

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
    return any(lesson_file_exists(folder, lesson_number) for folder in PRACTICE_DIRS)


def get_status(theory_exists: bool, practice_exists: bool) -> str:
    if theory_exists and practice_exists:
        return "✅ Completed"
    if theory_exists:
        return "📘 Theory uploaded"
    if practice_exists:
        return "📝 Practice uploaded"
    return "⏳ Upcoming"


def collect_progress():
    records = []
    for number, title in LESSONS:
        theory_exists = lesson_file_exists(THEORY_DIR, number)
        practice_exists = practice_file_exists(number)
        records.append({
            "number": number,
            "title": title,
            "theory": theory_exists,
            "practice": practice_exists,
            "status": get_status(theory_exists, practice_exists),
        })
    return records


def build_progress_table(records) -> str:
    rows = [
        "| No. | Topic | Status |",
        "|---:|---|---|",
    ]
    for item in records:
        rows.append(
            f"| {item['number']:02d} | {item['title']} | {item['status']} |"
        )
    return "\n".join(rows)


def build_dashboard(records) -> str:
    total = len(records)
    completed = sum(item["theory"] and item["practice"] for item in records)
    in_progress = sum(item["theory"] != item["practice"] for item in records)
    upcoming = total - completed - in_progress
    percent = round((completed / total) * 100) if total else 0

    bar_length = 20
    filled = round(bar_length * completed / total) if total else 0
    bar = "█" * filled + "░" * (bar_length - filled)

    return "\n".join([
        f"**Overall completion: {percent}% ({completed}/{total} topics)**",
        "",
        f"`{bar}`",
        "",
        "| Metric | Topics |",
        "|---|---:|",
        f"| ✅ Completed | {completed} |",
        f"| 🔄 In progress (one notebook uploaded) | {in_progress} |",
        f"| ⏳ Upcoming (no notebooks uploaded) | {upcoming} |",
        "",
        "![Python learning progress pie chart](progress.png)",
    ])


def create_pie_chart(records) -> None:
    total = len(records)
    completed = sum(item["theory"] and item["practice"] for item in records)
    in_progress = sum(item["theory"] != item["practice"] for item in records)
    upcoming = total - completed - in_progress

    labels = ["Completed", "In progress", "Upcoming"]
    values = [completed, in_progress, upcoming]

    fig, ax = plt.subplots(figsize=(7, 5), dpi=160)
    nonzero = [(label, value) for label, value in zip(labels, values) if value > 0]

    if nonzero:
        chart_labels, chart_values = zip(*nonzero)
        ax.pie(
            chart_values,
            labels=chart_labels,
            autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
            startangle=90,
            wedgeprops={"width": 0.42, "edgecolor": "white"},
            pctdistance=0.78,
        )
    else:
        ax.text(0.5, 0.5, "No lessons yet", ha="center", va="center",
                transform=ax.transAxes)

    percent = round((completed / total) * 100) if total else 0
    ax.text(0, 0.08, f"{percent}%", ha="center", va="center",
            fontsize=22, fontweight="bold")
    ax.text(0, -0.13, "completed", ha="center", va="center", fontsize=10)
    ax.set_title("Python Learning Progress", pad=14, fontsize=15)
    ax.axis("equal")
    fig.tight_layout()
    fig.savefig(CHART, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def replace_marked_section(content: str, start_marker: str, end_marker: str,
                           replacement: str) -> str:
    if start_marker not in content or end_marker not in content:
        raise ValueError(
            "README.md is missing required markers:\n"
            f"{start_marker}\n{end_marker}"
        )
    start = content.index(start_marker) + len(start_marker)
    end = content.index(end_marker)
    if end < start:
        raise ValueError(f"README markers are in the wrong order: {start_marker}")
    return content[:start] + "\n\n" + replacement + "\n\n" + content[end:]


def update_readme(records) -> None:
    if not README.exists():
        raise FileNotFoundError("README.md was not found in the repository root.")

    content = README.read_text(encoding="utf-8")
    content = replace_marked_section(
        content, PROGRESS_START, PROGRESS_END, build_progress_table(records)
    )
    content = replace_marked_section(
        content, DASHBOARD_START, DASHBOARD_END, build_dashboard(records)
    )
    README.write_text(content, encoding="utf-8")
    print("README.md dashboard and learning roadmap updated.")


if __name__ == "__main__":
    progress = collect_progress()
    create_pie_chart(progress)
    update_readme(progress)
    print("progress.png generated successfully.")
