"""Figures for the README and notebooks: one style, one palette, light surface (static PNG)."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Reference palette, light mode (chart surface #ffffff)
SURFACE, INK, INK2 = "#ffffff", "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
SLOTS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
BLUE, ORANGE, AQUA, RED = SLOTS[0], SLOTS[1], SLOTS[2], SLOTS[7]
BLUE_LIGHT, BLUE_DARK = "#84b9f3", "#1757ac"  # ramp steps 250 and 600: two shades of one hue
DE_EMPHASIS = AXIS
NEUTRAL = "#efefef"  # diverging midpoint
SEQUENTIAL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

FIG_DIR = Path(__file__).resolve().parents[2] / "reports" / "figures"


def use_style() -> None:
    mpl.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "figure.dpi": 110,
            "savefig.dpi": 200,
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
            "font.size": 9.5,
            "text.color": INK,
            "axes.labelcolor": INK2,
            "axes.edgecolor": AXIS,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlelocation": "left",
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.titlecolor": INK,
            "axes.titlepad": 10,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.6,
            "grid.linestyle": "-",
            "axes.axisbelow": True,
            "xtick.color": INK2,
            "ytick.color": INK2,
            "xtick.labelcolor": INK2,
            "ytick.labelcolor": INK2,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "legend.frameon": False,
            "legend.fontsize": 9,
            "lines.linewidth": 1.5,
        }
    )


def _title(ax, title: str, subtitle: str | None = None) -> None:
    ax.set_title(title, pad=24 if subtitle else 10)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, color=INK2, fontsize=9, va="bottom")


def _refline(ax, y: float, label: str, horizontal: bool = True) -> None:
    kw = {"color": INK2, "linewidth": 1.1, "linestyle": (0, (4.5, 3)), "zorder": 2}
    if horizontal:
        ax.axhline(y, **kw)
        ax.text(1.0, y, f" {label}", transform=ax.get_yaxis_transform(), color=INK2, fontsize=8.5, va="center", ha="left")
    else:
        ax.axvline(y, **kw)
        ax.text(y, 0.995, f"  {label}", transform=ax.get_xaxis_transform(), color=INK2, fontsize=8.5, va="top", ha="left")


def save(fig, name: str) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / name
    fig.savefig(path, bbox_inches="tight")
    return path


def _money(x: float, _pos=None) -> str:
    if abs(x) >= 1e6:
        return f"{x / 1e6:.1f}M"
    if abs(x) >= 1e3:
        return f"{x / 1e3:.0f}K"
    return f"{x:.0f}"


# ------------------------------------------------------------------------------------------
def provenance(by_year_source: pd.DataFrame, budget: pd.Series, labels: dict[str, str], annotate: tuple[int, ...] = (2021, 2022)):
    """Stacked annual sales by source of the order lines, with the year's budget as a dash and sales/budget for ``annotate``."""
    use_style()
    fig, ax = plt.subplots(figsize=(9, 4.6))
    years = by_year_source.index.to_numpy()
    bottom = np.zeros(len(years))
    for color, src in zip([BLUE, ORANGE, AQUA], by_year_source.columns):
        vals = by_year_source[src].to_numpy()
        ax.bar(years, vals, bottom=bottom, width=0.5, color=color, edgecolor=SURFACE, linewidth=1.2, label=labels[src], zorder=3)
        bottom += vals
    ax.hlines(budget.reindex(years), years - 0.36, years + 0.36, color=INK, linewidth=1.6, linestyles=(0, (3, 2)), zorder=4, label="Budget")
    for y in annotate:
        total = bottom[years == y][0]
        ax.text(
            y, max(total, budget.loc[y]) + 30_000, f"{total / budget.loc[y]:.0%}\nof budget", ha="center", va="bottom", fontsize=8.5, color=INK, linespacing=1.1
        )
    ax.set_xticks(years)
    ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(_money))
    ax.set_ylim(0, 1.5e6)
    ax.grid(axis="x", visible=False)
    handles, names = ax.get_legend_handles_labels()
    order = [names.index(labels[src]) for src in by_year_source.columns] + [names.index("Budget")]
    ax.legend([handles[i] for i in order], [names[i] for i in order], loc="upper center", bbox_to_anchor=(0.5, -0.08), ncols=2)
    _title(ax, "Annual sales: three copies of one sample dataset", "Sales by year and by where the order lines come from; dashes mark each year's budget")
    return fig


