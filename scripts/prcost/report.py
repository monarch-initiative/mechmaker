"""The report: where review cost goes, what costly pull requests share, and the long tail.

Everything here is descriptive: grouped medians and means, how concentrated
the cost is, rank correlations, and one least-squares fit of log cost on the
features together, so that one feature's effect is read with the others held
fixed. Charts are PNGs beside the Markdown.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# The cost measure groups are ranked by, and the others shown beside it.
PRIMARY = "agent_runs"
MEASURES = [
    "agent_runs",
    "agent_run_minutes",
    "claude_jobs",
    "reviews",
    "changes_requested",
    "comments",
    "thread_chars",
    "commits_after_open",
    "hours_open",
]
SIZE = ["files", "additions", "deletions", "new_files", "record_files"]
TOUCHES = [f"touches_{k}" for k in ("record", "schema", "workflow", "code", "docs", "tests")]

INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]


def md_table(df: pd.DataFrame, floatfmt: str = "{:.1f}") -> str:
    """A DataFrame as a GitHub Markdown table.

    >>> print(md_table(pd.DataFrame({"a": [1, 2], "b": [0.25, 3.0]})))
    | a | b |
    |---:|---:|
    | 1 | 0.2 |
    | 2 | 3.0 |
    """

    def cell(v) -> str:
        if isinstance(v, float | np.floating):
            return floatfmt.format(v)
        return str(v).replace("|", "\\|")

    cols = list(df.columns)
    numeric = [pd.api.types.is_numeric_dtype(df[c]) for c in cols]
    lines = ["| " + " | ".join(map(str, cols)) + " |"]
    lines.append("|" + "|".join("---:" if n else "---" for n in numeric) + "|")
    lines += ["| " + " | ".join(cell(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def top_share(values: pd.Series, frac: float = 0.1) -> float:
    """The share of the total held by the top `frac` of rows.

    >>> top_share(pd.Series([1] * 9 + [11]))
    0.55
    """
    s = values.sort_values(ascending=False)
    k = max(1, int(round(len(s) * frac)))
    return round(float(s.iloc[:k].sum() / s.sum()), 3) if s.sum() else 0.0


def overview(t: pd.DataFrame) -> pd.DataFrame:
    """Per repository: how many pull requests, and each measure's median, 90th percentile and total."""
    rows = []
    for repo, g in t.groupby("repo"):
        for m in MEASURES:
            rows.append(
                {
                    "repo": repo,
                    "measure": m,
                    "median": g[m].median(),
                    "p90": g[m].quantile(0.9),
                    "max": g[m].max(),
                    "total": g[m].sum(),
                    "top 10% share": top_share(g[m]),
                }
            )
    return pd.DataFrame(rows)


def grouped(t: pd.DataFrame, by: str, min_n: int = 20) -> pd.DataFrame:
    """Cost by one feature within each repository: count, median and mean of the primary measure,
    and the group's share of its repository's total.

    Repositories differ in cost and in who works on them, so groups are never
    pooled across repositories. Groups with fewer than `min_n` pull requests in
    a repository fold into "(other)".

    >>> t = pd.DataFrame({"repo": "r", "g": ["a"] * 3 + ["b"], **{m: [1, 2, 3, 10] for m in MEASURES}})
    >>> grouped(t, "g", min_n=2)[["repo", "g", "n", "agent_runs median"]].values.tolist()
    [['r', '(other)', 1, 10.0], ['r', 'a', 3, 2.0]]
    """
    counts = t.groupby(["repo", by])[by].transform("size")
    key = t[by].where(counts >= min_n, "(other)").rename(by)
    g = t.groupby([t["repo"], key])
    repo_total = t.groupby("repo")[PRIMARY].sum().clip(lower=1)
    sums = g[PRIMARY].sum()
    out = pd.DataFrame(
        {
            "n": g.size(),
            f"{PRIMARY} median": g[PRIMARY].median(),
            f"{PRIMARY} mean": g[PRIMARY].mean(),
            f"{PRIMARY} p90": g[PRIMARY].quantile(0.9),
            "share of repo total": sums / repo_total.reindex(sums.index.get_level_values(0)).to_numpy(),
            "changes_requested mean": g["changes_requested"].mean(),
            "comments median": g["comments"].median(),
            "commits_after_open median": g["commits_after_open"].median(),
            "hours_open median": g["hours_open"].median(),
        }
    )
    return out.reset_index().sort_values(["repo", f"{PRIMARY} mean"], ascending=[True, False])


