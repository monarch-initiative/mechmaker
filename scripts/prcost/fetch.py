"""Fetch a repository's pull requests and agent workflow runs into a local cache.

The cache is one folder per repository under the cache root:

    <cache>/<owner>__<name>/prs.jsonl     one GraphQL pull request node per line
    <cache>/<owner>__<name>/runs.jsonl    one REST workflow run per line
    <cache>/<owner>__<name>/state.json    how far each was fetched

Both JSONL files are append-only; a later line for the same pull request (or
run) replaces an earlier one when read. A rerun fetches only what changed:
pull requests updated since the last complete fetch, and runs from the last
fetched day on. All calls go through the `gh` CLI, so its login is used.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
import time
from collections.abc import Callable, Iterable
from pathlib import Path

# One pull request, with what the cost measures and features need. No
# connection is nested inside another (commit `author`, not `authors`; inline
# review comments counted, not read): each such nesting raises the query's
# rate-limit cost about tenfold, from 3 points per 50 pull requests.
PR_FIELDS = """
number title url state isDraft createdAt updatedAt closedAt mergedAt
additions deletions changedFiles headRefName body
author { login __typename }
labels(first: 20) { nodes { name } }
comments(first: 100) { totalCount nodes { author { login __typename } createdAt body } }
reviews(first: 40) {
  totalCount
  nodes { author { login __typename } state submittedAt body comments { totalCount } }
}
commits(first: 100) {
  totalCount
  nodes { commit { committedDate message author { name email user { login } } } }
}
files(first: 100) { totalCount nodes { path additions deletions changeType } }
"""

PR_QUERY = """
query($owner: String!, $name: String!, $n: Int!, $after: String) {
  rateLimit { cost remaining resetAt }
  repository(owner: $owner, name: $name) {
    pullRequests(first: $n, after: $after, orderBy: {field: UPDATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes { PR_FIELDS }
    }
  }
}
""".replace("PR_FIELDS", PR_FIELDS)

# gh exits non-zero on these now and then under load; they pass on a retry.
TRANSIENT = re.compile(r"HTTP 50[234]|timed? ?out|stream error|connection reset|EOF|end of JSON", re.I)

# The REST runs listing returns at most this many runs for a filtered query.
RUNS_CAP = 1000

Runner = Callable[[list[str]], str]
# A runner that returns None for a transient failure, so the caller can ask for less.
PageRunner = Callable[[list[str]], str | None]


def gh_once(args: list[str]) -> str | None:
    """Run `gh` once: its output, or None on a transient failure (a 502 under load)."""
    proc = subprocess.run(["gh", *args], capture_output=True, text=True)
    if proc.returncode == 0:
        return proc.stdout
    if not TRANSIENT.search(proc.stderr):
        raise RuntimeError(f"gh {' '.join(args[:3])}... failed: {proc.stderr.strip()}")
    print(f"  gh: {proc.stderr.strip()[:120]}", file=sys.stderr)
    return None


def gh(args: list[str], attempts: int = 5) -> str:
    """Run `gh` and return its output, retrying transient failures."""
    for attempt in range(attempts):
        out = gh_once(args)
        if out is not None:
            return out
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"gh {' '.join(args[:3])}... failed {attempts} times")


def repo_dir(cache: Path, repo: str) -> Path:
    """The cache folder for a repository.

    >>> repo_dir(Path("c"), "monarch-initiative/dismech").as_posix()
    'c/monarch-initiative__dismech'
    """
    return cache / repo.replace("/", "__")


def parse_time(s: str) -> dt.datetime:
    """Parse a GitHub timestamp.

    >>> parse_time("2026-12-13T03:15:59Z").isoformat()
    '2026-12-13T03:15:59+00:00'
    """
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def iso(t: dt.datetime) -> str:
    """Write a time the way GitHub does.

    >>> iso(dt.datetime(2026, 12, 13, 3, 15, 59, tzinfo=dt.UTC))
    '2026-12-13T03:15:59Z'
    """
    return t.astimezone(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_jsonl(path: Path, key: str) -> dict:
    """Read a JSONL cache file into a dict keyed by `key`; later lines win."""
    if not path.exists():
        return {}
    out = {}
    with path.open() as f:
        for line in f:
            rec = json.loads(line)
            out[rec[key]] = rec
    return out


def append_jsonl(path: Path, records: Iterable[dict]) -> None:
    with path.open("a") as f:
        for rec in records:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")


def read_state(d: Path) -> dict:
    p = d / "state.json"
    return json.loads(p.read_text()) if p.exists() else {}


def write_state(d: Path, state: dict) -> None:
    (d / "state.json").write_text(json.dumps(state, indent=2) + "\n")


def wait_for_rate_limit(rate: dict, needed: int = 100) -> None:
    """Sleep until the GraphQL budget resets when fewer than `needed` points remain."""
    if rate["remaining"] >= needed:
        return
    wait = (parse_time(rate["resetAt"]) - dt.datetime.now(dt.UTC)).total_seconds() + 5
    print(f"  rate limit: {rate['remaining']} points left; waiting {wait:.0f}s", file=sys.stderr)
    time.sleep(max(wait, 0))


def stop_time(state: dict, since: dt.datetime) -> dt.datetime:
    """How far back, by update time, this fetch must page.

    A cache that already covers `since` needs only what changed after its
    last complete fetch began; otherwise page back to `since`.

    >>> since = dt.datetime(2026, 10, 1, tzinfo=dt.UTC)
    >>> stop_time({}, since).date().isoformat()
    '2026-10-01'
    >>> state = {"prs_covered_since": "2026-09-01T00:00:00Z", "prs_fetched_at": "2026-12-01T00:00:00Z"}
    >>> stop_time(state, since).date().isoformat()
    '2026-12-01'
    >>> stop_time({**state, "prs_covered_since": "2026-11-01T00:00:00Z"}, since).date().isoformat()
    '2026-10-01'
    """
    covered = state.get("prs_covered_since")
    if covered and parse_time(covered) <= since:
        return parse_time(state["prs_fetched_at"])
    return since


def next_page_size(size: int, ok: bool, largest: int) -> int:
    """Halve the page after a failed page, grow it back by a quarter after a good one.

    GitHub gives a GraphQL query about ten seconds; pull requests with long
    threads fill a page of 50 past that, and it fails with a 502.

    >>> next_page_size(40, False, 40), next_page_size(4, False, 40), next_page_size(20, True, 40)
    (20, 2, 25)
    """
    return max(2, size // 2) if not ok else min(largest, size + max(1, size // 4))


def fetch_prs(
    repo: str, cache: Path, since: dt.datetime, page_size: int = 40, run: PageRunner = gh_once
) -> int:
    """Fetch pull requests updated since the last fetch (or `since`) into the cache.

    The cursor is saved after each page, so a fetch that stops part way
    resumes there. Returns the number of pull requests written.
    """
    d = repo_dir(cache, repo)
    d.mkdir(parents=True, exist_ok=True)
    state = read_state(d)
    stop = stop_time(state, since)
    resume = state.get("prs_resume") or {}
    if resume.get("stop") != iso(stop):
        resume = {"stop": iso(stop), "started": iso(dt.datetime.now(dt.UTC)), "after": None}
    owner, name = repo.split("/")
    written, size, failures = 0, page_size, 0
    print(f"{repo}: pull requests updated since {iso(stop)}", file=sys.stderr)
    while True:
        args = ["api", "graphql", "-F", f"owner={owner}", "-F", f"name={name}", "-F", f"n={size}"]
        args += ["-f", f"query={PR_QUERY}"]
        args += ["-f", f"after={resume['after']}"] if resume["after"] else []
        out = run(args)
        size = next_page_size(size, out is not None, page_size)
        if out is None:
            failures += 1
            if failures > 8:
                raise RuntimeError(f"{repo}: GitHub failed {failures} pages in a row; rerun to resume")
            time.sleep(5 * failures)
            continue
        failures = 0
        data = json.loads(out)["data"]
        conn = data["repository"]["pullRequests"]
        nodes = [n for n in conn["nodes"] if parse_time(n["updatedAt"]) >= stop]
        append_jsonl(d / "prs.jsonl", nodes)
        written += len(nodes)
        if nodes:
            print(f"  {written} PRs, back to {nodes[-1]['updatedAt']}", file=sys.stderr)
        if len(nodes) < len(conn["nodes"]) or not conn["pageInfo"]["hasNextPage"]:
            break
        resume["after"] = conn["pageInfo"]["endCursor"]
        write_state(d, state | {"prs_resume": resume})
        wait_for_rate_limit(data["rateLimit"])
    covered = state.get("prs_covered_since")
    covered = iso(since) if stop == since or not covered else covered
    done = {"prs_covered_since": covered, "prs_fetched_at": resume["started"], "prs_resume": None}
    write_state(d, state | done)
    return written


def agent_workflows(repo: str, pattern: str, run: Runner = gh) -> list[dict]:
    """The repository's workflows whose name matches `pattern` (case-insensitive)."""
    out = run(["api", f"repos/{repo}/actions/workflows?per_page=100", "--jq", ".workflows[]"])
    flows = [json.loads(line) for line in out.splitlines() if line.strip()]
    return [w for w in flows if re.search(pattern, w["name"], re.I) and w["path"].startswith(".github/")]


def day_windows(start: dt.date, end: dt.date) -> list[tuple[str, str]]:
    """One `created` window per day, as the runs listing filters them.

    >>> day_windows(dt.date(2026, 12, 1), dt.date(2026, 12, 2))
    [('2026-12-01T00:00:00Z', '2026-12-01T23:59:59Z'), ('2026-12-02T00:00:00Z', '2026-12-02T23:59:59Z')]
    """
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    return [(f"{d.isoformat()}T00:00:00Z", f"{d.isoformat()}T23:59:59Z") for d in days]


def split_window(lo: str, hi: str) -> list[tuple[str, str]]:
    """Halve a time window, for a listing that hit the runs cap.

    >>> split_window("2026-12-01T00:00:00Z", "2026-12-01T23:59:59Z")
    [('2026-12-01T00:00:00Z', '2026-12-01T11:59:59Z'), ('2026-12-01T12:00:00Z', '2026-12-01T23:59:59Z')]
    """
    a, b = parse_time(lo), parse_time(hi)
    mid = a + (b - a) / 2
    return [(lo, iso(mid)), (iso(mid + dt.timedelta(seconds=1)), hi)]


# A run's fields kept in the cache; the rest of the REST record is dropped.
RUN_KEYS = ["id", "name", "event", "status", "conclusion", "head_branch", "display_title",
            "run_started_at", "updated_at", "run_attempt", "created_at"]  # fmt: skip


def slim_run(r: dict) -> dict:
    out = {k: r.get(k) for k in RUN_KEYS}
    out["pr_numbers"] = [p["number"] for p in r.get("pull_requests") or []]
    out["actor"] = (r.get("actor") or {}).get("login")
    out["triggering_actor"] = (r.get("triggering_actor") or {}).get("login")
    return out


def list_runs(repo: str, workflow_id: int, status: str, lo: str, hi: str, run: Runner = gh) -> list[dict]:
    """Every run of a workflow with this status created in [lo, hi], splitting a window at the cap."""
    path = (
        f"repos/{repo}/actions/workflows/{workflow_id}/runs"
        f"?per_page=100&status={status}&created={lo}..{hi}"
    )
    out = run(["api", "--paginate", path, "--jq", ".workflow_runs[]"])
    runs = [json.loads(line) for line in out.splitlines() if line.strip()]
    if len(runs) < RUNS_CAP or parse_time(hi) - parse_time(lo) < dt.timedelta(minutes=10):
        return runs
    return [r for a, b in split_window(lo, hi) for r in list_runs(repo, workflow_id, status, a, b, run)]


# Runs that did work. Skipped runs (a trigger whose `if:` said no) cost nothing.
RUN_STATUSES = ("success", "failure", "cancelled")


def fetch_runs(repo: str, cache: Path, since: dt.datetime, pattern: str, run: Runner = gh) -> int:
    """Fetch the runs of the agent workflows created since the last fetched day (or `since`)."""
    d = repo_dir(cache, repo)
    d.mkdir(parents=True, exist_ok=True)
    state = read_state(d)
    start = since.date()
    if state.get("runs_covered_since") and parse_time(state["runs_covered_since"]) <= since:
        start = parse_time(state["runs_fetched_through"]).date()
    today = dt.datetime.now(dt.UTC).date()
    flows = agent_workflows(repo, pattern, run)
    print(f"{repo}: runs of {', '.join(w['name'] for w in flows)} since {start}", file=sys.stderr)
    written = 0
    for lo, hi in day_windows(start, today):
        batch = [
            slim_run(r)
            for w in flows
            for status in RUN_STATUSES
            for r in list_runs(repo, w["id"], status, lo, hi, run)
        ]
        append_jsonl(d / "runs.jsonl", batch)
        written += len(batch)
        print(f"  {lo[:10]}: {len(batch)} runs", file=sys.stderr)
    covered = state.get("runs_covered_since")
    covered = covered if covered and parse_time(covered) <= since else iso(since)
    through = f"{today}T00:00:00Z"
    write_state(d, read_state(d) | {"runs_covered_since": covered, "runs_fetched_through": through})
    return written


HISTORY_PATH = re.compile(r"^history/.*\d{6}Z-.+-[0-9a-f]{6}\.yaml$")
CLAUDE_TRAILER = re.compile(r"Co-Authored-By:\s*Claude\b", re.I)


def recorded_model(text: str) -> tuple[str | None, str | None]:
    """The `model:` and `agent_tool:` a history record's actor states.

    `just new-history --agent-tool codex --model gpt-rosalind-5.5` writes them.

    >>> recorded_model("session:\\n  actors:\\n  - type: ai_agent\\n    name: codex\\n"
    ...                "    model: gpt-rosalind-5.5\\n    agent_tool: codex\\n")
    ('gpt-rosalind-5.5', 'codex')
    >>> recorded_model("session:\\n  actors:\\n  - name: claude-code\\n")
    (None, None)
    """
    model = re.search(r"^\s*model:\s*['\"]?([\w.\-]+)", text, re.M)
    tool = re.search(r"^\s*agent_tool:\s*['\"]?([\w.\-]+)", text, re.M)
    return (model.group(1) if model else None), (tool.group(1) if tool else None)


def history_to_read(prs: dict, since: dt.datetime, done: set[str]) -> list[tuple[str, str]]:
    """(ref, path) for one history record of each pull request a commit trailer does not attribute.

    The record is read from the default branch (HEAD), where merged records
    live; an open pull request's from its own branch.
    """
    out = []
    for pr in prs.values():
        if parse_time(pr["createdAt"]) < since:
            continue
        messages = "\n".join(c["commit"]["message"] for c in pr["commits"]["nodes"])
        if CLAUDE_TRAILER.search(messages):
            continue
        files = (pr["files"] or {"nodes": []})["nodes"]
        added = [f["path"] for f in files if f["changeType"] == "ADDED"]
        paths = sorted(p for p in added if HISTORY_PATH.match(p))
        if paths and paths[0] not in done:
            out.append(("HEAD" if pr["mergedAt"] else pr["headRefName"], paths[0]))
    return out


def fetch_history(repo: str, cache: Path, since: dt.datetime, batch: int = 40, run: Runner = gh) -> int:
    """Read the model each unattributed pull request's history record states, into history.jsonl.

    One record per pull request, each read once. A record that cannot be
    read (its branch deleted unmerged) is cached as not found.
    """
    d = repo_dir(cache, repo)
    prs = read_jsonl(d / "prs.jsonl", "number")
    done = set(read_jsonl(d / "history.jsonl", "path"))
    todo = history_to_read(prs, since, done)
    owner, name = repo.split("/")
    print(f"{repo}: {len(todo)} history records to read", file=sys.stderr)
    for i in range(0, len(todo), batch):
        chunk = todo[i : i + batch]
        fields = " ".join(
            f"h{j}: object(expression: {json.dumps(f'{ref}:{path}')}) {{ ... on Blob {{ text }} }}"
            for j, (ref, path) in enumerate(chunk)
        )
        query = f"query {{ rateLimit {{ cost remaining resetAt }} repository(owner: {json.dumps(owner)}, " \
                f"name: {json.dumps(name)}) {{ {fields} }} }}"  # fmt: skip
        data = json.loads(run(["api", "graphql", "-f", f"query={query}"]))["data"]
        records = []
        for j, (_, path) in enumerate(chunk):
            blob = data["repository"][f"h{j}"]
            model, tool = recorded_model(blob["text"]) if blob else (None, None)
            records.append({"path": path, "found": blob is not None, "model": model, "agent_tool": tool})
        append_jsonl(d / "history.jsonl", records)
        wait_for_rate_limit(data["rateLimit"])
    return len(todo)
