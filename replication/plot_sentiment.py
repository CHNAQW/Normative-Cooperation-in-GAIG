"""Draw the nine Figure 2 panels using the public topic-level calculations."""

from textwrap import fill


def draw_figure(records, path):
    try:
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        from matplotlib.lines import Line2D
    except ImportError as exc:
        raise ImportError("Install matplotlib to use --plot, or omit --plot to generate the CSVs.") from exc

    order = ("China", "EU", "US", "Canada", "UNGA", "UNESCO")
    fig = Figure(figsize=(12, 9))
    FigureCanvasAgg(fig)
    axes = fig.subplots(3, 3, sharex=True)
    colors = {"range": "#dba35f", "mean": "#252525", "weighted": "#176980"}
    for panel, ax in enumerate(axes.flat, 1):
        rows = sorted((r for r in records if r["figure2_panel"] == str(panel)),
                      key=lambda r: order.index(r["actor"]))
        ax.axvline(0, color="#888888", linewidth=0.8, zorder=0)
        for y, row in enumerate(rows):
            low, high = float(row["negative_extreme"]), float(row["positive_extreme"])
            ax.hlines(y, low, high, color=colors["range"], linewidth=5, zorder=1)
            ax.plot([low, high], [y, y], "|", color="#81643d", markersize=8)
            ax.plot(float(row["category_mean"]), y, "x", color=colors["mean"], markersize=6)
            ax.plot(float(row["figure_triangle_x10"]), y, "^", color=colors["weighted"],
                    markerfacecolor="white", markersize=6)
        title = fill(rows[0]["category_en"], width=29)
        ax.set_title(f"2-{panel}  {title}", loc="left", fontsize=11)
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r["actor"] for r in rows], fontsize=9)
        ax.set_ylim(len(rows) - 0.5, -0.5)
        ax.set_xlim(-1.05, 1.05)
        ax.set_xticks([-1, -0.5, 0, 0.5, 1])
        ax.tick_params(axis="both", length=0, labelsize=9)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#e3e3e3", linewidth=0.7)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)

    fig.suptitle("Sentiment by actor and topic category", fontsize=16, y=0.97)
    handles = [
        Line2D([], [], color=colors["range"], linewidth=5, label="Published topic extrema"),
        Line2D([], [], color=colors["mean"], marker="x", linestyle="", label="Category mean"),
        Line2D([], [], color=colors["weighted"], marker="^", markerfacecolor="white",
               linestyle="", label="Weighted category mean × 10"),
    ]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.04),
               ncol=3, frameon=False)
    fig.text(0.5, 0.022, "Calculated from the published topic tables and Table 5 membership.",
             ha="center", fontsize=9)
    fig.subplots_adjust(left=0.075, right=0.98, top=0.90, bottom=0.12, hspace=0.6, wspace=0.33)
    fig.savefig(path, dpi=180)
