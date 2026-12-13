"""scripts/pr_cost.py: the review-cost analysis of agent-authored pull requests. No network."""

from __future__ import annotations

import datetime as dt
import doctest
import json
import sys
from pathlib import Path

import pandas as pd
import pytest
from typer.testing import CliRunner

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import pr_cost  # noqa: E402
from prcost import features, fetch, report  # noqa: E402

NOW = dt.datetime(2026, 12, 13, tzinfo=dt.UTC)
REPO = "example-org/examplemech"


def pr_node(number: int, created: str = "2026-12-01T00:00:00Z", **over) -> dict:
    """A pull request as the GraphQL query returns it: a Claude-written record edit, reviewed twice."""
    node = {
        "number": number,
        "title": f"Add phenotypes to disease {number}",
        "url": f"https://github.com/{REPO}/pull/{number}",
        "state": "MERGED",
        "isDraft": False,
        "createdAt": created,
        "updatedAt": "2026-12-02T00:00:00Z",
        "closedAt": "2026-12-01T12:00:00Z",
        "mergedAt": "2026-12-01T12:00:00Z",
        "additions": 40,
        "deletions": 2,
        "changedFiles": 3,
        "headRefName": f"claude/disease-{number}",
        "body": "Adds phenotypes.\n\n_Generated with [Claude Code](https://claude.ai/code)_",
        "author": {"login": "curator", "__typename": "User"},
        "labels": {"nodes": [{"name": "curation"}]},
        "comments": {
            "totalCount": 3,
            "nodes": [
                {"author": {"login": "reviewer", "__typename": "Bot"}, "createdAt": created,
                 "body": "**Claude finished @curator's task in 1m 30s** —— [View job](x)\n\nFix it."},
                {"author": {"login": "curator", "__typename": "User"}, "createdAt": created,
                 "body": "Addressed in abc123."},
                {"author": {"login": "reviewer", "__typename": "Bot"}, "createdAt": created,
                 "body": "**Claude finished @curator's task in 45s** —— approved."},
            ],
        },  # fmt: skip
        "reviews": {
            "totalCount": 2,
            "nodes": [
                {"author": {"login": "reviewer"}, "state": "CHANGES_REQUESTED", "submittedAt": created,
                 "body": "Fix the frequency.", "comments": {"totalCount": 2}},
                {"author": {"login": "reviewer"}, "state": "APPROVED", "submittedAt": created,
                 "body": "Good.", "comments": {"totalCount": 0}},
            ],
        },  # fmt: skip
        "commits": {
            "totalCount": 2,
            "nodes": [
                {"commit": {"committedDate": "2026-11-30T23:00:00Z",
                            "message": "Add\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>",
                            "author": {"name": "Claude", "email": "noreply@anthropic.com", "user": None}}},
                {"commit": {"committedDate": "2026-12-01T03:00:00Z", "message": "Fix frequency",
                            "author": {"name": "Claude", "email": "noreply@anthropic.com", "user": None}}},
            ],
        },  # fmt: skip
        "files": {
            "totalCount": 3,
            "nodes": [
                {"path": "kb/disorders/X.yaml", "additions": 30, "deletions": 2, "changeType": "MODIFIED"},
                {"path": f"history/disorders/X/2026-12-01T000000Z-claude-code-{number:06x}.yaml",
                 "additions": 10, "deletions": 0, "changeType": "ADDED"},
                {"path": "references_cache/PMID_1.md", "additions": 0, "deletions": 0, "changeType": "ADDED"},
            ],
        },  # fmt: skip
    }
    return node | over


def run_rec(rid: int, pr: int | None, title: str, conclusion: str = "success") -> dict:
    return {
        "id": rid, "name": "Review", "event": "pull_request", "status": "completed", "conclusion": conclusion,
        "head_branch": "x", "display_title": title, "run_started_at": "2026-12-01T01:00:00Z",
        "updated_at": "2026-12-01T01:05:00Z", "run_attempt": 1, "created_at": "2026-12-01T01:00:00Z",
        "pr_numbers": [pr] if pr else [], "actor": "curator", "triggering_actor": "curator",
    }  # fmt: skip