def explode_labels(t: pd.DataFrame) -> pd.DataFrame:
    """One row per (pull request, label); unlabelled pull requests get "(none)"."""
    e = t.assign(label=t["labels"].replace("", "(none)").str.split(",")).explode("label")
    return e


def correlations(t: pd.DataFrame) -> pd.DataFrame:
    """Spearman rank correlation of each size and content feature with each cost measure, per repository."""
    cols = SIZE + ["churn"] + TOUCHES
    parts = []
    for repo, g in t.groupby("repo"):
        x = g.assign(churn=g["additions"] + g["deletions"])[cols + MEASURES].astype(float)
        c = x.corr(method="spearman").loc[cols, MEASURES].round(2).reset_index(names="feature")
        parts.append(c.assign(repo=repo)[["repo", "feature", *MEASURES]])
    return pd.concat(parts, ignore_index=True)


def design(t: pd.DataFrame, min_n: int = 30) -> tuple[np.ndarray, list[str]]:
    """The regression's design matrix: an intercept, log size, content flags, and one-hot categories.

    Each category's rare levels fold into its reference level ("other").
    """
    cols = {
        "intercept": np.ones(len(t)),
        "log2(lines changed + 1)": np.log2(t["additions"] + t["deletions"] + 1),
        "log2(files + 1)": np.log2(t["files"] + 1),
        "new_files > 0": (t["new_files"] > 0).astype(float),
        **{c: t[c].astype(float) for c in TOUCHES if 0 < t[c].mean() < 1},
    }
    for cat in ("repo", "agent", "model", "author_type"):
        counts = t[cat].value_counts()
        # The reference level is the commonest named one, so "unknown" gets its own term.
        ref = next(v for v in counts.index if v != "unknown")
        for v in [v for v in counts.index if v != ref and counts[v] >= min_n]:
            cols[f"{cat}={v} (vs {ref})"] = (t[cat] == v).astype(float)
    return np.column_stack(list(cols.values())), list(cols)


def regression(t: pd.DataFrame, y: str = PRIMARY) -> pd.DataFrame:
    """Least squares of log2(y + 1) on the features; each coefficient as a multiplier on (y + 1).

    The standard errors are the classical ones; read them as rough.
    """
    x, names = design(t)
    yv = np.log2(t[y].to_numpy(float) + 1)
    beta, *_ = np.linalg.lstsq(x, yv, rcond=None)
    resid = yv - x @ beta
    dof = max(len(yv) - x.shape[1], 1)
    cov = (resid @ resid / dof) * np.linalg.pinv(x.T @ x)
    se = np.sqrt(np.diag(cov))
    r2 = 1 - (resid @ resid) / (((yv - yv.mean()) ** 2).sum() or 1)
    out = pd.DataFrame(
        {"term": names, "coef (log2)": beta, "se": se, "×(y+1)": 2.0**beta, "t": beta / np.where(se, se, 1)}
    )
    out.attrs["r2"] = round(float(r2), 3)
    return out[out["term"] != "intercept"].sort_values("t", key=abs, ascending=False)


def attribution(t: pd.DataFrame) -> pd.DataFrame:
    """Per repository, the share of pull requests whose agent and model could be named."""
    g = t.groupby("repo")
    return pd.DataFrame(
        {
            "n": g.size(),
            "agent named": g["agent"].apply(lambda s: (s != "unknown").mean()),
            "model named": g["model"].apply(lambda s: (s != "unknown").mean()),
            "from trailer": g["model_source"].apply(lambda s: (s == "trailer").mean()),
            "from text": g["model_source"].apply(lambda s: (s == "text").mean()),
            "from history name": g["model_source"].apply(lambda s: (s == "history").mean()),
        }
    ).reset_index()


def style(ax) -> None:
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def save(fig, path: Path) -> str:
    fig.patch.set_facecolor(SURFACE)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return path.name


def chart_concentration(t: pd.DataFrame, out: Path) -> str:
    """Share of all agent runs against share of pull requests, costliest first: how long the tail is."""
    fig, ax = plt.subplots(figsize=(6.4, 4))
    style(ax)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    for i, (repo, g) in enumerate(t.groupby("repo")):
        s = np.sort(g[PRIMARY].to_numpy())[::-1]
        if s.sum() == 0:
            continue
        x = np.arange(1, len(s) + 1) / len(s) * 100
        ax.plot(x, np.cumsum(s) / s.sum() * 100, color=SERIES[i % 4], linewidth=2, label=repo)
    ax.plot([0, 100], [0, 100], color=MUTED, linewidth=1, linestyle=":", label="equal cost")
    ax.set_xlabel("% of pull requests, costliest first", color=INK)
    ax.set_ylabel(f"% of all {PRIMARY}", color=INK)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("How concentrated agent runs are", color=INK, fontsize=11, loc="left")
    return save(fig, out / "concentration.png")


