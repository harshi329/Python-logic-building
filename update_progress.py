from pathlib import Path
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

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
PROGRESS_START, PROGRESS_END = "<!-- PROGRESS-START -->", "<!-- PROGRESS-END -->"
DASHBOARD_START, DASHBOARD_END = "<!-- DASHBOARD-START -->", "<!-- DASHBOARD-END -->"

def lesson_file_exists(folder: Path, lesson_number: int) -> bool:
    if not folder.exists():
        return False
    pattern = re.compile(rf"^lesson[-_ ]*0*{lesson_number}(?=$|[-_ (])", re.IGNORECASE)
    return any(p.is_file() and p.suffix.lower() == ".ipynb" and pattern.search(p.stem)
               for p in folder.iterdir())

def practice_file_exists(lesson_number: int) -> bool:
    return any(lesson_file_exists(folder, lesson_number) for folder in PRACTICE_DIRS)

def get_status(theory: bool, practice: bool) -> str:
    if theory and practice:
        return "✅ Completed"
    if theory:
        return "📘 Theory uploaded"
    if practice:
        return "📝 Practice uploaded"
    return "⏳ Upcoming"

def collect_progress():
    records = []
    for number, title in LESSONS:
        theory = lesson_file_exists(THEORY_DIR, number)
        practice = practice_file_exists(number)
        records.append({"number": number, "title": title, "theory": theory,
                        "practice": practice, "status": get_status(theory, practice)})
    return records

def progress_counts(records):
    total = len(records)
    completed = sum(bool(r["theory"] and r["practice"]) for r in records)
    in_progress = sum(bool(r["theory"]) != bool(r["practice"]) for r in records)
    return total, completed, in_progress, total - completed - in_progress

def build_progress_table(records):
    rows = ["| No. | Topic | Status |", "|---:|---|---|"]
    rows.extend(f"| {r['number']:02d} | {r['title']} | {r['status']} |" for r in records)
    return "\n".join(rows)

def rounded_card(ax, x, y, w, h, color, radius=0.16,
                 edgecolor="none", linewidth=0):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={radius}",
        linewidth=linewidth, edgecolor=edgecolor, facecolor=color
    )
    ax.add_patch(patch)