@pytest.fixture
def cache(tmp_path: Path) -> Path:
    """A cache with three pull requests (one opened before the window) and their runs."""
    d = fetch.repo_dir(tmp_path, REPO)
    d.mkdir(parents=True)
    old = pr_node(1, created="2026-01-01T00:00:00Z")
    fetch.append_jsonl(d / "prs.jsonl", [old, pr_node(2), pr_node(3, labels={"nodes": []})])
    # A later line for the same pull request wins.
    fetch.append_jsonl(d / "prs.jsonl", [pr_node(3, title="Add phenotypes, revised")])
    runs = [
        run_rec(10, 2, "Add phenotypes to disease 2"),
        run_rec(11, None, "Review PR #2"),
        run_rec(12, None, "Add phenotypes, revised"),
        run_rec(13, 2, "x", conclusion="skipped"),
    ]
    fetch.append_jsonl(d / "runs.jsonl", runs)
    return tmp_path


@pytest.mark.parametrize("module", [fetch, features, report])
def test_doctests(module):
    assert doctest.testmod(module).failed == 0


def test_pr_row_measures_and_features():
    row = features.pr_row(REPO, pr_node(5), [run_rec(1, 5, "t"), run_rec(2, 5, "t", "skipped")], NOW)
    assert row["agent"] == "claude-code"
    assert row["model"] == "claude-opus-5.5" and row["model_source"] == "trailer"
    assert row["record_type"] == "disorders" and row["main_kind"] == "record"
    assert row["touches_record"] and not row["touches_schema"]
    assert row["agent_runs"] == 1 and row["agent_run_minutes"] == 5.0
    assert row["claude_jobs"] == 2 and row["claude_job_minutes"] == 2.2
    assert row["reviews"] == 2 and row["changes_requested"] == 1 and row["inline_comments"] == 2
    assert row["commits_after_open"] == 1 and row["hours_open"] == 12.0
    assert row["new_files"] == 2 and row["record_files"] == 1


def test_agent_falls_back_to_branch_then_body():
    bare = {"files": {"totalCount": 0, "nodes": []}, "commits": {"totalCount": 0, "nodes": []}}
    row = features.pr_row(REPO, pr_node(5, headRefName="codex/x", **bare), [], NOW)
    assert (row["agent"], row["model"]) == ("codex", "unknown")
    row = features.pr_row(REPO, pr_node(5, headRefName="fix-x", **bare), [], NOW)
    assert row["agent"] == "claude-code"
    row = features.pr_row(REPO, pr_node(5, headRefName="fix-x", body="Done by hand.", **bare), [], NOW)
    assert row["agent"] == "unknown"


def test_table_reads_the_window_and_matches_runs(cache):
    t = features.table(cache, [REPO], since=dt.datetime(2026, 11, 1, tzinfo=dt.UTC), now=NOW)
    assert sorted(t["number"]) == [2, 3]
    runs = dict(zip(t["number"], t["agent_runs"], strict=True))
    assert runs == {2: 2, 3: 1}
    assert t.set_index("number").loc[3, "title"] == "Add phenotypes, revised"


def test_report_writes_markdown_and_charts(cache, tmp_path):
    t = features.table(cache, [REPO], since=dt.datetime(2026, 11, 1, tzinfo=dt.UTC), now=NOW)
    path = report.write(t, tmp_path / "out", since=dt.datetime(2026, 11, 1, tzinfo=dt.UTC), top=5)
    text = path.read_text()
    assert "## The long tail" in text and "[#2](https://github.com/example-org/examplemech/pull/2)" in text
    for chart in ("concentration.png", "weekly.png", "by_agent.png", "by_record_type.png"):
        assert (tmp_path / "out" / chart).exists() and f"]({chart})" in text


class FakeGh:
    """Answers `gh` calls from canned pages, recording each call."""

    def __init__(self, pages: list[dict]):
        self.pages = pages
        self.calls: list[list[str]] = []

    def __call__(self, args: list[str]) -> str | None:
        self.calls.append(args)
        p = self.pages[len(self.calls) - 1]
        return None if p is None else json.dumps(p)