def recency_by_segment(team_med: pd.Series, fixed_med: pd.Series, overall: float):
    """Dumbbell: median days since last order per segment, as labelled by the team vs. corrected."""
    use_style()
    order = list(team_med.index)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    y = np.arange(len(order))[::-1]
    a, b = team_med.reindex(order).to_numpy(), fixed_med.reindex(order).to_numpy()
    ax.hlines(y, np.minimum(a, b), np.maximum(a, b), color=AXIS, linewidth=1.5, zorder=2)
    ax.scatter(a, y, s=60, color=BLUE_LIGHT, edgecolor=SURFACE, linewidth=1.2, zorder=3, label="Team's labels (Customer.csv)")
    ax.scatter(b, y, s=60, color=BLUE_DARK, edgecolor=SURFACE, linewidth=1.2, zorder=4, label="Recency scored the right way round")
    for yi, ai, bi in zip(y, a, b):
        ax.annotate(f"{ai:.0f}", (ai, yi), xytext=(0, 6), textcoords="offset points", ha="center", va="bottom", fontsize=8, color=INK2)
        ax.annotate(f"{bi:.0f}", (bi, yi), xytext=(0, 6), textcoords="offset points", ha="center", va="bottom", fontsize=8, color=INK2)
    ax.set_yticks(y, order)
    ax.set_ylim(-0.6, len(order) + 0.2)
    ax.set_xlabel("Median days since last order (as of 5 Jan 2025)")
    ax.set_xlim(0, max(a.max(), b.max()) * 1.08)
    ax.grid(axis="y", visible=False)
    _refline(ax, overall, f"all customers: {overall:.0f} days", horizontal=False)
    ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.93))
    _title(
        ax,
        "The team's RFM segments run backwards on recency",
        "Segments ordered from best to worst; the segment map assumes R = 5 is the most recent customers",
    )
    return fig


def discount_margin(profile: pd.DataFrame):
    """Profit margin at each discount level: blue above zero, red below."""
    use_style()
    fig, ax = plt.subplots(figsize=(9, 4.4))
    x = np.arange(len(profile))
    m = profile["margin"].to_numpy() * 100
    ax.bar(x, m, width=0.45, color=np.where(m >= 0, BLUE, RED), zorder=3)
    for xi, mi in zip(x, m):
        ax.text(xi, mi + (1.5 if mi >= 0 else -1.5), f"{mi:.0f}%", ha="center", va="bottom" if mi >= 0 else "top", fontsize=8.5, color=INK)
    ax.axhline(0, color=AXIS, linewidth=0.8, zorder=2)
    ax.set_xticks(x, [f"{d:.0%}" for d in profile.index])
    ax.set_xlabel("Discount on the order line")
    ax.set_ylabel("Profit margin")
    ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_ylim(min(m.min() * 1.2, -10), max(m.max() * 1.25, 10))
    ax.grid(axis="x", visible=False)
    _title(ax, "Every discount of 30% or more loses money", "Profit / sales of the order lines at each discount level, 2014-2024")
    return fig