def chart_by(t: pd.DataFrame, by: str, out: Path, min_n: int = 20) -> str:
    """Mean agent runs per pull request for each level of one feature, with its count."""
    """One panel per repository, on a shared scale."""
    g = grouped(t, by, min_n)
    repos = sorted(g["repo"].unique())
    heights = [len(g[g["repo"] == r]) for r in repos]
    fig, axes = plt.subplots(
        len(repos), 1, figsize=(6.4, 0.36 * sum(heights) + 1.0 * len(repos)), sharex=True,
        gridspec_kw={"height_ratios": heights}, squeeze=False,
    )  # fmt: skip
    top = g[f"{PRIMARY} mean"].max() * 1.4 or 1
    for ax, repo in zip(axes[:, 0], repos, strict=True):
        r = g[g["repo"] == repo].sort_values(f"{PRIMARY} mean")
        style(ax)
        ax.barh(r[by].astype(str), r[f"{PRIMARY} mean"], color=SERIES[0], height=0.6)
        for y, (v, n) in enumerate(zip(r[f"{PRIMARY} mean"], r["n"], strict=True)):
            ax.text(v, y, f"  {v:.1f}  (n={n})", va="center", fontsize=8, color=MUTED)
        ax.set_xlim(0, top)
        ax.set_title(repo, color=INK, fontsize=10, loc="left")
    axes[-1, 0].set_xlabel(f"mean {PRIMARY} per pull request", color=INK)
    fig.suptitle(f"Agent runs by {by}", color=INK, fontsize=11, x=0.02, ha="left")
    return save(fig, out / f"by_{by}.png")