def page(nodes: list[dict], more: bool) -> dict:
    conn = {"pageInfo": {"hasNextPage": more, "endCursor": "c"}, "nodes": nodes}
    rate = {"cost": 3, "remaining": 4000, "resetAt": "2026-12-13T00:00:00Z"}
    return {"data": {"rateLimit": rate, "repository": {"pullRequests": conn}}}


def test_fetch_prs_pages_back_to_the_window_then_only_what_changed(tmp_path):
    since = dt.datetime(2026, 11, 1, tzinfo=dt.UTC)
    new, older = pr_node(2, updatedAt="2026-12-05T00:00:00Z"), pr_node(1, updatedAt="2026-10-01T00:00:00Z")
    mid = pr_node(3, updatedAt="2026-11-20T00:00:00Z")
    gh = FakeGh([page([new], more=True), page([mid, older], more=True)])
    assert fetch.fetch_prs(REPO, tmp_path, since, run=gh) == 2
    assert len(gh.calls) == 2 and "after=c" in gh.calls[1]
    state = fetch.read_state(fetch.repo_dir(tmp_path, REPO))
    assert state["prs_covered_since"] == fetch.iso(since)
    # The rerun stops at the first pull request not updated since the last fetch began.
    gh = FakeGh([page([new], more=True)])
    assert fetch.fetch_prs(REPO, tmp_path, since, run=gh) == 0


def test_fetch_prs_shrinks_the_page_after_a_502_and_resumes_after_a_crash(tmp_path, monkeypatch):
    monkeypatch.setattr(fetch.time, "sleep", lambda s: None)
    since = dt.datetime(2026, 11, 1, tzinfo=dt.UTC)
    gh = FakeGh([None, page([pr_node(2, updatedAt="2026-12-05T00:00:00Z")], more=True)])
    with pytest.raises(IndexError):  # the fake runs out of pages: a crash part way
        fetch.fetch_prs(REPO, tmp_path, since, page_size=40, run=gh)
    assert [a[a.index("-F") + 5] for a in gh.calls] == ["n=40", "n=20", "n=25"]
    resume = fetch.read_state(fetch.repo_dir(tmp_path, REPO))["prs_resume"]
    assert resume["after"] == "c"
    gh = FakeGh([page([pr_node(3, updatedAt="2026-10-01T00:00:00Z")], more=True)])
    assert fetch.fetch_prs(REPO, tmp_path, since, run=gh) == 0
    assert "after=c" in gh.calls[0]
    state = fetch.read_state(fetch.repo_dir(tmp_path, REPO))
    assert state["prs_resume"] is None and state["prs_fetched_at"] == resume["started"]


def test_list_runs_splits_a_window_at_the_cap(monkeypatch):
    monkeypatch.setattr(fetch, "RUNS_CAP", 2)
    lines = {
        "2026-12-01T00:00:00Z..2026-12-01T23:59:59Z": [1, 2],
        "2026-12-01T00:00:00Z..2026-12-01T11:59:59Z": [1],
        "2026-12-01T12:00:00Z..2026-12-01T23:59:59Z": [2, 3][:1],
    }

    def gh(args):
        window = args[2].split("created=")[1]
        return "\n".join(json.dumps({"id": i}) for i in lines[window])

    runs = fetch.list_runs(REPO, 7, "success", "2026-12-01T00:00:00Z", "2026-12-01T23:59:59Z", run=gh)
    assert [r["id"] for r in runs] == [1, 2]


def test_cli_report_and_table(cache, tmp_path):
    runner = CliRunner()
    out = tmp_path / "report"
    args = ["report", REPO, "--cache", str(cache), "--out", str(out), "--days", "36500", "--top", "3"]
    result = runner.invoke(pr_cost.app, args)
    assert result.exit_code == 0, result.output
    assert "3 pull requests" in result.output and (out / "README.md").exists()
    dest = tmp_path / "t.parquet"
    result = runner.invoke(pr_cost.app, ["table", str(dest), REPO, "--cache", str(cache), "--days", "36500"])
    assert result.exit_code == 0, result.output
    assert "3 rows" in result.output and dest.exists()


