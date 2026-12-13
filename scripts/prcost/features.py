"""One row per pull request: what its review cost, and what it was.

Cost measures (what we want to explain):

- `agent_runs`, `agent_run_minutes`: runs of the agent workflows (review,
  `@claude` fixes) that did work on the pull request, and their wall time.
  The most direct proxy for model spend.
- `claude_jobs`, `claude_job_minutes`: claude-code-action's "Claude finished
  ... in 1m 4s" comments, one per job that reported back on the thread.
- `reviews`, `changes_requested`: formal reviews, and those asking for changes
  (each is a round the author must answer).
- `comments`, `inline_comments`, `thread_chars`: conversation comments, inline
  review comments, and the length of comment and review text.
- `commits_after_open`, `hours_open`.

Features (what might explain it): repository, author and author type,
labels, branch prefix, agent and model, size (files, lines, new files), and
what the edit touches (records by type, schema, workflows, code, docs, tests).
"""

from __future__ import annotations

import datetime as dt
import re
from collections import Counter
from pathlib import Path

import pandas as pd

from prcost.fetch import parse_time, read_jsonl, repo_dir

# Folders an edit writes as a side effect of curating a record, not the record itself.
SUPPORT_DIRS = {"history", "cache", "references_cache", ".cache"}
# Folders whose second path component is the record type (kb/disorders/X.yaml).
RECORD_ROOTS = {"kb", "data", "records"}

CLAUDE_TRAILER = re.compile(r"Co-Authored-By:\s*Claude\s+(Opus|Sonnet|Haiku|Fable)\s+([\d.]+)", re.I)
MODEL_ID = re.compile(
    r"\b(claude-(?:opus|sonnet|haiku|fable)-[\d][\w.-]*"
    r"|gpt-\d[\w.]*(?:-[a-z]+)?|gpt-[a-z]+-\d[\d.]*"
    r"|gemini-\d[\w.]*(?:-(?:pro|flash))?|grok-\d[\w.]*)\b",
    re.I,
)
CLAUDE_JOB = re.compile(r"\*\*Claude (?:finished|encountered an error)[^*]*?(?: in ((?:\d+m )?\d+s))?\*\*")
HISTORY_AGENT = re.compile(r"\d{6}Z-(.+)-[0-9a-f]{6}\.yaml$")
BODY_AGENT = [
    (re.compile(r"Generated (?:with|by) \[Claude Code\]"), "claude-code"),
    (re.compile(r"CURSOR_AGENT_PR_BODY|cursor\.com/agents"), "cursor"),
    (re.compile(r"chatgpt\.com/codex"), "codex"),
]


def path_kind(path: str) -> str:
    """What one changed file is.

    >>> [path_kind(p) for p in ["kb/disorders/X.yaml", "history/disorders/X/a.yaml",
    ...     "src/dismech/schema/dismech.yaml", ".github/workflows/qc.yaml", "docs/index.md",
    ...     "tests/test_x.py", "src/dismech/cli.py", "README.md", "justfile"]]
    ['record', 'support', 'schema', 'workflow', 'docs', 'tests', 'code', 'docs', 'code']
    """
    parts = path.split("/")
    name = parts[-1]
    if parts[0] in SUPPORT_DIRS:
        return "support"
    if parts[0] == ".github":
        return "workflow"
    if "schema" in parts[:-1] or name.endswith(".linkml.yaml"):
        return "schema"
    if parts[0] in {"tests", "test"} or name.startswith("test_"):
        return "tests"
    if parts[0] == "docs" or (len(parts) == 1 and name.endswith(".md")):
        return "docs"
    if parts[0] in {"src", "scripts", "skills", ".claude"} or name in {"justfile", "Makefile"} or (
        name.endswith((".py", ".js", ".ts", ".sh", ".jinja", ".toml", ".lock"))
    ):
        return "code"
    return "record"


