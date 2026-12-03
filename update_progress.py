from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
import re
import subprocess
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyBboxPatch

ROOT = Path(__file__).resolve().parent
THEORY_DIR = ROOT / "Theory"
PRACTICE_DIRS = [ROOT / "Practice", ROOT / "Pratice"]
README = ROOT / "README.md"
CHART = ROOT / "progress.png"

LESSONS: list[tuple[int, str]] = [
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

PALETTE = {
    "bg": "#070913",
    "card": "#0E1222",
    "card_inner": "#14192E",
    "border": "#242C4A",
    "border_soft": "#1D243E",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "dim": "#64748B",
    "track": "#1F2640",
    "violet": "#9B5CFF",
    "violet_bright": "#A855F7",
    "violet_card": "#191330",
    "cyan": "#28E7F2",
    "cyan_card": "#0F1E2E",
    "amber": "#F59E0B",
    "amber_card": "#211A14",
    "pink": "#EC4899",
    "pink_card": "#251326",
    "green": "#22C55E",
    "green_card": "#102B22",
    "py_blue": "#3776AB",
    "py_yellow": "#FFD43B",
}


def lesson_file_exists(folder: Path, lesson_number: int) -> bool:
    """Return True if a notebook matching the lesson number exists in folder."""
    if not folder.exists():
        return False
    pattern = re.compile(rf"^lesson[-_ ]*0*{lesson_number}(?=$|[-_ (])", re.IGNORECASE)
    return any(
        p.is_file() and p.suffix.lower() == ".ipynb" and pattern.search(p.stem)
        for p in folder.iterdir()
    )


def practice_file_exists(lesson_number: int) -> bool:
    """Return True if a practice notebook exists for the given lesson number."""
    return any(lesson_file_exists(folder, lesson_number) for folder in PRACTICE_DIRS)


def get_status(theory: bool, practice: bool) -> str:
    """Map theory/practice presence to a human-readable roadmap status."""
    if theory and practice:
        return "✅ Completed"
    if theory:
        return "📘 Theory uploaded"
    if practice:
        return "📝 Practice uploaded"
    return "⏳ Upcoming"


def collect_progress() -> list[dict]:
    """Collect status records for all configured lessons."""
    records = []
    for number, title in LESSONS:
        theory = lesson_file_exists(THEORY_DIR, number)
        practice = practice_file_exists(number)
        records.append(
            {
                "number": number,
                "title": title,
                "theory": theory,
                "practice": practice,
                "status": get_status(theory, practice),
            }
        )
    return records


def progress_counts(records: list[dict]) -> tuple[int, int, int, int]:
    """Return (total, completed, in_progress, upcoming) topic counts."""
    total = len(records)
    completed = sum(bool(r["theory"] and r["practice"]) for r in records)
    in_progress = sum(bool(r["theory"]) != bool(r["practice"]) for r in records)
    upcoming = total - completed - in_progress
    return total, completed, in_progress, upcoming


def get_commit_dates() -> set[date]:
    """Read unique commit dates (YYYY-MM-DD) from the local git history."""
    try:
        res = subprocess.run(
            ["git", "log", "--format=%cs"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        dates: set[date] = set()
        for line in res.stdout.splitlines():
            line = line.strip()
            if line:
                dates.add(date.fromisoformat(line))
        return dates
    except Exception:
        return set()


def compute_streak(commit_dates: set[date], today: date) -> int:
    """Compute consecutive active days ending today or yesterday."""
    if not commit_dates:
        return 0
    cursor = today if today in commit_dates else (today - timedelta(days=1))
    if cursor not in commit_dates:
        return 0
    streak = 0
    while cursor in commit_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def motivation_message(percent: float) -> str:
    """Return a concise progress message based on overall completion."""
    if percent >= 100:
        return "Curriculum mastered! Incredible consistency"
    if percent >= 75:
        return "Final stretch! Keep shipping strong"
    if percent >= 50:
        return "Past halfway! Momentum is locked in"
    if percent >= 25:
        return "Solid progress! Keep building daily"
    return "Keep going! You're just getting started"


def build_progress_table(records: list[dict]) -> str:
    """Build the Markdown roadmap table for README.md."""
    rows = ["| No. | Topic | Status |", "|---:|---|---|"]
    rows.extend(f"| {r['number']:02d} | {r['title']} | {r['status']} |" for r in records)
    return "\n".join(rows)


def rounded_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    color: str,
    radius: float = 0.16,
    edgecolor: str = "none",
    linewidth: float = 0,
    zorder: int = 2,
) -> FancyBboxPatch:
    """Draw a rounded rectangle card."""
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        linewidth=linewidth,
        edgecolor=edgecolor,
        facecolor=color,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def draw_python_emblem(ax, cx: float, cy: float, scale: float = 0.24) -> None:
    """Draw a clean minimalist Python-inspired dual-snake emblem."""
    # Upper-left blue half
    rounded_card(
        ax,
        cx - 0.55 * scale,
        cy + 0.04 * scale,
        0.92 * scale,
        0.52 * scale,
        PALETTE["py_blue"],
        radius=0.20 * scale,
        zorder=6,
    )
    rounded_card(
        ax,
        cx - 0.14 * scale,
        cy + 0.30 * scale,
        0.52 * scale,
        0.55 * scale,
        PALETTE["py_blue"],
        radius=0.20 * scale,
        zorder=6,
    )
    ax.add_patch(Circle((cx + 0.02 * scale, cy + 0.66 * scale), 0.07 * scale, color=PALETTE["card"], zorder=7))

    # Lower-right gold half
    rounded_card(
        ax,
        cx - 0.37 * scale,
        cy - 0.56 * scale,
        0.92 * scale,
        0.52 * scale,
        PALETTE["py_yellow"],
        radius=0.20 * scale,
        zorder=6,
    )
    rounded_card(
        ax,
        cx - 0.38 * scale,
        cy - 0.85 * scale,
        0.52 * scale,
        0.55 * scale,
        PALETTE["py_yellow"],
        radius=0.20 * scale,
        zorder=6,
    )
    ax.add_patch(Circle((cx - 0.02 * scale, cy - 0.66 * scale), 0.07 * scale, color=PALETTE["card"], zorder=7))


def draw_gradient_bar(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    completed_ratio: float,
    in_progress_ratio: float,
) -> None:
    """Draw a rounded progress bar with a violet-to-cyan gradient fill."""
    track = rounded_card(ax, x, y, w, h, PALETTE["track"], radius=h / 2, zorder=3)

    if completed_ratio > 0:
        fill_w = max(w * completed_ratio, h)
        cmap = LinearSegmentedColormap.from_list(
            "hub_grad", ["#7C3AED", PALETTE["violet_bright"], PALETTE["cyan"]]
        )
        grad = np.linspace(0, 1, 256).reshape(1, -1)
        im = ax.imshow(
            grad,
            extent=[x, x + fill_w, y, y + h],
            aspect="auto",
            cmap=cmap,
            interpolation="bicubic",
            zorder=4,
        )
        clip = rounded_card(ax, x, y, fill_w, h, "none", radius=h / 2, zorder=4)
        im.set_clip_path(clip)

    if in_progress_ratio > 0:
        start_x = x + w * completed_ratio
        prog_w = max(w * in_progress_ratio, h * 0.65)
        prog_patch = rounded_card(
            ax, start_x, y, prog_w, h, PALETTE["pink"], radius=h / 2, zorder=3.5
        )
        prog_patch.set_clip_path(track)


def draw_metric_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    label_top: str,
    label_bottom: str,
    value_text: str,
    unit_text: str,
    accent: str,
    bg_color: str,
    glyph: str,
) -> None:
    """Render one of the 4 middle KPI cards."""
    rounded_card(
        ax,
        x,
        y,
        w,
        h,
        bg_color,
        radius=0.14,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    # Icon badge
    rounded_card(
        ax,
        x + 0.16,
        y + h - 0.50,
        0.34,
        0.34,
        PALETTE["card"],
        radius=0.09,
        edgecolor=accent,
        linewidth=0.8,
        zorder=3,
    )
    ax.text(
        x + 0.33,
        y + h - 0.33,
        glyph,
        color=accent,
        fontsize=8.5,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=4,
    )
    # Two-line label
    ax.text(
        x + 0.58,
        y + h - 0.25,
        label_top,
        color=PALETTE["muted"],
        fontsize=7.6,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        x + 0.58,
        y + h - 0.42,
        label_bottom,
        color=PALETTE["muted"],
        fontsize=7.6,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    # Value
    ax.text(
        x + 0.18,
        y + 0.32,
        value_text,
        color=PALETTE["text"],
        fontsize=21,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    if unit_text:
        ax.text(
            x + 0.72,
            y + 0.30,
            unit_text,
            color=PALETTE["muted"],
            fontsize=9.5,
            fontweight="bold",
            va="center",
            zorder=4,
        )


def draw_weekly_learning(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    today: date,
    commit_dates: set[date],
) -> None:
    """Render the 'This Week's Learning' Mon-Sun tracker with dynamic dates and checkmarks."""
    rounded_card(
        ax,
        x,
        y,
        w,
        h,
        PALETTE["card"],
        radius=0.16,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)
    week_range = f"{monday.strftime('%b %d')} - {sunday.strftime('%b %d, %Y')}"

    ax.text(
        x + 0.24,
        y + h - 0.26,
        "This Week's Learning",
        color=PALETTE["text"],
        fontsize=11.0,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        x + w - 0.24,
        y + h - 0.26,
        week_range,
        color=PALETTE["muted"],
        fontsize=8.3,
        fontweight="bold",
        ha="right",
        va="center",
        zorder=4,
    )

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    pad_x = 0.24
    gap = 0.14
    box_w = (w - 2 * pad_x - 6 * gap) / 7
    box_h = 0.74
    box_y = y + 0.18

    for idx, day_name in enumerate(days):
        day_date = monday + timedelta(days=idx)
        active = day_date in commit_dates
        is_today = day_date == today
        bx = x + pad_x + idx * (box_w + gap)

        if active:
            fill = PALETTE["green_card"]
            edge = PALETTE["green"]
            lw = 1.2
            mark = "✓"
            mark_color = PALETTE["green"]
        else:
            fill = PALETTE["card_inner"]
            edge = PALETTE["violet_bright"] if is_today else PALETTE["border_soft"]
            lw = 1.1 if is_today else 0.9
            mark = "—"
            mark_color = PALETTE["dim"]

        rounded_card(ax, bx, box_y, box_w, box_h, fill, radius=0.11, edgecolor=edge, linewidth=lw, zorder=3)
        ax.text(
            bx + box_w / 2,
            box_y + box_h - 0.21,
            day_name,
            color=PALETTE["text"] if active or is_today else PALETTE["muted"],
            fontsize=8.3,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=4,
        )
        ax.text(
            bx + box_w / 2,
            box_y + 0.22,
            mark,
            color=mark_color,
            fontsize=12.0 if active else 10.0,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=4,
        )


def create_dashboard_chart(records: list[dict]) -> None:
    """Generate the landscape Progress Hub dashboard as progress.png."""
    total, completed, in_progress, upcoming = progress_counts(records)
    percent = (completed / total * 100) if total else 0.0
    today = datetime.now().date()
    commit_dates = get_commit_dates()
    streak = compute_streak(commit_dates, today)

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig = plt.figure(figsize=(13.6, 6.8), dpi=200, facecolor=PALETTE["bg"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 13.6)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.set_facecolor(PALETTE["bg"])

    # Outer frame
    rounded_card(
        ax,
        0.20,
        0.20,
        13.20,
        6.40,
        PALETTE["bg"],
        radius=0.22,
        edgecolor=PALETTE["border_soft"],
        linewidth=1.0,
        zorder=1,
    )

    # Header
    ax.text(0.55, 6.24, "LEARNING DASHBOARD", color=PALETTE["muted"], fontsize=8.4, fontweight="bold", va="center")
    ax.text(0.53, 5.84, "Python Logic Building –", color=PALETTE["text"], fontsize=20, fontweight="bold", va="center")
    ax.text(4.42, 5.84, "Progress Hub", color=PALETTE["violet_bright"], fontsize=20, fontweight="bold", va="center")
    ax.text(
        0.55,
        5.46,
        "Track your learning  •  Build strong logic  •  Practice consistently",
        color=PALETTE["muted"],
        fontsize=8.4,
        va="center",
    )

    # Top-right date pill & status pill
    date_label = today.strftime("%b %d, %Y")
    rounded_card(
        ax,
        9.45,
        5.64,
        1.92,
        0.46,
        PALETTE["card"],
        radius=0.12,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=3,
    )
    ax.text(10.41, 5.87, date_label, color=PALETTE["text"], fontsize=8.6, fontweight="bold", ha="center", va="center", zorder=4)

    rounded_card(
        ax,
        11.52,
        5.64,
        1.56,
        0.46,
        "#7C3AED",
        radius=0.12,
        edgecolor=PALETTE["violet_bright"],
        linewidth=1.0,
        zorder=3,
    )
    ax.text(12.30, 5.87, "● Auto-Synced", color=PALETTE["text"], fontsize=8.4, fontweight="bold", ha="center", va="center", zorder=4)

    # Left Card: Overall Progress
    rounded_card(
        ax,
        0.55,
        0.52,
        3.50,
        4.60,
        PALETTE["card"],
        radius=0.18,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    ax.text(0.82, 4.78, "Overall Progress", color=PALETTE["text"], fontsize=12.2, fontweight="bold", va="center", zorder=4)

    donut_ax = fig.add_axes([0.055, 0.21, 0.228, 0.45])
    donut_ax.set_facecolor(PALETTE["card"])
    values = [completed, in_progress, upcoming]
    colors = [PALETTE["violet_bright"], PALETTE["pink"], PALETTE["track"]]
    if sum(values):
        donut_ax.pie(
            values,
            colors=colors,
            startangle=90,
            counterclock=False,
            wedgeprops={"width": 0.19, "edgecolor": PALETTE["card"], "linewidth": 2.0},
        )
    else:
        donut_ax.pie([1], colors=[PALETTE["track"]], wedgeprops={"width": 0.19, "edgecolor": PALETTE["card"], "linewidth": 2.0})
    donut_ax.set(aspect="equal")
    donut_ax.axis("off")

    # Python emblem & center stats inside donut
    draw_python_emblem(ax, 2.30, 3.38, scale=0.24)
    ax.text(2.30, 2.86, f"{round(percent + 1e-9, 1):.1f}%", color=PALETTE["text"], fontsize=20.5, fontweight="bold", ha="center", va="center", zorder=6)
    ax.text(2.30, 2.52, "Completed", color=PALETTE["muted"], fontsize=8.6, ha="center", va="center", zorder=6)
    ax.text(2.30, 2.28, f"{completed} of {total} Lessons", color=PALETTE["dim"], fontsize=7.8, ha="center", va="center", zorder=6)

    # Legend inside left card
    legend_items = [
        (PALETTE["violet_bright"], f"Completed ({completed})", 0.88),
        (PALETTE["pink"], f"Active ({in_progress})", 1.98),
        (PALETTE["track"], f"Remaining ({upcoming})", 2.94),
    ]
    for col, lbl, lx in legend_items:
        ax.scatter([lx], [0.95], s=30, color=col, edgecolors=PALETTE["border"], linewidths=0.5, zorder=4)
        ax.text(lx + 0.09, 0.95, lbl, color=PALETTE["muted"], fontsize=7.1, fontweight="bold", va="center", zorder=4)

    # Right Top Card: Learning Progress
    rounded_card(
        ax,
        4.32,
        3.62,
        8.76,
        1.50,
        PALETTE["card"],
        radius=0.16,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    ax.text(4.56, 4.82, "Learning Progress", color=PALETTE["text"], fontsize=11.5, fontweight="bold", va="center", zorder=4)
    ax.text(
        12.84,
        4.82,
        motivation_message(percent),
        color=PALETTE["violet_bright"],
        fontsize=8.3,
        fontweight="bold",
        ha="right",
        va="center",
        zorder=4,
    )
    ax.text(4.56, 4.34, f"{completed:02d}", color=PALETTE["text"], fontsize=20, fontweight="bold", va="center", zorder=4)
    ax.text(5.06, 4.32, f"/ {total:02d}", color=PALETTE["muted"], fontsize=11.5, fontweight="bold", va="center", zorder=4)
    ax.text(5.68, 4.32, "Lessons Completed", color=PALETTE["muted"], fontsize=8.8, va="center", zorder=4)
    ax.text(12.84, 4.32, f"{round(percent + 1e-9, 1):.1f}%", color=PALETTE["text"], fontsize=9.6, fontweight="bold", ha="right", va="center", zorder=4)

    draw_gradient_bar(
        ax,
        x=4.56,
        y=3.88,
        w=8.28,
        h=0.22,
        completed_ratio=(completed / total) if total else 0.0,
        in_progress_ratio=(in_progress / total) if total else 0.0,
    )

    # Right Middle: 4 Metric Cards
    streak_unit = "Day" if streak == 1 else "Days"
    cards = [
        ("Lessons", "Completed", f"{completed:02d}", "", PALETTE["violet_bright"], PALETTE["violet_card"], "✓"),
        ("In", "Progress", f"{in_progress:02d}", "", PALETTE["cyan"], PALETTE["cyan_card"], "</>"),
        ("Upcoming", "Lessons", f"{upcoming:02d}", "", PALETTE["amber"], PALETTE["amber_card"], "◷"),
        ("Current", "Streak", f"{streak:02d}", streak_unit, PALETTE["pink"], PALETTE["pink_card"], "★"),
    ]
    cw = 2.04
    cgap = 0.20
    for idx, (t1, t2, val, unit, acc, bgc, glyph) in enumerate(cards):
        cx = 4.32 + idx * (cw + cgap)
        draw_metric_card(ax, cx, 2.04, cw, 1.38, t1, t2, val, unit, acc, bgc, glyph)

    # Right Bottom: This Week's Learning
    draw_weekly_learning(ax, 4.32, 0.52, 8.76, 1.34, today, commit_dates)

    fig.savefig(CHART, dpi=200, facecolor=PALETTE["bg"], bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def build_dashboard(records: list[dict]) -> str:
    """Build the Markdown dashboard summary block for README.md."""
    total, completed, in_progress, upcoming = progress_counts(records)
    percent = completed / total * 100 if total else 0
    return "\n".join(
        [
            "![Python Learning Dashboard](progress.png)",
            "",
            f"**Overall completion: {percent:.1f}% ({completed}/{total} topics)**",
            "",
            "| Metric | Topics |",
            "|---|---:|",
            f"| ✅ Completed | {completed} |",
            f"| 🔄 In progress | {in_progress} |",
            f"| ⏳ Upcoming | {upcoming} |",
        ]
    )


def replace_marked_section(content: str, start_marker: str, end_marker: str, replacement: str) -> str:
    """Replace content between start_marker and end_marker in README.md."""
    if content.count(start_marker) != 1 or content.count(end_marker) != 1:
        raise ValueError(
            "README.md must contain exactly one pair of markers: "
            f"{start_marker} and {end_marker}"
        )
    start = content.index(start_marker) + len(start_marker)
    end = content.index(end_marker)
    if end < start:
        raise ValueError(f"README markers are in the wrong order: {start_marker}")
    return content[:start] + "\n\n" + replacement + "\n\n" + content[end:]


def update_readme(records: list[dict]) -> None:
    """Update both dashboard and roadmap sections in README.md."""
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
    create_dashboard_chart(progress)
    update_readme(progress)
    print("progress.png generated successfully.")