def basket_count_vs_lift(pairs: pd.DataFrame, top_n: int = 10):
    """Each pair of sub-categories: how many orders contain both (what the heatmap shows) vs. lift."""
    use_style()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    top = pairs.nlargest(top_n, "n_ab")
    rest = pairs.drop(top.index)
    sig = pairs[pairs["q"] < 0.05]
    ax.scatter(rest["n_ab"], rest["lift"], s=36, color=DE_EMPHASIS, edgecolor=SURFACE, linewidth=0.8, zorder=3, label="Other pairs")
    ax.scatter(
        top["n_ab"], top["lift"], s=60, color=BLUE, edgecolor=SURFACE, linewidth=1.2, zorder=4, label=f"The {top_n} darkest cells of the dashboard's heatmap"
    )
    ax.scatter(sig["n_ab"], sig["lift"], s=150, facecolor="none", edgecolor=INK, linewidth=1.0, zorder=5, label="Lift differs from 1 (FDR q < 0.05)")
    first = top.iloc[0]
    ax.annotate(f"{first.a} + {first.b}", (first.n_ab, first.lift), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=8.5, color=INK)
    for row in sig.itertuples():
        ax.annotate(
            f"{row.a} + {row.b}: lift {row.lift:.2f}",
            (row.n_ab, row.lift),
            xytext=(0, -16),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=8.5,
            color=INK,
        )
    high = pairs.loc[pairs["lift"].idxmax()]
    ax.annotate(
        f"{high.a} + {high.b}: {high.n_ab} orders",
        (high.n_ab, high.lift),
        xytext=(8, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=8.5,
        color=INK,
    )
    _refline(ax, 1.0, "lift = 1: as often as chance")
    ax.set_xlabel("Orders containing both sub-categories (2014-2017, each order once)")
    ax.set_ylabel("Lift")
    ax.legend(loc="upper right")
    _title(
        ax,
        "The most frequent pairs are bought together no more often than chance",
        "Raw co-occurrence tracks how popular each sub-category is; lift removes that",
    )
    return fig


def return_shares(test: pd.DataFrame):
    """Observed share of each sub-category's lines returned, inside its permutation range."""
    use_style()
    test = test.sort_values("observed")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    y = np.arange(len(test))
    ax.hlines(y, test["lo"] * 100, test["hi"] * 100, color=BLUE_LIGHT, linewidth=5, zorder=2, label="95% range if returns ignored the sub-category")
    ax.scatter(test["observed"] * 100, y, s=45, color=BLUE_DARK, edgecolor=SURFACE, linewidth=1, zorder=3, label="Observed")
    ax.set_yticks(y, test.index)
    ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.set_xlabel("Share of the sub-category's order lines that were returned (2014-2017)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncols=2)
    _title(
        ax,
        "No sub-category is returned more often than its order sizes predict",
        "Ranges: returned flags reshuffled 4,000 times among orders with the same number of lines",
    )
    return fig


# ------------------------------------------------------------------------------------------
def mall_calendar(by_month: pd.Series, by_weekday: pd.Series):
    """Average transactions per day, by month of the year and by weekday (two panels, one series each)."""
    use_style()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.0), gridspec_kw={"width_ratios": [12, 7], "wspace": 0.25})
    for ax, s in [(a1, by_month), (a2, by_weekday)]:
        x = np.arange(len(s))
        ax.bar(x, s.to_numpy(), width=0.5, color=BLUE, zorder=3)
        ax.set_xticks(x, s.index)
        ax.grid(axis="x", visible=False)
        ax.yaxis.set_major_formatter(mpl.ticker.StrMethodFormatter("{x:,.0f}"))
        for i in {int(np.argmax(s.to_numpy())), int(np.argmin(s.to_numpy()))}:
            ax.text(i, s.iloc[i] + s.max() * 0.02, f"{s.iloc[i]:,.0f}", ha="center", va="bottom", fontsize=8.5, color=INK)
    a1.set_ylabel("Transactions per day (average)")
    month_ratio = by_month.max() / by_month.min()
    _title(a1, "Shopping-center traffic is seasonal", f"By month: {by_month.idxmax()} is {month_ratio:.1f} times {by_month.idxmin()}")
    _title(a2, "and peaks at weekends", "By weekday")
    return fig


def mall_counter_revenue(per_counter: pd.DataFrame):
    """Three-year revenue of each counter by size (S/M/L), coloured by whether its vendor is international."""
    use_style()
    sizes = ["S", "M", "L"]
    fig, ax = plt.subplots(figsize=(9, 4.4))
    rng = np.random.default_rng(0)
    groups = [(False, BLUE, "Domestic vendor"), (True, ORANGE, "International vendor")]
    for i, size in enumerate(sizes):
        for intl, color, label in groups:
            cell = per_counter[(per_counter["counter_size"] == size) & (per_counter["is_international"] == intl)]
            v = cell["revenue"].to_numpy() / 1e6
            ax.scatter(i + rng.uniform(-0.13, 0.13, len(v)), v, s=36, color=color, edgecolor=SURFACE, linewidth=0.8, zorder=3, label=label if i == 0 else None)
            ax.text(i + 0.19, np.median(v), f"{np.median(v):.1f}M ({len(v)})", va="center", fontsize=8.5, color=INK2)
    ax.set_xticks(range(3), ["Small (S)", "Medium (M)", "Large (L)"])
    ax.set_xlim(-0.5, 2.85)
    ax.set_ylim(0, None)
    ax.set_ylabel("Revenue 2022-2024 (millions)")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left")
    _title(
        ax,
        "A counter's revenue is set by its size and its vendor's origin",
        "Each dot is one of the 200 counters, labelled with the median and the number of counters",
    )
    return fig