def record_type(path: str) -> str:
    """The record type a record file belongs to: its folder under kb/ (or data/), else its top folder.

    >>> record_type("kb/disorders/X.yaml"), record_type("genes/human/TAB2/TAB2-ai-review.yaml")
    ('disorders', 'genes')
    """
    parts = path.split("/")
    if parts[0] in RECORD_ROOTS and len(parts) > 2:
        return parts[1]
    return parts[0] if len(parts) > 1 else "(root)"


# A PANTHER family review file: what a family batch must include (ai-gene-review).
FAMILY_FILE = re.compile(r"^interpro/panther/PTHR\d+/PTHR\d+[^/]*review\.yaml$")
TASK_CLASSES = [
    "family batch", "module", "GO-CAM", "project/analysis", "single gene", "multi-gene",
    "single record", "multi record", "infra", "unclassified",
]  # fmt: skip


def record_unit(path: str) -> str | None:
    """The record a file belongs to, for counting how many records a pull request edits.

    A gene is its folder (genes/<organism>/<gene>/); a record under kb/ (or
    data/, records/) is its file.

    >>> record_unit("genes/human/TAB2/TAB2-ai-review.yaml"), record_unit("kb/disorders/X.yaml")
    ('genes/human/TAB2', 'kb/disorders/X')
    >>> record_unit("src/x.py") is None
    True
    """
    parts = path.split("/")
    if parts[0] == "genes" and len(parts) > 3:
        return "/".join(parts[:3])
    if parts[0] in RECORD_ROOTS and len(parts) > 2 and path_kind(path) == "record":
        return path.rsplit(".", 1)[0]
    return None


def task_class(paths: list[str], title: str) -> str:
    """What kind of task a pull request is, from the files it changes and, failing those, its title.

    The first rule that matches wins:

    1. family batch: a PANTHER family review file (interpro/panther/PTHRn/PTHRn-review.yaml)
    2. module: a file under modules/, kb/modules/ or analysis/module_audits/
    3. GO-CAM: a file under gocams/
    4. project/analysis: a file under projects/ or analysis/
    5. single gene / multi-gene: files in one gene folder (genes/<org>/<gene>/), or several
    6. single record / multi record: one record file under kb/ (data/, records/), or several
    7. infra: no record files at all (code, tests, workflows, docs, schema, history only)
    8. the title: "PTHR<n>" or "family" is a family batch, "module" a module, "GO-CAM" a GO-CAM
    9. otherwise unclassified (records of other kinds: publications, pages, issues, rules, ...)

    >>> task_class(["interpro/panther/PTHR1/PTHR1-review.yaml", "genes/human/A/A-ai-review.yaml"], "")
    'family batch'
    >>> task_class(["genes/human/A/A-ai-review.yaml", "genes/human/A/A-goa.tsv"], "Review A")
    'single gene'
    >>> task_class(["genes/human/A/x.yaml", "genes/mouse/B/x.yaml"], "Review A and B")
    'multi-gene'
    >>> task_class(["kb/disorders/X.yaml", "history/disorders/X/h.yaml"], "Add X")
    'single record'
    >>> task_class(["src/pkg/cli.py", "tests/test_cli.py"], "Fix the CLI")
    'infra'
    >>> task_class(["publications/PMID_1.md"], "Review the TRIM family")
    'family batch'
    >>> task_class(["publications/PMID_1.md"], "Cache a paper")
    'unclassified'
    """
    edits = [p for p in paths if path_kind(p) != "support"]
    if any(FAMILY_FILE.match(p) for p in edits):
        return "family batch"
    if any(p.startswith(("modules/", "kb/modules/", "analysis/module_audits/")) for p in edits):
        return "module"
    if any(p.startswith("gocams/") for p in edits):
        return "GO-CAM"
    if any(p.startswith(("projects/", "analysis/")) for p in edits):
        return "project/analysis"
    genes = {u for p in edits if (u := record_unit(p)) and u.startswith("genes/")}
    if genes:
        return "single gene" if len(genes) == 1 else "multi-gene"
    records = {u for p in edits if (u := record_unit(p))}
    if records:
        return "single record" if len(records) == 1 else "multi record"
    if not any(path_kind(p) == "record" for p in edits):
        return "infra"
    if re.search(r"\bPTHR\d+|\bfamil(y|ies)\b", title, re.I):
        return "family batch"
    if re.search(r"\bmodules?\b", title, re.I):
        return "module"
    if re.search(r"\bGO-?CAMs?\b", title, re.I):
        return "GO-CAM"
    return "unclassified"