def chart_weekly(t: pd.DataFrame, out: Path) -> str:
    """Mean agent runs per pull request by the week it was opened, per repository."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    style(ax)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    week = t["created"].dt.tz_localize(None).dt.to_period("W").dt.start_time
    for i, (repo, g) in enumerate(t.assign(week=week).groupby("repo")):
        w = g.groupby("week")[PRIMARY].mean()
        ax.plot(w.index, w.values, color=SERIES[i % 4], linewidth=2, marker="o", markersize=4, label=repo)
    ax.set_ylabel(f"mean {PRIMARY} per PR", color=INK)
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("Agent runs per pull request, by week opened", color=INK, fontsize=11, loc="left")
    fig.autofmt_xdate()
    return save(fig, out / "weekly.png")


def long_tail(t: pd.DataFrame, top: int) -> pd.DataFrame:
    cols = ["repo", "pr", "title", "author", "agent", "model", "record_type", "files", "agent_runs",
            "changes_requested", "comments", "commits_after_open", "hours_open"]  # fmt: skip
    """The `top` costliest pull requests of each repository."""
    s = t.sort_values([PRIMARY, "changes_requested", "comments"], ascending=False).groupby("repo").head(top)
    s = s.sort_values(["repo", PRIMARY], ascending=[True, False])
    s = s.assign(pr=[f"[#{n}]({u})" for n, u in zip(s["number"], s["url"], strict=True)],
                 title=s["title"].str.slice(0, 70))  # fmt: skip
    return s[cols]


def write(t: pd.DataFrame, out: Path, since: dt.datetime, top: int = 15) -> Path:
    """Write README.md and its charts into `out`; return the Markdown file."""
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    charts = {
        "concentration": chart_concentration(t, out),
        "weekly": chart_weekly(t, out),
        **{by: chart_by(t, by, out) for by in ("agent", "model", "record_type", "author")},
    }
    reg = regression(t)
    have_runs = t[PRIMARY].sum() > 0
    churn = t["additions"] + t["deletions"]
    size_bins = pd.qcut(churn, 4, duplicates="drop").astype(str)
    sections = [
        "# Review cost of agent-authored pull requests",
        "",
        f"Pull requests opened from {since.date()} to {t['created'].max().date()} in "
        + ", ".join(f"{r} ({n})" for r, n in t["repo"].value_counts().items())
        + ". Regenerate with `just pr-cost`. Headline findings, written by hand: [findings.md](findings.md). "
        "The method is in "
        "[scripts/pr_cost.py](../../scripts/pr_cost.py) and [scripts/prcost/](../../scripts/prcost/).",
        "",
        f"The cost measure throughout is **`{PRIMARY}`**: runs of the agent workflows (review and "
        "`@claude` fixes) that did work on the pull request, skipped runs left out. Each is one model "
        "session, so it is the nearest thing here to spend."
        + ("" if have_runs else " **No runs were fetched, so it is zero: rerun `fetch` with runs.**"),
        "",
        "## Overview",
        "",
        "`top 10% share`: the share of a measure's total held by the costliest tenth of pull requests.",
        "",
        md_table(overview(t)),
        "",
        f"![concentration]({charts['concentration']})",
        "",
        f"![weekly]({charts['weekly']})",
        "",
        "## Rounds of requested changes",
        "",
        "Each review asking for changes is a round the author answers with commits, and each push "
        "is reviewed again. Runs by the number of such rounds (5 and more together):",
        "",
        md_table(grouped(t.assign(rounds=t["changes_requested"].clip(upper=5).astype(str).replace("5", "5+")),
                         "rounds", min_n=1).sort_values(["repo", "rounds"]), "{:.2f}"),  # fmt: skip
        "",
        "## Who wrote it: agent, model, author",
        "",
        "Agent comes from history record names (`...Z-<agent>-<hash>.yaml`), the branch prefix, body "
        "markers and commit trailers; model from `Co-Authored-By` trailers, then model names in the "
        "body and commit messages, then history record names. How much could be named:",
        "",
        md_table(attribution(t), "{:.2f}"),
        "",
        md_table(grouped(t, "agent"), "{:.2f}"),
        "",
        f"![agent]({charts['agent']})",
        "",
        md_table(grouped(t, "model"), "{:.2f}"),
        "",
        f"![model]({charts['model']})",
        "",
        md_table(grouped(t, "author"), "{:.2f}"),
        "",
        f"![author]({charts['author']})",
        "",
        "## What it changed",
        "",
        "By record type (the most-changed record folder; `(none)` touches no record):",
        "",
        md_table(grouped(t, "record_type"), "{:.2f}"),
        "",
        f"![record_type]({charts['record_type']})",
        "",
        "By the kind of file most changed (support files such as history records left out):",
        "",
        md_table(grouped(t, "main_kind", min_n=5), "{:.2f}"),
        "",
        "By size (lines added plus deleted, in quartiles):",
        "",
        md_table(grouped(t.assign(lines_changed=size_bins), "lines_changed", min_n=1), "{:.2f}"),
        "",
        "By whether the pull request adds a file (a new record, usually) or only modifies:",
        "",
        md_table(grouped(t.assign(adds_files=t["new_files"] > 0), "adds_files", min_n=1), "{:.2f}"),
        "",
        "By label (a pull request with several labels counts in each):",
        "",
        md_table(grouped(explode_labels(t), "label"), "{:.2f}"),
        "",
        "By branch prefix:",
        "",
        md_table(grouped(t, "branch_prefix"), "{:.2f}"),
        "",
        "## Rank correlations",
        "",
        "Spearman correlation of size and content with each cost measure (pull requests pooled).",
        "",
        md_table(correlations(t), "{:.2f}"),
        "",
        "## All features together",
        "",
        f"Least squares of log2({PRIMARY} + 1) on the features at once (R² = {reg.attrs['r2']}). "
        "`×(y+1)` is the factor on runs + 1 for one unit of the term (one doubling, for the log2 terms; "
        "being in the group, for the others), the others held fixed. Sorted by |t|.",
        "",
        md_table(reg, "{:.2f}"),
        "",
        f"## The long tail: the {top} costliest pull requests in each repository",
        "",
        md_table(long_tail(t, top)),
        "",
        "## Caveats",
        "",
        "- Runs are matched to a pull request by the pull request the run names, a `Review PR #N` run "
        "title, or (for an `@claude` comment) a unique pull request title; runs on a title shared by "
        "two pull requests are dropped.",
        "- Inline review comments are counted, not measured: `thread_chars` is conversation and "
        "review-summary text only.",
        "- `hours_open` runs to now for open pull requests, so recent ones look shorter.",
        "- Only the first 100 comments, 40 reviews, 100 commits and 100 files of a pull request are read.",
        "",
    ]
    path = out / "README.md"
    path.write_text("\n".join(sections))
    return path
