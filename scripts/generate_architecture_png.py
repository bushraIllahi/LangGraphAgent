"""Generate a visual LangGraph architecture diagram using Matplotlib."""
from pathlib import Path
import matplotlib.pyplot as plt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def arrow(ax, start, end):
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={"arrowstyle": "->", "lw": 1.8, "color": "#374151"},
    )


def box(ax, center, width, height, text, facecolor):
    x, y = center
    patch = plt.Rectangle(
        (x - width / 2, y - height / 2),
        width,
        height,
        facecolor=facecolor,
        edgecolor="#1f2937",
        linewidth=1.5,
    )
    ax.add_patch(patch)
    ax.text(x, y, text, ha="center", va="center", fontsize=10, weight="bold")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    box(ax, (1, 3), 1.2, 0.8, "START", "#dbeafe")
    box(ax, (3.7, 3), 1.8, 1.0, "LLM Node\n(bind_tools)", "#ede9fe")
    box(ax, (6.7, 3), 1.8, 1.0, "ToolNode\n6 tools", "#dcfce7")
    box(ax, (9, 3), 1.2, 0.8, "END", "#fee2e2")

    arrow(ax, (1.6, 3), (2.8, 3))
    arrow(ax, (4.6, 3), (5.8, 3))
    arrow(ax, (7.6, 3), (8.4, 3))
    ax.text(5.15, 3.35, "tool_calls", ha="center", fontsize=9)
    ax.text(8, 3.35, "no tool_calls", ha="center", fontsize=9)

    ax.annotate(
        "",
        xy=(3.7, 3.8),
        xytext=(6.7, 3.8),
        arrowprops={"arrowstyle": "->", "lw": 1.8, "color": "#374151",
                    "connectionstyle": "arc3,rad=-0.35"},
    )
    ax.text(5.2, 4.75, "ToolMessages -> state -> LLM", ha="center", fontsize=9)

    tool_names = [
        "Wikipedia", "Calculator", "Citation",
        "Plot", "Summarizer", "CSV",
    ]
    for i, name in enumerate(tool_names):
        x = 2.0 + i * 1.6
        box(ax, (x, 1), 1.35, 0.65, name, "#fef3c7")
        ax.plot([6.7, x], [2.5, 1.35], color="#9ca3af", linewidth=1)

    fig.suptitle("LangGraph Agent Architecture", fontsize=15, weight="bold")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "langgraph_architecture.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(OUTPUT_DIR / "langgraph_architecture.png")


if __name__ == "__main__":
    main()