def test_cli_help_lists_the_commands():
    result = CliRunner().invoke(pr_cost.app, ["--help"])
    assert result.exit_code == 0
    assert all(c in result.output for c in ("fetch", "report", "table"))


def test_history_records_attribute_a_codex_pull_request(tmp_path):
    codex = pr_node(
        7,
        headRefName="codex/fam",
        body="Reviewed the family.",
        commits={"totalCount": 1, "nodes": [{"commit": {"committedDate": "2026-12-01T01:00:00Z",
                 "message": "Review family", "author": {"name": "c", "email": "c", "user": None}}}]},
        files={"totalCount": 2, "nodes": [
            {"path": "interpro/panther/PTHR1/PTHR1-review.yaml", "additions": 9, "deletions": 0,
             "changeType": "ADDED"},
            {"path": "history/other/PTHR1/2026-12-01T000000Z-codex-abc123.yaml", "additions": 9,
             "deletions": 0, "changeType": "ADDED"}]},
    )  # fmt: skip
    d = fetch.repo_dir(tmp_path, REPO)
    d.mkdir(parents=True)
    fetch.append_jsonl(d / "prs.jsonl", [codex, pr_node(2)])
    record = "session:\n  actors:\n  - name: codex\n    model: gpt-rosalind-5.5\n    agent_tool: codex\n"
    calls = []

    def gh(args):
        calls.append(args)
        rate = {"cost": 1, "remaining": 4000, "resetAt": "2026-12-13T00:00:00Z"}
        return json.dumps({"data": {"rateLimit": rate, "repository": {"h0": {"text": record}}}})

    since = dt.datetime(2026, 11, 1, tzinfo=dt.UTC)
    # Only the pull request no Claude trailer attributes is read, and only once.
    assert fetch.fetch_history(REPO, tmp_path, since, run=gh) == 1
    assert "HEAD:history/other/PTHR1/2026-12-01T000000Z-codex-abc123.yaml" in calls[0][-1]
    assert fetch.fetch_history(REPO, tmp_path, since, run=gh) == 0
    t = features.table(tmp_path, [REPO], since, now=NOW).set_index("number")
    assert t.loc[7, "model_without_records"] == "unknown"
    assert (t.loc[7, "model"], t.loc[7, "model_source"]) == ("gpt-rosalind-5.5", "history record")
    assert t.loc[7, "task_class"] == "family batch" and t.loc[2, "task_class"] == "single record"


def test_runs_split_into_review_and_follow_up():
    runs = [run_rec(1, 5, "t"), {**run_rec(2, 5, "t"), "name": "Claude"}]
    row = features.pr_row(REPO, pr_node(5), runs, NOW)
    assert (row["agent_runs"], row["review_runs"], row["follow_up_runs"]) == (2, 1, 1)


def test_report_compares_models_within_task_class_and_window(tmp_path):
    rows = [features.pr_row(REPO, pr_node(n), [run_rec(n, n, "t")], NOW) for n in range(1, 25)]
    t = pd.DataFrame(rows)
    t.loc[t["number"] > 12, "model"] = "gpt-rosalind-5.5"
    since = dt.datetime(2026, 11, 1, tzinfo=dt.UTC)
    matched = dt.datetime(2026, 11, 20, tzinfo=dt.UTC)
    text = report.write(t, tmp_path, since=since, matched_since=matched).read_text()
    assert "## Task class" in text and "Authoring cost is not measured" in text
    assert "### Matched window: pull requests opened from 2026-11-20" in text
    assert "| examplemech | single record | gpt-rosalind-5.5 | 12 |" in text
    (tmp_path / "pipeline.md").write_text("Codex pre-review gate.")
    assert "## Pipeline\n\nCodex pre-review gate." in report.write(t, tmp_path, since=since).read_text()
