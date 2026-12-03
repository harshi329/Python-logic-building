from __future__ import annotations

from pathlib import Path
import re
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch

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

# Gen-Z technical telemetry palette
PALETTE = {
    "canvas": "#060913",
    "shell": "#0B1020",
    "card": "#0F152A",
    "card_alt": "#151D38",
    "border": "#242E52",
    "border_bright": "#364478",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "dim": "#64748B",
    "track": "#1A223E",
    "cyan": "#28E7F2",
    "cyan_bg": "#0F313D",
    "violet": "#9B5CFF",
    "violet_bg": "#231B45",
    "pink": "#FF4FD8",
    "pink_bg": "#35173B",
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


def next_focus_topic(records: list[dict]) -> str:
    """Return a concise label for the next in-progress or upcoming topic."""
    for r in records:
        if bool(r["theory"]) != bool(r["practice"]):
            return f"IN PROGRESS: {r['number']:02d} {r['title'].upper()}"
    for r in records:
        if not r["theory"] and not r["practice"]:
            return f"NEXT UP: {r['number']:02d} {r['title'].upper()}"
    return "ALL MODULES COMPLETED"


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
    """Draw a rounded rectangle card with crisp corners."""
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


def draw_tech_grid(ax, x0: float, y0: float, x1: float, y1: float) -> None:
    """Render a subtle dot-matrix telemetry grid inside the dashboard shell."""
    xs = np.arange(x0, x1, 0.35)
    ys = np.arange(y0, y1, 0.35)
    gx, gy = np.meshgrid(xs, ys)
    ax.scatter(
        gx.ravel(),
        gy.ravel(),
        s=1.4,
        color="#1C2545",
        alpha=0.55,
        linewidths=0,
        zorder=1,
    )


def draw_gradient_bar(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    completed_ratio: float,
    in_progress_ratio: float,
) -> None:
    """Draw a rounded progress bar with a cyan-violet-pink gradient fill and milestone ticks."""
    track = rounded_card(ax, x, y, w, h, PALETTE["track"], radius=h / 2, zorder=3)

    if completed_ratio > 0:
        fill_w = max(w * completed_ratio, h)
        cmap = LinearSegmentedColormap.from_list(
            "genz_grad", [PALETTE["cyan"], PALETTE["violet"], PALETTE["pink"]]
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
        fill_clip = rounded_card(
            ax, x, y, fill_w, h, "none", radius=h / 2, zorder=4
        )
        im.set_clip_path(fill_clip)

    if in_progress_ratio > 0:
        start_x = x + w * completed_ratio
        prog_w = max(w * in_progress_ratio, h * 0.6)
        prog_patch = rounded_card(
            ax, start_x, y, prog_w, h, PALETTE["pink"], radius=h / 2, zorder=3.5
        )
        prog_patch.set_clip_path(track)

    # Milestone tick lines & labels
    for pct in (0, 25, 50, 75, 100):
        tx = x + w * (pct / 100.0)
        if 0 < pct < 100:
            ax.plot(
                [tx, tx],
                [y, y + h],
                color=PALETTE["shell"],
                linewidth=1.0,
                alpha=0.8,
                zorder=5,
            )
        ha = "left" if pct == 0 else ("right" if pct == 100 else "center")
        ax.text(
            tx,
            y - 0.17,
            f"{pct}%",
            color=PALETTE["dim"],
            fontsize=7.3,
            fontweight="bold",
            ha=ha,
            va="center",
            zorder=5,
        )


def draw_kpi_card(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    value: int,
    subtitle: str,
    accent: str,
    accent_bg: str,
) -> None:
    """Render a technical KPI metric card with top accent bar and status badge."""
    rounded_card(
        ax,
        x,
        y,
        w,
        h,
        PALETTE["card"],
        radius=0.14,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    # Top accent bar
    rounded_card(ax, x + 0.16, y + h - 0.06, w - 0.32, 0.04, accent, radius=0.02, zorder=3)
    # Status pill dot
    ax.scatter([x + 0.24], [y + h - 0.26], s=26, color=accent, zorder=4)
    ax.text(
        x + 0.38,
        y + h - 0.26,
        title,
        color=PALETTE["muted"],
        fontsize=7.6,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    # Big tabular value
    ax.text(
        x + 0.20,
        y + 0.50,
        f"{value:02d}",
        color=PALETTE["text"],
        fontsize=24,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    # Sub-badge on bottom
    rounded_card(ax, x + 0.18, y + 0.13, w - 0.36, 0.22, accent_bg, radius=0.07, zorder=3)
    ax.text(
        x + 0.26,
        y + 0.24,
        subtitle,
        color=accent,
        fontsize=7.1,
        fontweight="bold",
        va="center",
        zorder=4,
    )


def draw_module_matrix(ax, records: list[dict], x: float, y: float, w: float, h: float) -> None:
    """Render a 16-node curriculum status strip showing each topic's completion state."""
    rounded_card(
        ax,
        x,
        y,
        w,
        h,
        PALETTE["card"],
        radius=0.14,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    ax.text(
        x + 0.20,
        y + h - 0.17,
        "CURRICULUM MATRIX [01-16]",
        color=PALETTE["muted"],
        fontsize=7.4,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        x + w - 0.20,
        y + h - 0.17,
        "T = THEORY   •   P = PRACTICE",
        color=PALETTE["dim"],
        fontsize=6.9,
        fontweight="bold",
        ha="right",
        va="center",
        zorder=4,
    )

    n = len(records)
    pad_x = 0.20
    gap = 0.08
    node_w = (w - 2 * pad_x - (n - 1) * gap) / n
    node_h = 0.33
    node_y = y + 0.12

    for idx, rec in enumerate(records):
        nx = x + pad_x + idx * (node_w + gap)
        if rec["theory"] and rec["practice"]:
            fill, edge, txt = PALETTE["cyan_bg"], PALETTE["cyan"], PALETTE["cyan"]
        elif rec["theory"] or rec["practice"]:
            fill, edge, txt = PALETTE["pink_bg"], PALETTE["pink"], PALETTE["pink"]
        else:
            fill, edge, txt = PALETTE["card_alt"], PALETTE["border"], PALETTE["dim"]

        rounded_card(
            ax, nx, node_y, node_w, node_h, fill, radius=0.07, edgecolor=edge, linewidth=0.9, zorder=3
        )
        ax.text(
            nx + node_w / 2,
            node_y + node_h / 2,
            f"{rec['number']:02d}",
            color=txt,
            fontsize=7.6,
            fontweight="bold",
            ha="center",
            va="center",
            zorder=4,
        )


def create_dashboard_chart(records: list[dict]) -> None:
    """Generate the landscape Gen-Z technical telemetry dashboard as progress.png."""
    total, completed, in_progress, upcoming = progress_counts(records)
    percent = (completed / total * 100) if total else 0.0

    plt.rcParams["font.family"] = "DejaVu Sans"
    fig = plt.figure(figsize=(14, 6.8), dpi=200, facecolor=PALETTE["canvas"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    ax.set_facecolor(PALETTE["canvas"])

    # Outer dashboard shell
    rounded_card(
        ax,
        0.24,
        0.24,
        13.52,
        6.32,
        PALETTE["shell"],
        radius=0.24,
        edgecolor=PALETTE["border_bright"],
        linewidth=1.15,
        zorder=1,
    )
    draw_tech_grid(ax, 0.55, 0.55, 13.50, 6.25)

    # Header section
    ax.scatter([0.68], [6.08], s=32, color=PALETTE["cyan"], zorder=4)
    ax.text(
        0.84,
        6.08,
        "SYS // LEARNING TELEMETRY",
        color=PALETTE["cyan"],
        fontsize=8.2,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        0.64,
        5.72,
        "PYTHON LOGIC BUILDING",
        color=PALETTE["text"],
        fontsize=19,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        4.60,
        5.72,
        "// PROGRESS HUB",
        color=PALETTE["violet"],
        fontsize=19,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        0.65,
        5.38,
        "STRUCTURED PROBLEM-SOLVING   •   THEORY + PRACTICE PIPELINE",
        color=PALETTE["muted"],
        fontsize=8.2,
        fontweight="bold",
        va="center",
        zorder=4,
    )

    # Top-right status pills
    rounded_card(
        ax,
        10.35,
        5.62,
        1.55,
        0.44,
        PALETTE["card"],
        radius=0.12,
        edgecolor=PALETTE["border_bright"],
        linewidth=0.9,
        zorder=3,
    )
    ax.text(
        11.125,
        5.84,
        f"{total:02d} MODULES",
        color=PALETTE["text"],
        fontsize=8.0,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=4,
    )

    rounded_card(
        ax,
        12.02,
        5.62,
        1.34,
        0.44,
        PALETTE["cyan_bg"],
        radius=0.12,
        edgecolor=PALETTE["cyan"],
        linewidth=0.9,
        zorder=3,
    )
    ax.text(
        12.69,
        5.84,
        "● ACTIVE",
        color=PALETTE["cyan"],
        fontsize=8.0,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=4,
    )

    # Header divider
    ax.plot([0.64, 3.2], [5.14, 5.14], color=PALETTE["cyan"], linewidth=2.0, solid_capstyle="round", zorder=3)
    ax.plot([3.26, 4.6], [5.14, 5.14], color=PALETTE["violet"], linewidth=2.0, solid_capstyle="round", zorder=3)
    ax.plot([4.66, 13.36], [5.14, 5.14], color=PALETTE["border"], linewidth=1.0, zorder=3)

    # Left column card: Progress Ring
    rounded_card(
        ax,
        0.64,
        0.92,
        3.62,
        3.98,
        PALETTE["card"],
        radius=0.18,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    ax.text(
        2.45,
        4.60,
        "OVERALL COMPLETION",
        color=PALETTE["muted"],
        fontsize=8.0,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=4,
    )

    # Donut axes positioned inside left card
    donut_ax = fig.add_axes([0.075, 0.245, 0.20, 0.39])
    donut_ax.set_facecolor(PALETTE["card"])
    values = [completed, in_progress, upcoming]
    colors = [PALETTE["cyan"], PALETTE["pink"], PALETTE["track"]]
    if sum(values):
        donut_ax.pie(
            values,
            colors=colors,
            startangle=90,
            counterclock=False,
            wedgeprops={"width": 0.23, "edgecolor": PALETTE["card"], "linewidth": 2.5},
        )
    else:
        donut_ax.pie(
            [1],
            colors=[PALETTE["track"]],
            wedgeprops={"width": 0.23, "edgecolor": PALETTE["card"], "linewidth": 2.5},
        )
    donut_ax.text(
        0,
        0.10,
        f"{round(percent + 1e-9, 1):.1f}%",
        ha="center",
        va="center",
        fontsize=21,
        fontweight="bold",
        color=PALETTE["text"],
    )
    donut_ax.text(
        0,
        -0.17,
        "COMPLETE",
        ha="center",
        va="center",
        fontsize=7.6,
        fontweight="bold",
        color=PALETTE["cyan"],
    )
    donut_ax.text(
        0,
        -0.36,
        f"{completed}/{total} TOPICS",
        ha="center",
        va="center",
        fontsize=6.8,
        fontweight="bold",
        color=PALETTE["dim"],
    )
    donut_ax.set(aspect="equal")
    donut_ax.axis("off")

    # Legend cleanly inside bottom of left card
    legend_items = [
        (PALETTE["cyan"], "Done"),
        (PALETTE["pink"], "Active"),
        (PALETTE["track"], "Queued"),
    ]
    for (col, lbl), lx in zip(legend_items, [1.00, 2.05, 3.10]):
        ax.scatter([lx], [1.26], s=32, color=col, edgecolors=PALETTE["border_bright"], linewidths=0.5, zorder=4)
        ax.text(lx + 0.12, 1.26, lbl, color=PALETTE["muted"], fontsize=7.6, fontweight="bold", va="center", zorder=4)

    # Right top card: Execution Progress & Gradient Bar
    rounded_card(
        ax,
        4.52,
        3.40,
        8.84,
        1.50,
        PALETTE["card"],
        radius=0.16,
        edgecolor=PALETTE["border"],
        linewidth=1.0,
        zorder=2,
    )
    ax.text(
        4.76,
        4.64,
        "EXECUTION MILESTONE",
        color=PALETTE["cyan"],
        fontsize=7.8,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        13.12,
        4.64,
        next_focus_topic(records),
        color=PALETTE["violet"],
        fontsize=7.5,
        fontweight="bold",
        ha="right",
        va="center",
        zorder=4,
    )

    ax.text(
        4.74,
        4.20,
        f"{completed:02d}",
        color=PALETTE["text"],
        fontsize=28,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        5.42,
        4.17,
        f"/ {total:02d}",
        color=PALETTE["dim"],
        fontsize=17,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        6.22,
        4.18,
        "TOPICS MASTERED",
        color=PALETTE["muted"],
        fontsize=8.6,
        fontweight="bold",
        va="center",
        zorder=4,
    )

    draw_gradient_bar(
        ax,
        x=4.76,
        y=3.74,
        w=8.36,
        h=0.20,
        completed_ratio=(completed / total) if total else 0.0,
        in_progress_ratio=(in_progress / total) if total else 0.0,
    )

    # Right middle: 3 KPI metric cards
    kpi_specs = [
        ("COMPLETED", completed, "Theory + Practice", PALETTE["cyan"], PALETTE["cyan_bg"]),
        ("IN PROGRESS", in_progress, "Single Notebook", PALETTE["pink"], PALETTE["pink_bg"]),
        ("UPCOMING", upcoming, "Queued Modules", PALETTE["violet"], PALETTE["violet_bg"]),
    ]
    card_w = 2.78
    card_gap = 0.25
    for idx, (title, val, sub, acc, acc_bg) in enumerate(kpi_specs):
        cx = 4.52 + idx * (card_w + card_gap)
        draw_kpi_card(ax, cx, 1.88, card_w, 1.32, title, val, sub, acc, acc_bg)

    # Right bottom: 16-Module Status Matrix
    draw_module_matrix(ax, records, 4.52, 0.92, 8.84, 0.78)

    # Footer bar
    ax.text(
        0.64,
        0.54,
        "AUTO-TRACKED FROM THEORY/ & PRACTICE/ NOTEBOOKS",
        color=PALETTE["dim"],
        fontsize=7.4,
        fontweight="bold",
        va="center",
        zorder=4,
    )
    ax.text(
        13.36,
        0.54,
        "GITHUB ACTIONS  •  MATPLOTLIB TELEMETRY",
        color=PALETTE["dim"],
        fontsize=7.4,
        fontweight="bold",
        ha="right",
        va="center",
        zorder=4,
    )

    fig.savefig(CHART, dpi=200, facecolor=PALETTE["canvas"], bbox_inches="tight", pad_inches=0.04)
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