def duration_minutes(s: str | None) -> float:
    """Minutes in a claude-code-action duration.

    >>> duration_minutes("1m 4s"), duration_minutes("56s"), duration_minutes(None)
    (1.0666666666666667, 0.9333333333333333, 0.0)
    """
    if not s:
        return 0.0
    m = re.fullmatch(r"(?:(\d+)m )?(\d+)s", s)
    return int(m.group(1) or 0) + int(m.group(2)) / 60


def find_model(texts: list[str], history_agents: list[str], recorded: list[str] = ()) -> tuple[str, str]:
    """The model that wrote the pull request, and where it was found.

    Commit trailers (Co-Authored-By: Claude Opus 5.5) come first, then the
    `model:` a history record of the pull request states (`recorded`, read by
    `fetch history`), then model names in the body and commit messages, then
    history record file names.

    >>> find_model(["Fix\\n\\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"], [])
    ('claude-opus-5.5', 'trailer')
    >>> find_model(["no model here"], ["codex"], recorded=["gpt-rosalind-5.5"])
    ('gpt-rosalind-5.5', 'history record')
    >>> find_model(["Added a codex / gpt-rosalind-5.5 history record."], [])
    ('gpt-rosalind-5.5', 'text')
    >>> find_model([], ["gpt-rosalind-5-5"])
    ('gpt-rosalind-5.5', 'history')
    >>> find_model(["no model here"], ["codex"])
    ('unknown', '')
    """
    trailers = Counter(f"claude-{a.lower()}-{v}" for t in texts for a, v in CLAUDE_TRAILER.findall(t))
    if trailers:
        return trailers.most_common(1)[0][0], "trailer"
    if recorded:
        return Counter(m.lower() for m in recorded).most_common(1)[0][0], "history record"
    named = Counter(m.lower() for t in texts for m in MODEL_ID.findall(t))
    if named:
        return named.most_common(1)[0][0], "text"
    for a in history_agents:
        if MODEL_ID.fullmatch(a.replace("-5-", "-5.").replace("-4-", "-4.")):
            return re.sub(r"-(\d)-(\d)$", r"-\1.\2", a), "history"
    return "unknown", ""


def normalize_agent(name: str) -> str:
    """Fold the names agents give themselves in history records into one per tool.

    >>> [normalize_agent(n) for n in ["claude-code", "claude", "Codex", "grok-4-7", "gpt-rosalind-5-5"]]
    ['claude-code', 'claude-code', 'codex', 'grok', 'codex']
    """
    n = name.lower()
    tools = [("claude", "claude-code"), ("gpt-", "codex"), ("grok", "grok"), ("gemini", "gemini")]
    for prefix, tool in tools:
        if n.startswith(prefix):
            return tool
    return n


def find_agent(pr: dict, history_agents: list[str], has_trailer: bool) -> str:
    """The agent (tool) that wrote the pull request.

    History record names come first, then the branch prefix (codex/, claude/),
    then markers in the body, then a Claude commit trailer.
    """
    if history_agents:
        return Counter(normalize_agent(a) for a in history_agents).most_common(1)[0][0]
    prefix = pr["headRefName"].split("/")[0].lower()
    if prefix in {"codex", "claude", "cursor", "copilot", "devin", "jules"}:
        return normalize_agent(prefix)
    for pattern, agent in BODY_AGENT:
        if pattern.search(pr["body"] or ""):
            return agent
    return "claude-code" if has_trailer else "unknown"


