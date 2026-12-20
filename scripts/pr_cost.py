"""Which pull requests cost the most reviewer back-and-forth, and what they have in common.

    uv run python scripts/pr_cost.py fetch monarch-initiative/dismech --days 90
    uv run python scripts/pr_cost.py report monarch-initiative/dismech ai4curation/ai-gene-review
    just pr-cost                      # both, for the repositories in the committed report

`fetch` reads a repository's pull requests (GraphQL) and the runs of its
agent workflows (REST) through `gh` into a local cache (.cache/pr-cost/, not
committed); a rerun fetches only what changed. `report` turns the cache into
one row per pull request (scripts/prcost/features.py) and writes a Markdown
report with charts (scripts/prcost/report.py). It works on any Mech, or any
repository whose agents open and review pull requests. No model is called.
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path
from typing import Annotated

import typer

sys.path.insert(0, str(Path(__file__).resolve().parent))

from prcost import features, fetch, report  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "pr-cost"
OUT = ROOT / "analysis" / "pr-cost"
REPOS = ["ai4curation/ai-gene-review", "monarch-initiative/dismech"]
# The workflows whose runs are agent spend: mechmaker's Claude, Review and
# Post-review, and the names older Mechs gave them.
WORKFLOWS = r"^(claude( code)?( review)?|review|post[- ]review( agent)?)$"

# The matched window for comparing models: from here on gpt-rosalind-5.5 and
# claude-opus-5.5 both wrote ai-gene-review PRs, under the reviewer's stricter
# mid-November rules.
MATCHED_SINCE = "2026-11-20"
# Model pairs compared cell by cell (same week, same task class): the choice
# ai-gene-review faces for its Codex sessions, and Codex against Claude.
PAIRS = ["gpt-6,gpt-rosalind-5.5", "gpt-rosalind-5.5,claude-opus-5.5"]

app = typer.Typer(help=__doc__, no_args_is_help=True, add_completion=False)

Repos = Annotated[list[str] | None, typer.Argument(help="owner/name; default: aigr and dismech")]
Days = Annotated[int, typer.Option(help="Pull requests opened in the last this many days")]
Cache = Annotated[Path, typer.Option(help="Cache folder")]


def since_days(days: int) -> dt.datetime:
    return dt.datetime.now(dt.UTC) - dt.timedelta(days=days)


@app.command("fetch")
def fetch_cmd(
    repos: Repos = None,
    days: Days = 90,
    cache: Cache = CACHE,
    workflows: Annotated[str, typer.Option(help="Regex for agent workflow names")] = WORKFLOWS,
    runs: Annotated[bool, typer.Option(help="Also fetch the agent workflows' runs")] = True,
    history: Annotated[
        bool, typer.Option(help="Also read the model stated in history records of PRs no trailer attributes")
    ] = True,
) -> None:
    """Fetch pull requests (and agent workflow runs, and history records' models) into the cache."""
    since = since_days(days)
    for repo in repos or REPOS:
        n = fetch.fetch_prs(repo, cache, since)
        typer.echo(f"{repo}: {n} pull requests fetched")
        if runs:
            typer.echo(f"{repo}: {fetch.fetch_runs(repo, cache, since, workflows)} runs fetched")
        if history:
            typer.echo(f"{repo}: {fetch.fetch_history(repo, cache, since)} history records read")


@app.command("report")
def report_cmd(
    repos: Repos = None,
    days: Days = 90,
    cache: Cache = CACHE,
    out: Annotated[Path, typer.Option(help="Folder for the report and its charts")] = OUT,
    top: Annotated[int, typer.Option(help="How many of the costliest PRs to list, per repository")] = 15,
    matched_since: Annotated[
        str, typer.Option(help="Compare models again on PRs opened from this date (YYYY-MM-DD); '' for none")
    ] = MATCHED_SINCE,
    pair: Annotated[
        list[str] | None, typer.Option(help="Two models to compare cell by cell, as A,B; repeatable")
    ] = None,
) -> None:
    """Write the report from the cache: one row per pull request, stats and charts."""
    since = since_days(days)
    table = features.table(cache, repos or REPOS, since)
    matched = dt.datetime.fromisoformat(matched_since).replace(tzinfo=dt.UTC) if matched_since else None
    pairs = [tuple(p.split(",", 1)) for p in (pair or PAIRS)]
    path = report.write(table, out, since=since, top=top, matched_since=matched, pairs=pairs)
    typer.echo(f"{len(table)} pull requests; report in {path}")


@app.command("table")
def table_cmd(
    dest: Annotated[Path, typer.Argument(help="Parquet file to write")],
    repos: Repos = None,
    days: Days = 90,
    cache: Cache = CACHE,
) -> None:
    """Write the per-pull-request table (measures and features) to Parquet, to explore."""
    table = features.table(cache, repos or REPOS, since_days(days))
    table.to_parquet(dest)
    typer.echo(f"{len(table)} rows to {dest}")


if __name__ == "__main__":
    app()