def create_dashboard_chart(records):
    total, completed, in_progress, upcoming = progress_counts(records)
    percent = completed / total * 100 if total else 0

    # Gen-Z tech palette: midnight navy, electric violet, cyan and hot pink.
    bg = "#080B18"
    panel = "#11162A"
    panel_alt = "#191F38"
    white = "#F7F7FF"
    muted = "#A5AEC9"
    cyan = "#28E7F2"
    violet = "#9B5CFF"
    pink = "#FF4FD8"
    orange = "#FFB454"
    gray = "#414B68"
    track = "#252D49"

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig = plt.figure(figsize=(13, 6.4), dpi=190, facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_facecolor(bg)

    # Main glass-like panel with a vivid violet outline.
    rounded_card(ax, 0.28, 0.28, 12.44, 5.82, panel, 0.28,
                 edgecolor="#34305F", linewidth=1.15)

    # Decorative neon accents.
    ax.plot([0.72, 2.0], [5.57, 5.57], color=cyan, linewidth=2.4,
            solid_capstyle="round")
    ax.plot([2.08, 2.55], [5.57, 5.57], color=pink, linewidth=2.4,
            solid_capstyle="round")

    ax.text(0.72, 5.18, "PYTHON // LEARNING HUB", color=white,
            fontsize=18, fontweight="bold", va="center")
    ax.text(0.74, 4.80, "BUILD LOGIC  •  SHIP CODE  •  LEVEL UP",
            color=muted, fontsize=8.5, fontweight="bold", va="center")

    rounded_card(ax, 10.78, 4.98, 1.35, 0.48, panel_alt, 0.16,
                 edgecolor="#45406F", linewidth=0.8)
    ax.text(11.455, 5.22, f"{total:02d} TOPICS", color=cyan,
            fontsize=8.3, fontweight="bold", ha="center", va="center")

    # Donut with a dark center and bright progress colors.
    donut_ax = fig.add_axes([0.055, 0.235, 0.245, 0.50])
    donut_ax.set_facecolor(panel)
    values = [completed, in_progress, upcoming]
    colors = [cyan, pink, gray]
    if sum(values):
        donut_ax.pie(
            values, colors=colors, startangle=90, counterclock=False,
            wedgeprops={"width": 0.25, "edgecolor": panel, "linewidth": 3}
        )
    else:
        donut_ax.pie([1], colors=[gray],
                     wedgeprops={"width": 0.25, "edgecolor": panel, "linewidth": 3})
    donut_ax.text(0, 0.08, f"{round(percent + 1e-9, 1):.1f}%", ha="center", va="center",
                  fontsize=22, fontweight="bold", color=white)
    donut_ax.text(0, -0.20, "DONE", ha="center", va="center",
                  fontsize=8, fontweight="bold", color=cyan)
    donut_ax.set(aspect="equal")
    donut_ax.axis("off")

    # Main progress area.
    ax.text(4.20, 4.03, "CURRENT XP", color=cyan,
            fontsize=8.5, fontweight="bold", va="center")
    ax.text(4.18, 3.42, f"{completed:02d} / {total:02d}",
            color=white, fontsize=31, fontweight="bold", va="center")
    ax.text(6.05, 3.47, "TOPICS COMPLETED", color=muted,
            fontsize=9, fontweight="bold", va="center")

    # Multi-colour progress rail.
    x, y, w, h = 4.22, 2.88, 7.45, 0.19
    rounded_card(ax, x, y, w, h, track, 0.09)
    if completed:
        rounded_card(ax, x, y, max(w * completed / total, 0.07),
                     h, cyan, 0.09)

    ax.text(4.22, 2.53, "YOUR CONSISTENCY IS THE REAL SUPERPOWER.",
            color=muted, fontsize=8, fontweight="bold", va="center")

    # Neon metric tiles.
    metric_data = [
        ("COMPLETED", completed, cyan, "#12313C"),
        ("IN PROGRESS", in_progress, pink, "#351D3B"),
        ("UP NEXT", upcoming, violet, "#272044"),
    ]
    positions = [4.20, 6.70, 9.20]
    for (label, value, accent, tile), xpos in zip(metric_data, positions):
        rounded_card(ax, xpos, 1.15, 2.30, 1.05, tile, 0.17,
                     edgecolor=accent, linewidth=0.75)
        ax.text(xpos + 0.18, 1.83, f"{value:02d}", color=accent,
                fontsize=23, fontweight="bold", va="center")
        ax.text(xpos + 0.18, 1.46, label, color=white,
                fontsize=7.3, fontweight="bold", va="center")

    # Compact legend and note.
    for (color, label), xpos in zip(
        [(cyan, "Completed"), (pink, "In progress"), (gray, "Upcoming")],
        [4.25, 6.55, 8.75]
    ):
        ax.scatter([xpos], [0.72], s=34, color=color, zorder=3)
        ax.text(xpos + 0.16, 0.72, label, color=muted,
                fontsize=8, va="center")

    ax.text(0.73, 0.55,
            "AUTO-TRACKED FROM THEORY + PRACTICE NOTEBOOK UPLOADS",
            color=muted, fontsize=7.1, fontweight="bold", va="center")

    fig.savefig(CHART, dpi=190, facecolor=bg, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

def build_dashboard(records):
    total, completed, in_progress, upcoming = progress_counts(records)
    percent = completed / total * 100 if total else 0
    return "\n".join([
        "![Python Learning Dashboard](progress.png)", "",
        f"**Overall completion: {percent:.1f}% ({completed}/{total} topics)**", "",
        "| Metric | Topics |", "|---|---:|",
        f"| ✅ Completed | {completed} |",
        f"| 🔄 In progress | {in_progress} |",
        f"| ⏳ Upcoming | {upcoming} |",
    ])

def replace_marked_section(content, start_marker, end_marker, replacement):
    if content.count(start_marker) != 1 or content.count(end_marker) != 1:
        raise ValueError("README.md must contain exactly one pair of markers: "
                         f"{start_marker} and {end_marker}")
    start = content.index(start_marker) + len(start_marker)
    end = content.index(end_marker)
    if end < start:
        raise ValueError(f"README markers are in the wrong order: {start_marker}")
    return content[:start] + "\n\n" + replacement + "\n\n" + content[end:]

def update_readme(records):
    if not README.exists():
        raise FileNotFoundError("README.md was not found in the repository root.")
    content = README.read_text(encoding="utf-8")
    content = replace_marked_section(content, PROGRESS_START, PROGRESS_END,
                                     build_progress_table(records))
    content = replace_marked_section(content, DASHBOARD_START, DASHBOARD_END,
                                     build_dashboard(records))
    README.write_text(content, encoding="utf-8")
    print("README.md dashboard and learning roadmap updated.")

if __name__ == "__main__":
    progress = collect_progress()
    create_dashboard_chart(progress)
    update_readme(progress)
    print("progress.png generated successfully.")