def run_minutes_of(run: dict) -> float:
    """A run's wall time: start to last update, capped at GitHub's six-hour job limit.

    A run updated long after it ran (a re-run, a late status) would otherwise count those days.

    >>> run_minutes_of({"run_started_at": "2026-12-01T01:00:00Z", "updated_at": "2026-12-01T01:04:30Z"})
    4.5
    >>> run_minutes_of({"run_started_at": "2026-12-01T01:00:00Z", "updated_at": "2026-12-09T01:00:00Z"})
    360.0
    """
    seconds = (parse_time(run["updated_at"]) - parse_time(run["run_started_at"])).total_seconds()
    return min(seconds / 60, 360.0)


def login(node: dict | None) -> str:
    return (node or {}).get("login") or "ghost"


REVIEW_WORKFLOW = re.compile(r"review", re.I)
FOLLOW_UP_WORKFLOW = re.compile(r"post[- ]review", re.I)


def is_review_run(run: dict) -> bool:
    """A run of the reviewer itself, as against a follow-up (an `@claude` fix, a post-review agent).

    >>> [is_review_run({"name": n}) for n in ["Claude Code Review", "Review", "Claude", "Post Review Agent"]]
    [True, True, False, False]
    """
    return bool(REVIEW_WORKFLOW.search(run["name"])) and not FOLLOW_UP_WORKFLOW.search(run["name"])


def pr_row(
    repo: str, pr: dict, runs: list[dict], now: dt.datetime, recorded_models: dict[str, str] | None = None
) -> dict:
    """The measures and features of one pull request, from its GraphQL node and its runs.

    `recorded_models` maps a history record's path to the `model:` it states.
    """
    created = parse_time(pr["createdAt"])
    ended = parse_time(pr["closedAt"]) if pr["closedAt"] else now
    files = (pr["files"] or {"nodes": []})["nodes"]  # null for a pull request with an empty diff
    commits = [c["commit"] for c in pr["commits"]["nodes"]]
    comments = pr["comments"]["nodes"]
    reviews = pr["reviews"]["nodes"]
    messages = [c["message"] for c in commits]
    history_agents = [m.group(1) for f in files if (m := HISTORY_AGENT.search(f["path"]))]
    texts = [pr["body"] or "", *messages]
    recorded = [m for f in files if (m := (recorded_models or {}).get(f["path"]))]
    model, model_source = find_model(texts, history_agents, recorded)
    model_before = find_model(texts, history_agents)[0]
    kinds = Counter()
    types = Counter()
    for f in files:
        kind = path_kind(f["path"])
        kinds[kind] += f["additions"] + f["deletions"] + 1
        if kind == "record":
            types[record_type(f["path"])] += f["additions"] + f["deletions"] + 1
    jobs = [m for c in comments for m in CLAUDE_JOB.findall(c["body"])]
    did_work = [r for r in runs if r["conclusion"] in ("success", "failure", "cancelled")]
    run_minutes = sum(run_minutes_of(r) for r in did_work)
    labels = sorted(n["name"] for n in pr["labels"]["nodes"])
    return {
        "repo": repo.split("/")[1],
        "number": pr["number"],
        "url": pr["url"],
        "title": pr["title"],
        "created": created,
        "state": "merged" if pr["mergedAt"] else pr["state"].lower(),
        "author": login(pr["author"]),
        "author_type": (pr["author"] or {}).get("__typename", "User"),
        "labels": ",".join(labels),
        "branch_prefix": pr["headRefName"].split("/")[0] if "/" in pr["headRefName"] else "(none)",
        "agent": find_agent(pr, history_agents, bool(CLAUDE_TRAILER.search("\n".join(messages)))),
        "model": model,
        "model_source": model_source,
        "model_without_records": model_before,
        "task_class": task_class([f["path"] for f in files], pr["title"]),
        "files": pr["changedFiles"],
        "additions": pr["additions"],
        "deletions": pr["deletions"],
        "new_files": sum(f["changeType"] == "ADDED" for f in files),
        "record_files": sum(path_kind(f["path"]) == "record" for f in files),
        "record_type": types.most_common(1)[0][0] if types else "(none)",
        "main_kind": max((k for k in kinds if k != "support"), key=kinds.get, default="support"),
        **{f"touches_{k}": kinds[k] > 0 for k in ("record", "schema", "workflow", "code", "docs", "tests")},
        # cost
        "agent_runs": len(did_work),
        "review_runs": sum(is_review_run(r) for r in did_work),
        "follow_up_runs": sum(not is_review_run(r) for r in did_work),
        "agent_run_minutes": round(run_minutes, 1),
        "claude_jobs": len(jobs),
        "claude_job_minutes": round(sum(duration_minutes(d) for d in jobs), 1),
        "reviews": pr["reviews"]["totalCount"],
        "changes_requested": sum(r["state"] == "CHANGES_REQUESTED" for r in reviews),
        "comments": pr["comments"]["totalCount"],
        "inline_comments": sum(r["comments"]["totalCount"] for r in reviews),
        "thread_chars": sum(len(c["body"]) for c in comments) + sum(len(r["body"]) for r in reviews),
        "commits": pr["commits"]["totalCount"],
        "commits_after_open": sum(parse_time(c["committedDate"]) > created for c in commits),
        "hours_open": round((ended - created).total_seconds() / 3600, 1),
    }


def runs_by_pr(runs: dict, prs: dict) -> dict[int, list[dict]]:
    """Assign each run to a pull request.

    A Mech review run is titled "Review PR #N", which settles it. Otherwise a
    pull_request run lists its pull request, trusted only when it lists one:
    GitHub also lists other pull requests that once shared the head branch.
    An issue_comment run (an `@claude` request) carries the pull request's
    title, used when that title is unique.

    >>> prs = {1: {"title": "Add X", "headRefName": "a"}, 2: {"title": "Add Y", "headRefName": "b"}}
    >>> runs = {10: {"pr_numbers": [1], "display_title": "Add X"},
    ...         11: {"pr_numbers": [1], "display_title": "Review PR #2"},
    ...         14: {"pr_numbers": [1, 2], "display_title": "Something"},
    ...         12: {"pr_numbers": [], "display_title": "Add Y"},
    ...         13: {"pr_numbers": [], "display_title": "An issue"}}
    >>> {k: len(v) for k, v in runs_by_pr(runs, prs).items()}
    {1: 1, 2: 2}
    """
    titles = Counter(p["title"] for p in prs.values())
    by_title = {p["title"]: n for n, p in prs.items() if titles[p["title"]] == 1}
    out: dict[int, list[dict]] = {}
    for r in runs.values():
        m = re.search(r"\bPR #(\d+)", r["display_title"] or "")
        if m:
            number = int(m.group(1))
        elif len(r["pr_numbers"]) == 1:
            number = r["pr_numbers"][0]
        else:
            number = by_title.get(r["display_title"])
        if number is not None:
            out.setdefault(number, []).append(r)
    return out


def table(cache: Path, repos: list[str], since: dt.datetime, now: dt.datetime | None = None) -> pd.DataFrame:
    """The table of pull requests opened since `since` in these repositories."""
    now = now or dt.datetime.now(dt.UTC)
    rows = []
    for repo in repos:
        d = repo_dir(cache, repo)
        prs = read_jsonl(d / "prs.jsonl", "number")
        runs = runs_by_pr(read_jsonl(d / "runs.jsonl", "id"), prs)
        recorded = {p: h["model"] for p, h in read_jsonl(d / "history.jsonl", "path").items() if h["model"]}
        for number, pr in prs.items():
            if parse_time(pr["createdAt"]) >= since:
                rows.append(pr_row(repo, pr, runs.get(number, []), now, recorded))
    return pd.DataFrame(rows)
