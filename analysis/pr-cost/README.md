# Review cost of agent-authored pull requests

Pull requests opened from 2026-09-14 to 2026-12-13 in dismech (7077), ai-gene-review (5112). Regenerate with `just pr-cost`. Headline findings, written by hand: [findings.md](findings.md). The method is in [scripts/pr_cost.py](../../scripts/pr_cost.py) and [scripts/prcost/](../../scripts/prcost/).

## What is measured, and what is not

The cost measure throughout is **`agent_runs`**: runs of the repository's Claude workflows that did work on the pull request, skipped runs left out. Each is one Claude session, paid on the account the reviewer runs under. It splits into `review_runs` (the reviewer itself) and `follow_up_runs` (`@claude` fixes and post-review agents).

**Authoring cost is not measured.** The session that wrote the pull request is paid elsewhere: a Codex session (gpt-rosalind-5.5 and other OpenAI models) on an OpenAI account, a Claude Code session on the author's own Claude account. Neither leaves a trace in GitHub that says what it cost. So nothing here is a total cost, and a model that writes cheaply but draws many review rounds, or the reverse, is only half seen. Tables keep the reviewer-side measures apart and never add authoring to them.

## Pipeline

How a pull request reaches the Claude reviewer in these repositories:

1. An agent writes it: Claude Code, or Codex (gpt-rosalind-5.5 and other OpenAI models), or
   another tool. This authoring session is not measured here (see above).
2. In ai-gene-review, pull requests written by gpt-rosalind-5.5 (the Ros-orchestrate sessions)
   first pass a **Codex pre-review gate** before the Claude reviewer sees them, and a family
   batch **must include the PANTHER family review file**
   (`interpro/panther/PTHRn/PTHRn-review.yaml`). The gate's own runs are on the OpenAI
   account and are not counted in `agent_runs`.
3. The Claude reviewer (`Claude Code Review`, or a Mech's `Review` workflow) reviews the pull
   request when it opens and again after each push. These are `review_runs`.
4. When the reviewer asks for changes, the author answers with commits, by hand or through an
   `@claude` request or a post-review agent. Those Claude sessions are `follow_up_runs`.
   Each new push starts another review run.

This section is written by hand in `analysis/pr-cost/pipeline.md`; the report includes it as it stands.

## Overview

`top 10% share`: the share of a measure's total held by the costliest tenth of pull requests.

| repo | measure | median | p90 | max | total | top 10% share |
|---|---|---:|---:|---:|---:|---:|
| ai-gene-review | agent_runs | 3.0 | 7.0 | 44.0 | 18534.0 | 0.3 |
| ai-gene-review | review_runs | 3.0 | 7.0 | 44.0 | 18354.0 | 0.3 |
| ai-gene-review | follow_up_runs | 0.0 | 0.0 | 15.0 | 180.0 | 1.0 |
| ai-gene-review | agent_run_minutes | 40.0 | 222.8 | 1457.9 | 434379.1 | 0.4 |
| ai-gene-review | claude_jobs | 3.0 | 6.0 | 35.0 | 16531.0 | 0.3 |
| ai-gene-review | reviews | 2.0 | 5.0 | 112.0 | 16228.0 | 0.3 |
| ai-gene-review | changes_requested | 1.0 | 3.0 | 26.0 | 7687.0 | 0.3 |
| ai-gene-review | comments | 4.0 | 11.0 | 90.0 | 30614.0 | 0.3 |
| ai-gene-review | thread_chars | 25162.0 | 61684.6 | 604031.0 | 179079776.0 | 0.3 |
| ai-gene-review | commits_after_open | 1.0 | 5.0 | 83.0 | 12919.0 | 0.4 |
| ai-gene-review | hours_open | 8.7 | 143.2 | 2046.2 | 406749.7 | 0.8 |
| dismech | agent_runs | 2.0 | 4.0 | 63.0 | 14157.0 | 0.3 |
| dismech | review_runs | 2.0 | 4.0 | 63.0 | 14136.0 | 0.3 |
| dismech | follow_up_runs | 0.0 | 0.0 | 2.0 | 21.0 | 1.0 |
| dismech | agent_run_minutes | 19.9 | 166.6 | 1378.5 | 399930.6 | 0.5 |
| dismech | claude_jobs | 2.0 | 4.0 | 34.0 | 14945.0 | 0.3 |
| dismech | reviews | 2.0 | 3.0 | 18.0 | 14433.0 | 0.2 |
| dismech | changes_requested | 0.0 | 1.0 | 14.0 | 3965.0 | 0.4 |
| dismech | comments | 3.0 | 7.0 | 45.0 | 25029.0 | 0.3 |
| dismech | thread_chars | 9653.0 | 22755.2 | 133088.0 | 79761131.0 | 0.3 |
| dismech | commits_after_open | 1.0 | 3.0 | 53.0 | 8381.0 | 0.4 |
| dismech | hours_open | 10.4 | 158.1 | 1970.1 | 413846.9 | 0.7 |

![concentration](concentration.png)

![weekly](weekly.png)

## Rounds of requested changes

Each review asking for changes is a round the author answers with commits, and each push is reviewed again. Runs by the number of such rounds (5 and more together):

| repo | rounds | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | 0 | 855 | 1.00 | 1.66 | 3.00 | 0.08 | 0.00 | 2.00 | 0.00 | 3.80 |
| ai-gene-review | 1 | 2629 | 2.00 | 2.63 | 4.00 | 0.37 | 1.00 | 4.00 | 1.00 | 7.50 |
| ai-gene-review | 2 | 947 | 4.00 | 4.11 | 6.00 | 0.21 | 2.00 | 6.00 | 2.00 | 11.30 |
| ai-gene-review | 3 | 334 | 5.00 | 6.11 | 9.00 | 0.11 | 3.00 | 9.00 | 3.00 | 18.50 |
| ai-gene-review | 4 | 129 | 8.00 | 8.24 | 12.20 | 0.06 | 4.00 | 13.00 | 4.00 | 14.80 |
| ai-gene-review | 5+ | 218 | 13.00 | 14.72 | 24.00 | 0.17 | 7.55 | 22.00 | 8.00 | 28.25 |
| dismech | 0 | 3947 | 1.00 | 1.20 | 3.00 | 0.33 | 0.00 | 2.00 | 0.00 | 5.90 |
| dismech | 1 | 2560 | 2.00 | 2.66 | 4.00 | 0.48 | 1.00 | 4.00 | 1.00 | 19.35 |
| dismech | 2 | 421 | 3.00 | 3.95 | 6.00 | 0.12 | 2.00 | 6.00 | 2.00 | 23.90 |
| dismech | 3 | 93 | 5.00 | 5.43 | 9.00 | 0.04 | 3.00 | 8.00 | 4.00 | 48.50 |
| dismech | 4 | 28 | 6.00 | 6.75 | 10.20 | 0.01 | 4.00 | 9.50 | 6.00 | 133.15 |
| dismech | 5+ | 28 | 8.00 | 9.32 | 14.00 | 0.02 | 6.14 | 13.00 | 7.00 | 280.50 |

## Who wrote it: agent, model, author

Agent comes from history record names (`...Z-<agent>-<hash>.yaml`), the branch prefix, body markers and commit trailers. Model comes from `Co-Authored-By` trailers, then the `model:` a history record added by the pull request states (read for pull requests no trailer attributes), then model names in the body and commit messages, then history record names. How much could be named, before and after reading the history records:

| repo | n | agent named | model named, without records | model named | from trailer | from history record | from text | from history name |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | 5112 | 0.97 | 0.50 | 0.82 | 0.34 | 0.48 | 0.00 | 0.00 |
| dismech | 7077 | 0.80 | 0.66 | 0.75 | 0.65 | 0.10 | 0.00 | 0.00 |

| repo | agent | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | antigravity | 61 | 3.00 | 4.82 | 11.00 | 0.02 | 2.92 | 5.00 | 1.00 | 15.10 |
| ai-gene-review | unknown | 135 | 2.00 | 4.44 | 13.60 | 0.03 | 1.45 | 3.00 | 1.00 | 10.30 |
| ai-gene-review | codex | 3025 | 3.00 | 3.65 | 7.00 | 0.60 | 1.53 | 4.00 | 1.00 | 6.50 |
| ai-gene-review | claude-code | 1853 | 2.00 | 3.50 | 6.00 | 0.35 | 1.41 | 5.00 | 2.00 | 16.60 |
| ai-gene-review | annotation-reviewer | 23 | 3.00 | 3.17 | 5.00 | 0.00 | 1.57 | 5.00 | 2.00 | 1.40 |
| ai-gene-review | (other) | 15 | 2.00 | 2.93 | 4.60 | 0.00 | 1.33 | 4.00 | 2.00 | 25.10 |
| dismech | (other) | 35 | 3.00 | 3.91 | 9.60 | 0.01 | 1.20 | 4.00 | 1.00 | 12.80 |
| dismech | codex | 564 | 2.00 | 2.48 | 4.00 | 0.10 | 0.63 | 4.00 | 1.00 | 19.25 |
| dismech | antigravity | 572 | 2.00 | 2.40 | 3.00 | 0.10 | 0.88 | 5.00 | 1.00 | 302.20 |
| dismech | claude-code | 4480 | 2.00 | 2.32 | 4.00 | 0.73 | 0.59 | 3.00 | 1.00 | 10.50 |
| dismech | unknown | 1426 | 0.00 | 0.60 | 2.00 | 0.06 | 0.28 | 0.00 | 0.00 | 1.50 |

![agent](by_agent.png)

| repo | model | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | gpt-rosalind-5.5 | 2014 | 3.00 | 4.14 | 8.00 | 0.45 | 1.73 | 5.00 | 1.00 | 6.80 |
| ai-gene-review | claude-opus-5 | 442 | 3.00 | 3.94 | 8.00 | 0.09 | 1.77 | 5.00 | 2.00 | 194.40 |
| ai-gene-review | claude-fable-5.1 | 29 | 3.00 | 3.76 | 5.00 | 0.01 | 1.55 | 7.00 | 2.00 | 192.40 |
| ai-gene-review | claude-opus-4.8 | 60 | 3.00 | 3.73 | 5.10 | 0.01 | 1.90 | 5.00 | 2.00 | 9.15 |
| ai-gene-review | claude-fable-5.2 | 52 | 2.00 | 3.73 | 6.00 | 0.01 | 1.48 | 5.00 | 2.00 | 11.40 |
| ai-gene-review | gemini-4-carbon | 25 | 3.00 | 3.60 | 4.60 | 0.00 | 2.16 | 5.00 | 1.00 | 9.70 |
| ai-gene-review | claude-opus-5.5 | 1154 | 2.00 | 3.24 | 6.00 | 0.20 | 1.23 | 5.00 | 2.00 | 13.95 |
| ai-gene-review | unknown | 919 | 2.00 | 3.10 | 5.00 | 0.15 | 1.27 | 3.00 | 1.00 | 7.30 |
| ai-gene-review | gpt-6 | 381 | 3.00 | 3.04 | 4.00 | 0.06 | 1.29 | 3.00 | 1.00 | 2.50 |
| ai-gene-review | (other) | 36 | 2.50 | 2.94 | 5.50 | 0.01 | 1.19 | 4.00 | 1.00 | 20.90 |
| dismech | (other) | 27 | 2.00 | 4.26 | 10.80 | 0.01 | 1.26 | 4.00 | 1.00 | 12.10 |
| dismech | claude-sonnet-5 | 52 | 2.00 | 3.52 | 8.90 | 0.01 | 1.15 | 4.00 | 2.00 | 19.70 |
| dismech | gpt-5 | 31 | 3.00 | 3.10 | 4.00 | 0.01 | 1.48 | 4.00 | 2.00 | 8.40 |
| dismech | claude-opus-4.8 | 281 | 3.00 | 2.98 | 5.00 | 0.06 | 1.19 | 4.00 | 2.00 | 9.40 |
| dismech | claude-fable-5.1 | 77 | 2.00 | 2.84 | 6.00 | 0.02 | 0.62 | 4.00 | 1.00 | 14.70 |
| dismech | claude-opus-5 | 1120 | 2.00 | 2.63 | 5.00 | 0.21 | 0.71 | 4.00 | 1.00 | 10.90 |
| dismech | gpt-6-astra | 134 | 2.00 | 2.59 | 4.00 | 0.02 | 0.66 | 4.00 | 1.00 | 13.80 |
| dismech | claude-opus-4-6 | 91 | 2.00 | 2.56 | 3.00 | 0.02 | 0.81 | 6.00 | 1.00 | 39.70 |
| dismech | gemini-3.1-pro | 41 | 2.00 | 2.49 | 3.00 | 0.01 | 1.02 | 3.00 | 1.00 | 11.20 |
| dismech | gemini-4-carbon | 214 | 2.00 | 2.39 | 3.00 | 0.04 | 0.71 | 4.00 | 1.00 | 71.40 |
| dismech | gpt-6 | 99 | 2.00 | 2.31 | 3.00 | 0.02 | 0.71 | 3.00 | 1.00 | 13.00 |
| dismech | claude-haiku-4.5 | 22 | 2.00 | 2.27 | 3.00 | 0.00 | 1.14 | 4.00 | 1.00 | 23.95 |
| dismech | claude-fable-5.2 | 125 | 1.00 | 2.22 | 3.00 | 0.02 | 0.30 | 3.00 | 0.00 | 9.20 |
| dismech | claude-opus-5.5 | 2682 | 2.00 | 2.16 | 4.00 | 0.41 | 0.54 | 3.00 | 1.00 | 11.30 |
| dismech | claude-sonnet-5.5 | 150 | 2.00 | 2.10 | 3.00 | 0.02 | 0.45 | 2.00 | 1.00 | 13.85 |
| dismech | gemini-4-argon | 61 | 2.00 | 1.98 | 3.00 | 0.01 | 0.56 | 3.00 | 1.00 | 296.30 |
| dismech | claude-haiku-5.5 | 126 | 1.00 | 1.80 | 3.00 | 0.02 | 0.42 | 2.00 | 0.00 | 12.35 |
| dismech | unknown | 1744 | 0.00 | 0.88 | 3.00 | 0.11 | 0.31 | 0.00 | 0.00 | 2.10 |

![model](by_model.png)

| repo | author | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | cmungall | 4688 | 3.00 | 3.74 | 7.00 | 0.95 | 1.54 | 4.00 | 1.00 | 7.80 |
| ai-gene-review | dragon-ai-agent | 178 | 3.00 | 3.33 | 5.00 | 0.03 | 1.41 | 6.00 | 2.50 | 49.70 |
| ai-gene-review | (other) | 23 | 2.00 | 2.83 | 4.80 | 0.00 | 1.04 | 4.00 | 1.00 | 598.70 |
| ai-gene-review | ai4c-agent | 223 | 1.00 | 1.61 | 3.00 | 0.02 | 0.85 | 3.00 | 0.00 | 198.70 |
| dismech | kevinschaper | 316 | 3.00 | 4.07 | 9.00 | 0.09 | 0.63 | 5.00 | 2.00 | 32.80 |
| dismech | realmarcin | 281 | 2.00 | 2.99 | 6.00 | 0.06 | 1.05 | 4.00 | 2.00 | 30.40 |
| dismech | evanc1648 | 48 | 2.00 | 2.94 | 5.30 | 0.01 | 0.48 | 5.00 | 1.00 | 16.35 |
| dismech | mellybelly | 31 | 2.00 | 2.90 | 6.00 | 0.01 | 1.03 | 4.00 | 1.00 | 14.80 |
| dismech | tannerzhang | 31 | 3.00 | 2.84 | 4.00 | 0.01 | 0.90 | 4.00 | 2.00 | 47.60 |
| dismech | AO33 | 38 | 2.00 | 2.55 | 4.00 | 0.01 | 0.76 | 4.50 | 1.00 | 20.35 |
| dismech | cmungall | 1993 | 2.00 | 2.48 | 4.00 | 0.35 | 0.82 | 4.00 | 1.00 | 30.60 |
| dismech | (other) | 58 | 2.00 | 2.48 | 4.00 | 0.01 | 0.64 | 4.00 | 1.00 | 10.60 |
| dismech | caufieldjh | 354 | 2.00 | 2.47 | 4.00 | 0.06 | 0.77 | 3.00 | 1.00 | 4.35 |
| dismech | Phillip-a-richmond | 20 | 2.00 | 2.45 | 4.00 | 0.00 | 0.65 | 3.00 | 1.00 | 26.40 |
| dismech | gingin77 | 435 | 2.00 | 2.40 | 4.00 | 0.07 | 0.60 | 4.00 | 1.00 | 6.90 |
| dismech | bpow | 188 | 2.00 | 2.39 | 4.00 | 0.03 | 0.80 | 4.00 | 1.00 | 12.85 |
| dismech | matentzn | 190 | 2.00 | 2.34 | 4.00 | 0.03 | 0.69 | 4.00 | 1.00 | 7.95 |
| dismech | MeeSiing | 27 | 2.00 | 2.11 | 3.00 | 0.00 | 0.81 | 3.00 | 1.00 | 9.40 |
| dismech | nlharris | 20 | 2.00 | 2.05 | 3.10 | 0.00 | 0.45 | 4.00 | 1.00 | 11.55 |
| dismech | aleixpuigb | 306 | 2.00 | 2.03 | 3.00 | 0.04 | 0.53 | 3.00 | 1.00 | 6.00 |
| dismech | aandresalvarez | 31 | 2.00 | 1.87 | 2.00 | 0.00 | 0.29 | 3.00 | 1.00 | 75.40 |
| dismech | DnlRKorn | 69 | 2.00 | 1.87 | 3.00 | 0.01 | 0.62 | 4.00 | 1.00 | 18.00 |
| dismech | cbhindex | 420 | 1.00 | 1.83 | 3.00 | 0.05 | 0.34 | 3.00 | 0.00 | 7.70 |
| dismech | dragon-ai-agent | 362 | 2.00 | 1.81 | 3.00 | 0.05 | 0.41 | 3.00 | 1.00 | 10.40 |
| dismech | Vibhorgupta31 | 23 | 1.00 | 1.74 | 3.00 | 0.00 | 0.52 | 2.00 | 0.00 | 20.30 |
| dismech | jamesamcl | 74 | 1.00 | 1.51 | 3.00 | 0.01 | 0.47 | 3.00 | 0.00 | 71.15 |
| dismech | ai4c-agent | 1762 | 0.00 | 0.67 | 2.00 | 0.08 | 0.16 | 0.00 | 0.00 | 2.10 |

![author](by_author.png)

## Task class

What kind of task each pull request is, from the files it changes (the first rule that matches wins), and failing those its title:

1. family batch: a PANTHER family review file (`interpro/panther/PTHRn/PTHRn-review.yaml`)
2. module: a file under `modules/`, `kb/modules/` or `analysis/module_audits/`
3. GO-CAM: a file under `gocams/`
4. project/analysis: a file under `projects/` or `analysis/`
5. single gene / multi-gene: files in one gene folder (`genes/<org>/<gene>/`), or in several
6. single record / multi record: one record file under `kb/` (or `data/`, `records/`), or several
7. infra: no record files (code, tests, workflows, docs, schema, history records only)
8. the title: `PTHR<n>` or "family" is a family batch, "module" a module, "GO-CAM" a GO-CAM
9. otherwise unclassified: records of other kinds (publications, pages, issues, rules, ...)

| repo | task_class | n | share | agent_runs mean | changes_requested mean |
|---|---|---:|---:|---:|---:|
| ai-gene-review | single gene | 2167 | 0.42 | 2.79 | 1.20 |
| ai-gene-review | multi-gene | 908 | 0.18 | 4.60 | 1.78 |
| ai-gene-review | project/analysis | 707 | 0.14 | 3.62 | 1.41 |
| ai-gene-review | family batch | 632 | 0.12 | 4.68 | 2.22 |
| ai-gene-review | module | 360 | 0.07 | 4.56 | 1.66 |
| ai-gene-review | GO-CAM | 179 | 0.04 | 3.72 | 1.42 |
| ai-gene-review | infra | 83 | 0.02 | 3.22 | 1.71 |
| ai-gene-review | unclassified | 76 | 0.01 | 2.96 | 1.03 |
| dismech | single record | 4565 | 0.65 | 2.23 | 0.68 |
| dismech | unclassified | 1318 | 0.19 | 0.45 | 0.08 |
| dismech | multi record | 758 | 0.11 | 3.21 | 0.76 |
| dismech | infra | 252 | 0.04 | 1.39 | 0.21 |
| dismech | module | 121 | 0.02 | 3.41 | 0.88 |
| dismech | project/analysis | 63 | 0.01 | 2.81 | 0.67 |

## Models compared within task class

Each model's runs within each task class, with `× ref` its mean over the mean of the repository's commonest named model in the same class (classes with 10 or more of both). Unknown-model pull requests are left out.

| repo | task_class | model | n | agent_runs mean | agent_runs median | review_runs mean | follow_up_runs mean | changes_requested mean | × ref |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | GO-CAM | claude-opus-5.5 | 20 | 3.10 | 2.00 | 3.10 | 0.00 | 1.40 | 0.84 |
| ai-gene-review | GO-CAM | gpt-rosalind-5.5 | 151 | 3.67 | 2.00 | 3.56 | 0.11 | 1.45 | 1.00 |
| ai-gene-review | family batch | claude-fable-5.2 | 22 | 3.09 | 2.50 | 3.09 | 0.00 | 1.05 | 0.55 |
| ai-gene-review | family batch | claude-opus-5 | 18 | 3.89 | 2.50 | 3.89 | 0.00 | 1.56 | 0.69 |
| ai-gene-review | family batch | claude-opus-5.5 | 155 | 3.34 | 3.00 | 3.34 | 0.00 | 1.35 | 0.59 |
| ai-gene-review | family batch | gemini-4-carbon | 25 | 3.60 | 3.00 | 3.56 | 0.04 | 2.16 | 0.64 |
| ai-gene-review | family batch | gpt-rosalind-5.5 | 355 | 5.62 | 4.00 | 5.46 | 0.16 | 2.77 | 1.00 |
| ai-gene-review | infra | claude-opus-5 | 12 | 3.25 | 2.50 | 3.25 | 0.00 | 1.58 | nan |
| ai-gene-review | infra | claude-opus-5.5 | 34 | 2.76 | 2.00 | 2.76 | 0.00 | 0.97 | nan |
| ai-gene-review | module | claude-opus-5 | 39 | 4.03 | 3.00 | 4.03 | 0.00 | 1.97 | 1.10 |
| ai-gene-review | module | claude-opus-5.5 | 133 | 3.30 | 3.00 | 3.30 | 0.00 | 1.26 | 0.90 |
| ai-gene-review | module | gpt-rosalind-5.5 | 94 | 3.67 | 2.00 | 3.61 | 0.06 | 1.48 | 1.00 |
| ai-gene-review | multi-gene | claude-fable-5.1 | 18 | 3.61 | 2.50 | 3.61 | 0.00 | 1.22 | 0.73 |
| ai-gene-review | multi-gene | claude-opus-4.8 | 36 | 3.97 | 3.00 | 3.97 | 0.00 | 2.03 | 0.80 |
| ai-gene-review | multi-gene | claude-opus-5 | 44 | 5.98 | 4.00 | 5.98 | 0.00 | 2.64 | 1.21 |
| ai-gene-review | multi-gene | claude-opus-5.5 | 282 | 3.95 | 3.00 | 3.95 | 0.00 | 1.28 | 0.80 |
| ai-gene-review | multi-gene | gpt-6 | 10 | 5.70 | 4.00 | 5.70 | 0.00 | 2.00 | 1.15 |
| ai-gene-review | multi-gene | gpt-rosalind-5.5 | 426 | 4.95 | 3.00 | 4.88 | 0.08 | 2.00 | 1.00 |
| ai-gene-review | project/analysis | claude-opus-5 | 136 | 4.93 | 3.50 | 4.93 | 0.00 | 2.48 | 1.14 |
| ai-gene-review | project/analysis | claude-opus-5.5 | 219 | 3.67 | 3.00 | 3.65 | 0.01 | 1.45 | 0.85 |
| ai-gene-review | project/analysis | gpt-6 | 44 | 2.18 | 2.00 | 2.18 | 0.00 | 0.52 | 0.50 |
| ai-gene-review | project/analysis | gpt-rosalind-5.5 | 148 | 4.34 | 3.00 | 4.34 | 0.00 | 1.42 | 1.00 |
| ai-gene-review | single gene | claude-opus-5 | 185 | 2.58 | 2.00 | 2.58 | 0.00 | 1.04 | 0.81 |
| ai-gene-review | single gene | claude-opus-5.5 | 284 | 2.17 | 2.00 | 2.17 | 0.00 | 0.92 | 0.68 |
| ai-gene-review | single gene | gpt-6 | 317 | 2.99 | 3.00 | 2.99 | 0.00 | 1.38 | 0.94 |
| ai-gene-review | single gene | gpt-rosalind-5.5 | 835 | 3.19 | 3.00 | 3.16 | 0.03 | 1.29 | 1.00 |
| ai-gene-review | unclassified | claude-opus-5.5 | 27 | 3.26 | 2.00 | 3.26 | 0.00 | 1.41 | nan |
| dismech | infra | claude-opus-5 | 34 | 2.32 | 1.00 | 2.32 | 0.00 | 0.76 | 1.26 |
| dismech | infra | claude-opus-5.5 | 102 | 1.84 | 1.00 | 1.84 | 0.00 | 0.12 | 1.00 |
| dismech | module | claude-opus-4.8 | 24 | 3.25 | 3.00 | 3.25 | 0.00 | 0.92 | 1.03 |
| dismech | module | claude-opus-5 | 42 | 2.95 | 3.00 | 2.95 | 0.00 | 0.98 | 0.93 |
| dismech | module | claude-opus-5.5 | 36 | 3.17 | 3.00 | 3.17 | 0.00 | 0.83 | 1.00 |
| dismech | multi record | claude-fable-5.1 | 29 | 3.03 | 2.00 | 3.03 | 0.00 | 0.34 | 1.03 |
| dismech | multi record | claude-fable-5.2 | 19 | 2.47 | 2.00 | 2.47 | 0.00 | 0.47 | 0.84 |
| dismech | multi record | claude-opus-4.8 | 33 | 4.18 | 4.00 | 4.18 | 0.00 | 1.42 | 1.41 |
| dismech | multi record | claude-opus-5 | 205 | 3.71 | 3.00 | 3.71 | 0.00 | 0.73 | 1.25 |
| dismech | multi record | claude-opus-5.5 | 324 | 2.96 | 2.00 | 2.96 | 0.00 | 0.72 | 1.00 |
| dismech | multi record | claude-sonnet-5 | 21 | 4.86 | 4.00 | 4.86 | 0.00 | 1.43 | 1.64 |
| dismech | multi record | gpt-6 | 24 | 2.58 | 2.00 | 2.58 | 0.00 | 0.75 | 0.87 |
| dismech | multi record | gpt-6-astra | 45 | 2.67 | 2.00 | 2.67 | 0.00 | 0.67 | 0.90 |
| dismech | project/analysis | claude-opus-5 | 33 | 2.61 | 2.00 | 2.61 | 0.00 | 0.58 | 0.90 |
| dismech | project/analysis | claude-opus-5.5 | 17 | 2.88 | 2.00 | 2.88 | 0.00 | 0.76 | 1.00 |
| dismech | single record | claude-fable-5.1 | 28 | 2.75 | 3.00 | 2.75 | 0.00 | 0.89 | 1.34 |
| dismech | single record | claude-fable-5.2 | 98 | 1.61 | 1.00 | 1.61 | 0.00 | 0.24 | 0.79 |
| dismech | single record | claude-haiku-4.5 | 21 | 2.33 | 2.00 | 2.33 | 0.00 | 1.19 | 1.14 |
| dismech | single record | claude-haiku-5.5 | 117 | 1.85 | 1.00 | 1.85 | 0.00 | 0.44 | 0.91 |
| dismech | single record | claude-opus-4-6 | 89 | 2.54 | 2.00 | 2.54 | 0.00 | 0.79 | 1.24 |
| dismech | single record | claude-opus-4.8 | 207 | 2.78 | 2.00 | 2.78 | 0.00 | 1.24 | 1.36 |
| dismech | single record | claude-opus-5 | 763 | 2.36 | 2.00 | 2.36 | 0.00 | 0.71 | 1.15 |
| dismech | single record | claude-opus-5-5 | 14 | 2.07 | 2.00 | 2.07 | 0.00 | 0.71 | 1.01 |
| dismech | single record | claude-opus-5.5 | 2077 | 2.05 | 2.00 | 2.04 | 0.00 | 0.54 | 1.00 |
| dismech | single record | claude-sonnet-5 | 22 | 2.05 | 2.00 | 2.05 | 0.00 | 0.86 | 1.00 |
| dismech | single record | claude-sonnet-5.5 | 147 | 2.09 | 2.00 | 2.09 | 0.00 | 0.44 | 1.02 |
| dismech | single record | gemini-3.1-pro | 38 | 2.53 | 2.00 | 2.53 | 0.00 | 1.03 | 1.23 |
| dismech | single record | gemini-4-argon | 61 | 1.98 | 2.00 | 1.98 | 0.00 | 0.56 | 0.97 |
| dismech | single record | gemini-4-carbon | 213 | 2.39 | 2.00 | 2.39 | 0.00 | 0.70 | 1.17 |
| dismech | single record | gpt-5 | 22 | 3.00 | 3.00 | 3.00 | 0.00 | 1.50 | 1.47 |
| dismech | single record | gpt-6 | 69 | 2.19 | 2.00 | 2.19 | 0.00 | 0.72 | 1.07 |
| dismech | single record | gpt-6-astra | 89 | 2.55 | 2.00 | 2.55 | 0.00 | 0.65 | 1.25 |
| dismech | unclassified | claude-opus-5 | 43 | 2.23 | 1.00 | 2.23 | 0.00 | 0.44 | 1.14 |
| dismech | unclassified | claude-opus-5.5 | 126 | 1.95 | 2.00 | 1.95 | 0.00 | 0.33 | 1.00 |

### Matched window: pull requests opened from 2026-11-20

The same comparison, restricted to a window in which the models compared were all in use under the same reviewer rules.

| repo | model | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | gpt-rosalind-5.5 | 1362 | 3.00 | 4.68 | 10.00 | 0.83 | 2.05 | 6.00 | 2.00 | 6.15 |
| ai-gene-review | claude-fable-5.2 | 37 | 2.00 | 3.24 | 5.40 | 0.02 | 1.11 | 5.00 | 2.00 | 10.60 |
| ai-gene-review | claude-opus-5 | 150 | 2.00 | 2.93 | 4.00 | 0.06 | 1.39 | 4.00 | 1.00 | 179.20 |
| ai-gene-review | gemini-4-carbon | 16 | 2.00 | 2.75 | 4.00 | 0.01 | 1.50 | 4.00 | 1.00 | 7.25 |
| ai-gene-review | claude-opus-5.5 | 207 | 2.00 | 2.62 | 5.00 | 0.07 | 1.11 | 5.00 | 1.00 | 11.50 |
| ai-gene-review | (other) | 27 | 2.00 | 2.41 | 3.40 | 0.01 | 1.07 | 3.00 | 1.00 | 12.90 |
| ai-gene-review | unknown | 63 | 2.00 | 2.08 | 3.80 | 0.02 | 0.81 | 3.00 | 1.00 | 8.20 |
| dismech | claude-opus-4.8 | 78 | 2.00 | 2.50 | 5.00 | 0.05 | 0.99 | 4.00 | 1.00 | 28.40 |
| dismech | gpt-6 | 12 | 2.00 | 2.50 | 3.90 | 0.01 | 0.33 | 3.00 | 1.00 | 8.00 |
| dismech | claude-fable-5.2 | 109 | 1.00 | 2.30 | 4.00 | 0.06 | 0.34 | 3.00 | 0.00 | 10.10 |
| dismech | (other) | 8 | 2.00 | 2.12 | 2.30 | 0.00 | 0.62 | 3.00 | 1.00 | 3.20 |
| dismech | claude-opus-5.5 | 1131 | 1.00 | 1.98 | 4.00 | 0.56 | 0.40 | 3.00 | 0.00 | 11.40 |
| dismech | claude-sonnet-5.5 | 80 | 2.00 | 1.93 | 3.00 | 0.04 | 0.41 | 2.00 | 1.00 | 14.55 |
| dismech | claude-opus-5 | 412 | 2.00 | 1.81 | 3.00 | 0.19 | 0.50 | 3.00 | 1.00 | 9.90 |
| dismech | claude-haiku-5.5 | 47 | 1.00 | 1.47 | 3.00 | 0.02 | 0.32 | 2.00 | 0.00 | 10.20 |
| dismech | unknown | 408 | 0.00 | 0.65 | 2.00 | 0.07 | 0.05 | 0.00 | 0.00 | 2.40 |

| repo | task_class | model | n | agent_runs mean | agent_runs median | review_runs mean | follow_up_runs mean | changes_requested mean | × ref |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | GO-CAM | claude-opus-5.5 | 13 | 2.46 | 2.00 | 2.46 | 0.00 | 1.15 | 0.67 |
| ai-gene-review | GO-CAM | gpt-rosalind-5.5 | 151 | 3.67 | 2.00 | 3.56 | 0.11 | 1.45 | 1.00 |
| ai-gene-review | family batch | claude-fable-5.2 | 19 | 3.32 | 3.00 | 3.32 | 0.00 | 1.11 | 0.59 |
| ai-gene-review | family batch | claude-opus-5.5 | 15 | 2.93 | 3.00 | 2.93 | 0.00 | 1.13 | 0.52 |
| ai-gene-review | family batch | gemini-4-carbon | 16 | 2.75 | 2.00 | 2.75 | 0.00 | 1.50 | 0.49 |
| ai-gene-review | family batch | gpt-rosalind-5.5 | 351 | 5.66 | 4.00 | 5.50 | 0.16 | 2.79 | 1.00 |
| ai-gene-review | module | claude-opus-5.5 | 25 | 2.76 | 2.00 | 2.76 | 0.00 | 1.28 | 0.67 |
| ai-gene-review | module | gpt-rosalind-5.5 | 53 | 4.11 | 3.00 | 4.00 | 0.11 | 1.55 | 1.00 |
| ai-gene-review | multi-gene | claude-opus-5 | 20 | 3.95 | 4.00 | 3.95 | 0.00 | 1.55 | 0.59 |
| ai-gene-review | multi-gene | claude-opus-5.5 | 52 | 2.25 | 2.00 | 2.25 | 0.00 | 0.87 | 0.33 |
| ai-gene-review | multi-gene | gpt-rosalind-5.5 | 243 | 6.72 | 4.00 | 6.59 | 0.14 | 2.93 | 1.00 |
| ai-gene-review | project/analysis | claude-opus-5 | 10 | 7.50 | 3.00 | 7.50 | 0.00 | 4.40 | 1.90 |
| ai-gene-review | project/analysis | claude-opus-5.5 | 61 | 2.97 | 3.00 | 2.97 | 0.00 | 1.33 | 0.75 |
| ai-gene-review | project/analysis | gpt-rosalind-5.5 | 39 | 3.95 | 3.00 | 3.95 | 0.00 | 1.64 | 1.00 |
| ai-gene-review | single gene | claude-opus-5 | 103 | 1.69 | 1.00 | 1.69 | 0.00 | 0.97 | 0.48 |
| ai-gene-review | single gene | claude-opus-5.5 | 20 | 1.95 | 1.50 | 1.95 | 0.00 | 0.95 | 0.56 |
| ai-gene-review | single gene | gpt-rosalind-5.5 | 522 | 3.49 | 3.00 | 3.44 | 0.06 | 1.41 | 1.00 |
| ai-gene-review | unclassified | claude-opus-5.5 | 15 | 3.27 | 3.00 | 3.27 | 0.00 | 1.13 | nan |
| dismech | infra | claude-opus-5.5 | 25 | 1.64 | 1.00 | 1.64 | 0.00 | 0.00 | 1.00 |
| dismech | multi record | claude-fable-5.2 | 17 | 2.53 | 2.00 | 2.53 | 0.00 | 0.53 | 0.88 |
| dismech | multi record | claude-opus-5 | 18 | 2.33 | 2.00 | 2.33 | 0.00 | 1.00 | 0.81 |
| dismech | multi record | claude-opus-5.5 | 196 | 2.89 | 2.00 | 2.89 | 0.00 | 0.73 | 1.00 |
| dismech | single record | claude-fable-5.2 | 86 | 1.58 | 1.00 | 1.58 | 0.00 | 0.28 | 0.89 |
| dismech | single record | claude-haiku-5.5 | 42 | 1.52 | 1.00 | 1.52 | 0.00 | 0.36 | 0.86 |
| dismech | single record | claude-opus-4.8 | 62 | 2.34 | 2.00 | 2.34 | 0.00 | 0.94 | 1.32 |
| dismech | single record | claude-opus-5 | 379 | 1.79 | 2.00 | 1.79 | 0.00 | 0.48 | 1.01 |
| dismech | single record | claude-opus-5.5 | 865 | 1.78 | 1.00 | 1.78 | 0.00 | 0.35 | 1.00 |
| dismech | single record | claude-sonnet-5.5 | 80 | 1.93 | 2.00 | 1.93 | 0.00 | 0.41 | 1.08 |
| dismech | unclassified | claude-opus-5.5 | 34 | 1.91 | 1.00 | 1.91 | 0.00 | 0.24 | 1.00 |

### gpt-6 against gpt-rosalind-5.5, matched on week and task class

Only weeks and task classes in which both models wrote 5 or more pull requests. `a` is gpt-6, `b` is gpt-rosalind-5.5. The summary row reweights b's cells to a's mix.

| repo | week | task_class | n a | runs a | rounds a | n b | runs b | rounds b | a / b |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | 2026-09-21 | multi-gene | 7 | 6.14 | 2.57 | 11 | 3.45 | 2.00 | 1.78 |
| ai-gene-review | 2026-09-28 | project/analysis | 18 | 1.39 | 0.33 | 68 | 4.51 | 1.25 | 0.31 |
| ai-gene-review | 2026-09-28 | single gene | 157 | 2.62 | 1.50 | 133 | 2.76 | 0.93 | 0.95 |
| ai-gene-review | 2026-10-05 | single gene | 12 | 2.17 | 0.92 | 72 | 2.64 | 0.99 | 0.82 |
| ai-gene-review | 2026-10-26 | single gene | 10 | 3.90 | 1.50 | 7 | 2.71 | 1.43 | 1.44 |
| ai-gene-review | 2026-11-02 | project/analysis | 10 | 1.90 | 0.00 | 12 | 5.92 | 1.83 | 0.32 |
| ai-gene-review | 2026-11-02 | single gene | 40 | 3.75 | 1.50 | 22 | 2.77 | 1.14 | 1.35 |
| ai-gene-review | all matched cells | 7 cells | 254 | 2.81 | 1.36 | 325 | 3.02 | 1.07 | 0.93 |

### gpt-rosalind-5.5 against claude-opus-5.5, matched on week and task class

Only weeks and task classes in which both models wrote 5 or more pull requests. `a` is gpt-rosalind-5.5, `b` is claude-opus-5.5. The summary row reweights b's cells to a's mix.

| repo | week | task_class | n a | runs a | rounds a | n b | runs b | rounds b | a / b |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | 2026-09-21 | multi-gene | 11 | 3.45 | 2.00 | 12 | 3.92 | 0.83 | 0.88 |
| ai-gene-review | 2026-09-28 | multi-gene | 6 | 9.17 | 1.67 | 16 | 5.38 | 1.00 | 1.71 |
| ai-gene-review | 2026-09-28 | project/analysis | 68 | 4.51 | 1.25 | 6 | 2.33 | 0.83 | 1.93 |
| ai-gene-review | 2026-09-28 | single gene | 133 | 2.76 | 0.93 | 147 | 2.09 | 0.96 | 1.32 |
| ai-gene-review | 2026-10-05 | multi-gene | 164 | 2.26 | 0.65 | 55 | 4.95 | 1.60 | 0.46 |
| ai-gene-review | 2026-10-05 | project/analysis | 15 | 4.13 | 1.27 | 10 | 3.90 | 1.40 | 1.06 |
| ai-gene-review | 2026-10-05 | single gene | 72 | 2.64 | 0.99 | 67 | 2.22 | 0.96 | 1.19 |
| ai-gene-review | 2026-10-12 | single gene | 17 | 2.24 | 1.24 | 5 | 2.40 | 0.40 | 0.93 |
| ai-gene-review | 2026-10-19 | project/analysis | 8 | 3.00 | 1.12 | 20 | 3.30 | 1.35 | 0.91 |
| ai-gene-review | 2026-10-19 | single gene | 54 | 2.61 | 1.35 | 14 | 1.93 | 0.64 | 1.35 |
| ai-gene-review | 2026-10-26 | single gene | 7 | 2.71 | 1.43 | 19 | 2.58 | 0.84 | 1.05 |
| ai-gene-review | 2026-11-02 | project/analysis | 12 | 5.92 | 1.83 | 13 | 2.92 | 1.15 | 2.02 |
| ai-gene-review | 2026-11-16 | family batch | 51 | 3.00 | 1.59 | 12 | 3.17 | 1.25 | 0.95 |
| ai-gene-review | 2026-11-16 | module | 8 | 3.25 | 1.25 | 12 | 2.42 | 1.08 | 1.34 |
| ai-gene-review | 2026-11-16 | project/analysis | 20 | 2.40 | 1.15 | 31 | 3.77 | 1.10 | 0.64 |
| ai-gene-review | 2026-11-16 | single gene | 34 | 2.53 | 1.38 | 6 | 2.17 | 0.83 | 1.17 |
| ai-gene-review | 2026-11-23 | family batch | 135 | 3.98 | 2.14 | 5 | 3.00 | 1.60 | 1.33 |
| ai-gene-review | 2026-11-23 | module | 20 | 3.35 | 1.50 | 10 | 2.60 | 1.50 | 1.29 |
| ai-gene-review | 2026-11-23 | multi-gene | 76 | 5.80 | 2.93 | 15 | 2.33 | 0.87 | 2.49 |
| ai-gene-review | 2026-11-23 | project/analysis | 10 | 7.50 | 3.10 | 31 | 2.68 | 1.19 | 2.80 |
| ai-gene-review | 2026-11-23 | single gene | 146 | 3.49 | 1.60 | 6 | 2.50 | 1.33 | 1.40 |
| ai-gene-review | 2026-11-30 | project/analysis | 8 | 3.75 | 1.12 | 9 | 4.00 | 2.11 | 0.94 |
| ai-gene-review | 2026-12-07 | GO-CAM | 47 | 4.04 | 1.60 | 8 | 1.88 | 0.88 | 2.16 |
| ai-gene-review | 2026-12-07 | module | 20 | 3.70 | 1.35 | 7 | 2.29 | 1.00 | 1.62 |
| ai-gene-review | 2026-12-07 | multi-gene | 72 | 4.54 | 1.64 | 30 | 2.17 | 0.83 | 2.10 |
| ai-gene-review | 2026-12-07 | single gene | 223 | 3.38 | 1.27 | 10 | 1.60 | 0.90 | 2.11 |
| ai-gene-review | all matched cells | 26 cells | 1437 | 3.48 | 1.43 | 576 | 2.64 | 1.12 | 1.32 |

### Model terms of the regression, with and without task class

The model terms of the least-squares fit below (log2 runs + 1 on size, content, agent, model, author type), fitted per repository: (a) on all pull requests, (b) adding task class, (c) adding task class on the matched window. A model effect that is task mix shrinks from (a) to (b).

| repo | spec | n | term | ×(y+1) | t | R² |
|---|---|---:|---|---:|---:|---:|
| ai-gene-review | a: all | 5112 | model=unknown (vs gpt-rosalind-5.5) | 0.73 | -15.63 | 0.26 |
| ai-gene-review | a: all | 5112 | model=claude-opus-5.5 (vs gpt-rosalind-5.5) | 0.70 | -12.92 | 0.26 |
| ai-gene-review | a: all | 5112 | model=gpt-6 (vs gpt-rosalind-5.5) | 0.82 | -7.66 | 0.26 |
| ai-gene-review | a: all | 5112 | model=claude-fable-5.2 (vs gpt-rosalind-5.5) | 0.68 | -5.78 | 0.26 |
| ai-gene-review | a: all | 5112 | model=claude-opus-5 (vs gpt-rosalind-5.5) | 1.16 | 4.77 | 0.26 |
| ai-gene-review | a: all | 5112 | model=claude-opus-4.8 (vs gpt-rosalind-5.5) | 0.77 | -4.42 | 0.26 |
| ai-gene-review | b: all + task class | 5112 | model=unknown (vs gpt-rosalind-5.5) | 0.74 | -14.96 | 0.27 |
| ai-gene-review | b: all + task class | 5112 | model=claude-opus-5.5 (vs gpt-rosalind-5.5) | 0.69 | -13.37 | 0.27 |
| ai-gene-review | b: all + task class | 5112 | model=gpt-6 (vs gpt-rosalind-5.5) | 0.83 | -7.12 | 0.27 |
| ai-gene-review | b: all + task class | 5112 | model=claude-fable-5.2 (vs gpt-rosalind-5.5) | 0.66 | -6.12 | 0.27 |
| ai-gene-review | b: all + task class | 5112 | model=claude-opus-4.8 (vs gpt-rosalind-5.5) | 0.77 | -4.41 | 0.27 |
| ai-gene-review | b: all + task class | 5112 | model=claude-opus-5 (vs gpt-rosalind-5.5) | 1.14 | 4.04 | 0.27 |
| ai-gene-review | c: from 2026-11-20 + task class | 1862 | model=claude-opus-5.5 (vs gpt-rosalind-5.5) | 0.63 | -7.55 | 0.29 |
| ai-gene-review | c: from 2026-11-20 + task class | 1862 | model=claude-fable-5.2 (vs gpt-rosalind-5.5) | 0.62 | -4.82 | 0.29 |
| ai-gene-review | c: from 2026-11-20 + task class | 1862 | model=unknown (vs gpt-rosalind-5.5) | 0.72 | -4.28 | 0.29 |
| ai-gene-review | c: from 2026-11-20 + task class | 1862 | model=claude-opus-5 (vs gpt-rosalind-5.5) | 0.98 | -0.29 | 0.29 |
| dismech | a: all | 7077 | model=claude-sonnet-5.5 (vs claude-opus-5.5) | 1.50 | 12.53 | 0.56 |
| dismech | a: all | 7077 | model=claude-haiku-5.5 (vs claude-opus-5.5) | 1.48 | 11.02 | 0.56 |
| dismech | a: all | 7077 | model=claude-sonnet-5 (vs claude-opus-5.5) | 1.58 | 9.01 | 0.56 |
| dismech | a: all | 7077 | model=claude-opus-4.8 (vs claude-opus-5.5) | 1.18 | 7.13 | 0.56 |
| dismech | a: all | 7077 | model=claude-opus-5 (vs claude-opus-5.5) | 1.07 | 4.93 | 0.56 |
| dismech | a: all | 7077 | model=claude-fable-5.2 (vs claude-opus-5.5) | 0.85 | -4.91 | 0.56 |
| dismech | a: all | 7077 | model=claude-opus-4-6 (vs claude-opus-5.5) | 1.14 | 3.35 | 0.56 |
| dismech | a: all | 7077 | model=gemini-4-argon (vs claude-opus-5.5) | 0.84 | -3.34 | 0.56 |
| dismech | a: all | 7077 | model=gpt-6 (vs claude-opus-5.5) | 0.88 | -2.57 | 0.56 |
| dismech | a: all | 7077 | model=claude-fable-5.1 (vs claude-opus-5.5) | 1.11 | 2.55 | 0.56 |
| dismech | a: all | 7077 | model=unknown (vs claude-opus-5.5) | 0.94 | -1.90 | 0.56 |
| dismech | a: all | 7077 | model=gemini-3.1-pro (vs claude-opus-5.5) | 1.10 | 1.74 | 0.56 |
| dismech | a: all | 7077 | model=gpt-5 (vs claude-opus-5.5) | 1.11 | 1.55 | 0.56 |
| dismech | a: all | 7077 | model=gpt-6-astra (vs claude-opus-5.5) | 0.97 | -0.71 | 0.56 |
| dismech | a: all | 7077 | model=gemini-4-carbon (vs claude-opus-5.5) | 0.98 | -0.67 | 0.56 |
| dismech | b: all + task class | 7077 | model=claude-sonnet-5.5 (vs claude-opus-5.5) | 1.40 | 10.69 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-haiku-5.5 (vs claude-opus-5.5) | 1.34 | 8.51 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-sonnet-5 (vs claude-opus-5.5) | 1.51 | 8.41 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-opus-4.8 (vs claude-opus-5.5) | 1.17 | 7.19 | 0.60 |
| dismech | b: all + task class | 7077 | model=gpt-6 (vs claude-opus-5.5) | 0.77 | -5.68 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-opus-5 (vs claude-opus-5.5) | 1.07 | 4.99 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-fable-5.2 (vs claude-opus-5.5) | 0.86 | -4.79 | 0.60 |
| dismech | b: all + task class | 7077 | model=gpt-6-astra (vs claude-opus-5.5) | 0.82 | -4.52 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-opus-4-6 (vs claude-opus-5.5) | 1.15 | 3.85 | 0.60 |
| dismech | b: all + task class | 7077 | model=gemini-4-argon (vs claude-opus-5.5) | 0.85 | -3.32 | 0.60 |
| dismech | b: all + task class | 7077 | model=gemini-3.1-pro (vs claude-opus-5.5) | 1.11 | 1.90 | 0.60 |
| dismech | b: all + task class | 7077 | model=claude-fable-5.1 (vs claude-opus-5.5) | 1.06 | 1.51 | 0.60 |
| dismech | b: all + task class | 7077 | model=unknown (vs claude-opus-5.5) | 0.97 | -0.87 | 0.60 |
| dismech | b: all + task class | 7077 | model=gemini-4-carbon (vs claude-opus-5.5) | 0.98 | -0.77 | 0.60 |
| dismech | b: all + task class | 7077 | model=gpt-5 (vs claude-opus-5.5) | 1.00 | 0.07 | 0.60 |
| dismech | c: from 2026-11-20 + task class | 2285 | model=claude-sonnet-5.5 (vs claude-opus-5.5) | 1.30 | 6.46 | 0.55 |
| dismech | c: from 2026-11-20 + task class | 2285 | model=claude-opus-4.8 (vs claude-opus-5.5) | 1.11 | 2.65 | 0.55 |
| dismech | c: from 2026-11-20 + task class | 2285 | model=claude-haiku-5.5 (vs claude-opus-5.5) | 1.13 | 2.32 | 0.55 |
| dismech | c: from 2026-11-20 + task class | 2285 | model=claude-fable-5.2 (vs claude-opus-5.5) | 0.94 | -2.00 | 0.55 |
| dismech | c: from 2026-11-20 + task class | 2285 | model=unknown (vs claude-opus-5.5) | 0.93 | -1.23 | 0.55 |
| dismech | c: from 2026-11-20 + task class | 2285 | model=claude-opus-5 (vs claude-opus-5.5) | 1.01 | 0.68 | 0.55 |

## What it changed

By record type (the most-changed record folder; `(none)` touches no record):

| repo | record_type | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | analysis | 29 | 14.00 | 13.59 | 22.20 | 0.02 | 3.86 | 16.00 | 25.00 | 167.30 |
| ai-gene-review | (root) | 21 | 3.00 | 3.95 | 7.00 | 0.00 | 1.52 | 5.00 | 2.00 | 12.80 |
| ai-gene-review | gocams | 175 | 3.00 | 3.85 | 8.00 | 0.04 | 1.51 | 5.00 | 1.00 | 4.50 |
| ai-gene-review | modules | 90 | 3.00 | 3.79 | 6.10 | 0.02 | 1.68 | 5.00 | 1.00 | 15.85 |
| ai-gene-review | genes | 3813 | 3.00 | 3.66 | 7.00 | 0.75 | 1.55 | 4.00 | 2.00 | 9.20 |
| ai-gene-review | projects | 247 | 2.00 | 3.52 | 6.40 | 0.05 | 1.43 | 4.00 | 1.00 | 10.20 |
| ai-gene-review | (other) | 32 | 3.00 | 3.47 | 5.90 | 0.01 | 1.56 | 5.00 | 2.00 | 12.30 |
| ai-gene-review | publications | 309 | 2.00 | 3.31 | 6.00 | 0.06 | 1.30 | 4.00 | 1.00 | 7.50 |
| ai-gene-review | (none) | 85 | 2.00 | 3.20 | 6.60 | 0.01 | 1.69 | 3.00 | 1.00 | 15.20 |
| ai-gene-review | conf | 22 | 3.00 | 3.14 | 5.00 | 0.00 | 1.14 | 6.00 | 1.00 | 9.65 |
| ai-gene-review | interpro | 89 | 2.00 | 2.85 | 5.00 | 0.01 | 1.26 | 3.00 | 2.00 | 4.70 |
| ai-gene-review | pages | 177 | 1.00 | 2.50 | 5.00 | 0.02 | 0.75 | 2.00 | 0.00 | 3.20 |
| ai-gene-review | issues | 23 | 1.00 | 1.52 | 1.00 | 0.00 | 0.43 | 2.00 | 0.00 | 10.80 |
| dismech | (other) | 100 | 2.00 | 2.86 | 4.00 | 0.02 | 0.55 | 3.00 | 1.00 | 11.30 |
| dismech | research | 1177 | 2.00 | 2.66 | 4.00 | 0.22 | 0.95 | 4.00 | 1.00 | 8.50 |
| dismech | projects | 53 | 2.00 | 2.64 | 4.00 | 0.01 | 0.57 | 3.00 | 1.00 | 14.30 |
| dismech | (root) | 111 | 2.00 | 2.59 | 5.00 | 0.02 | 0.44 | 3.00 | 1.00 | 5.70 |
| dismech | modules | 78 | 2.00 | 2.56 | 4.00 | 0.01 | 0.68 | 4.00 | 1.00 | 10.50 |
| dismech | disorders | 4030 | 2.00 | 2.31 | 4.00 | 0.66 | 0.63 | 4.00 | 1.00 | 17.50 |
| dismech | groupings | 109 | 2.00 | 2.11 | 4.00 | 0.02 | 0.32 | 4.00 | 1.00 | 19.30 |
| dismech | stubs | 146 | 1.00 | 1.55 | 2.00 | 0.02 | 0.23 | 2.50 | 0.50 | 30.55 |
| dismech | (none) | 252 | 1.00 | 1.39 | 3.00 | 0.02 | 0.21 | 2.00 | 0.00 | 4.05 |
| dismech | elements | 41 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.10 |
| dismech | pages | 952 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.20 |
| dismech | dashboard | 28 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.30 |

![record_type](by_record_type.png)

By the kind of file most changed (support files such as history records left out):

| repo | main_kind | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | support | 18 | 2.50 | 5.72 | 13.60 | 0.01 | 3.61 | 6.00 | 1.00 | 24.40 |
| ai-gene-review | tests | 46 | 3.00 | 4.37 | 9.00 | 0.01 | 1.76 | 5.00 | 2.00 | 14.50 |
| ai-gene-review | record | 4953 | 3.00 | 3.62 | 7.00 | 0.97 | 1.49 | 4.00 | 1.00 | 8.60 |
| ai-gene-review | code | 70 | 3.00 | 3.21 | 5.10 | 0.01 | 1.50 | 4.00 | 2.00 | 15.00 |
| ai-gene-review | docs | 6 | 2.00 | 2.83 | 5.50 | 0.00 | 1.83 | 3.00 | 1.00 | 11.95 |
| ai-gene-review | workflow | 17 | 1.00 | 2.29 | 4.80 | 0.00 | 1.24 | 1.00 | 0.00 | 66.40 |
| ai-gene-review | (other) | 2 | 2.00 | 2.00 | 2.80 | 0.00 | 0.50 | 5.50 | 1.00 | 22.45 |
| dismech | docs | 56 | 2.00 | 2.82 | 4.50 | 0.01 | 0.95 | 4.00 | 1.00 | 9.20 |
| dismech | code | 139 | 2.00 | 2.34 | 4.00 | 0.02 | 0.42 | 3.00 | 1.00 | 5.30 |
| dismech | record | 6666 | 2.00 | 2.01 | 4.00 | 0.95 | 0.57 | 3.00 | 1.00 | 10.90 |
| dismech | workflow | 25 | 1.00 | 1.76 | 3.00 | 0.00 | 0.16 | 2.00 | 0.00 | 7.40 |
| dismech | tests | 144 | 1.00 | 1.38 | 3.00 | 0.01 | 0.13 | 2.00 | 1.00 | 3.25 |
| dismech | support | 43 | 0.00 | 0.88 | 2.00 | 0.00 | 0.09 | 0.00 | 0.00 | 2.10 |
| dismech | (other) | 4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.50 | 1.05 |

By size (lines added plus deleted, in quartiles):

| repo | lines_changed | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | (5616.0, 41436219.0] | 1782 | 3.00 | 4.66 | 10.00 | 0.45 | 1.99 | 5.00 | 2.00 | 13.80 |
| ai-gene-review | (1524.0, 5616.0] | 1287 | 3.00 | 3.43 | 6.00 | 0.24 | 1.52 | 4.00 | 2.00 | 7.30 |
| ai-gene-review | (337.0, 1524.0] | 1310 | 2.00 | 3.14 | 5.00 | 0.22 | 1.25 | 5.00 | 1.00 | 7.40 |
| ai-gene-review | (-0.001, 337.0] | 733 | 2.00 | 2.32 | 4.00 | 0.09 | 0.75 | 3.00 | 1.00 | 6.70 |
| dismech | (1524.0, 5616.0] | 1757 | 2.00 | 2.59 | 4.00 | 0.32 | 0.85 | 4.00 | 1.00 | 10.60 |
| dismech | (337.0, 1524.0] | 1739 | 2.00 | 2.25 | 4.00 | 0.28 | 0.65 | 4.00 | 1.00 | 13.90 |
| dismech | (-0.001, 337.0] | 2316 | 2.00 | 1.72 | 3.00 | 0.28 | 0.36 | 3.00 | 1.00 | 13.00 |
| dismech | (5616.0, 41436219.0] | 1265 | 0.00 | 1.35 | 3.00 | 0.12 | 0.40 | 0.00 | 1.00 | 2.80 |

By whether the pull request adds a file (a new record, usually) or only modifies:

| repo | adds_files | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | True | 4992 | 3.00 | 3.64 | 7.00 | 0.98 | 1.52 | 4.00 | 1.00 | 8.70 |
| ai-gene-review | False | 120 | 2.00 | 2.95 | 6.00 | 0.02 | 0.94 | 3.00 | 1.00 | 10.55 |
| dismech | True | 6301 | 2.00 | 2.17 | 4.00 | 0.96 | 0.62 | 3.00 | 1.00 | 11.70 |
| dismech | False | 776 | 0.00 | 0.66 | 2.00 | 0.04 | 0.08 | 0.00 | 0.00 | 1.80 |

By label (a pull request with several labels counts in each):

| repo | label | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | (none) | 5074 | 3.00 | 3.63 | 7.00 | 0.99 | 1.51 | 4.00 | 1.00 | 8.60 |
| ai-gene-review | curation | 31 | 3.00 | 2.94 | 4.00 | 0.00 | 1.13 | 4.00 | 2.00 | 141.90 |
| ai-gene-review | (other) | 17 | 1.00 | 1.65 | 3.00 | 0.00 | 0.71 | 0.00 | 1.00 | 1008.00 |
| dismech | scope-override | 193 | 3.00 | 3.99 | 7.00 | 0.05 | 1.20 | 6.00 | 3.00 | 43.40 |
| dismech | (other) | 44 | 3.00 | 2.61 | 4.00 | 0.01 | 0.30 | 3.50 | 1.00 | 14.80 |
| dismech | medium_effort | 58 | 2.00 | 2.02 | 3.00 | 0.01 | 0.43 | 2.00 | 1.00 | 13.00 |
| dismech | curation | 418 | 2.00 | 1.96 | 3.00 | 0.06 | 0.46 | 2.00 | 1.00 | 12.75 |
| dismech | (none) | 6476 | 2.00 | 1.95 | 4.00 | 0.86 | 0.55 | 3.00 | 1.00 | 10.00 |
| dismech | high_effort | 48 | 1.00 | 1.83 | 4.00 | 0.01 | 0.62 | 2.00 | 0.00 | 12.80 |
| dismech | low_effort | 51 | 1.00 | 1.75 | 3.00 | 0.01 | 0.45 | 2.00 | 0.00 | 9.70 |
| dismech | evidence-claim-mismatch | 40 | 1.00 | 1.38 | 2.10 | 0.00 | 0.10 | 1.00 | 0.00 | 7.50 |

By branch prefix:

| repo | branch_prefix | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | codex | 1284 | 3.00 | 4.41 | 9.00 | 0.31 | 1.88 | 5.00 | 2.00 | 10.60 |
| ai-gene-review | claude | 761 | 3.00 | 3.65 | 6.00 | 0.15 | 1.43 | 5.00 | 2.00 | 26.60 |
| ai-gene-review | (other) | 90 | 2.00 | 3.47 | 7.00 | 0.02 | 1.73 | 4.00 | 1.00 | 7.55 |
| ai-gene-review | cmungall | 2190 | 2.00 | 3.42 | 6.00 | 0.40 | 1.41 | 4.00 | 1.00 | 5.60 |
| ai-gene-review | (none) | 482 | 2.00 | 3.28 | 6.00 | 0.09 | 1.43 | 4.00 | 1.00 | 31.70 |
| ai-gene-review | curation | 29 | 3.00 | 3.07 | 5.40 | 0.00 | 1.31 | 4.00 | 2.00 | 769.80 |
| ai-gene-review | paint | 233 | 2.00 | 2.53 | 4.00 | 0.03 | 0.91 | 3.00 | 1.00 | 0.80 |
| ai-gene-review | auto | 43 | 1.00 | 0.56 | 1.00 | 0.00 | 0.00 | 2.00 | 0.00 | 5.10 |
| dismech | series | 20 | 3.50 | 4.05 | 7.00 | 0.01 | 0.70 | 4.50 | 1.00 | 36.15 |
| dismech | codex | 253 | 2.00 | 2.88 | 5.80 | 0.05 | 1.11 | 3.00 | 1.00 | 31.20 |
| dismech | review | 1276 | 2.00 | 2.53 | 4.00 | 0.23 | 0.96 | 4.00 | 1.00 | 43.85 |
| dismech | cmungall | 199 | 2.00 | 2.47 | 4.00 | 0.03 | 0.38 | 4.00 | 1.00 | 26.60 |
| dismech | caufieldjh | 53 | 2.00 | 2.43 | 4.00 | 0.01 | 0.58 | 3.00 | 1.00 | 6.30 |
| dismech | (none) | 1472 | 2.00 | 2.42 | 4.00 | 0.25 | 0.49 | 3.00 | 1.00 | 8.80 |
| dismech | (other) | 102 | 2.00 | 2.32 | 3.90 | 0.02 | 0.65 | 3.00 | 1.00 | 8.80 |
| dismech | claude | 2013 | 2.00 | 2.20 | 4.00 | 0.31 | 0.61 | 4.00 | 1.00 | 10.10 |
| dismech | curate | 432 | 2.00 | 2.19 | 4.00 | 0.07 | 0.60 | 3.00 | 1.00 | 12.10 |
| dismech | curation | 89 | 2.00 | 1.98 | 3.00 | 0.01 | 0.39 | 3.00 | 1.00 | 25.00 |
| dismech | fix | 59 | 2.00 | 1.83 | 3.00 | 0.01 | 0.46 | 3.00 | 1.00 | 8.50 |
| dismech | ecm | 21 | 1.00 | 1.19 | 2.00 | 0.00 | 0.10 | 1.00 | 0.00 | 6.10 |
| dismech | auto | 1088 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.20 |

## Rank correlations

Spearman correlation of size and content with each cost measure (pull requests pooled).

| repo | feature | agent_runs | review_runs | follow_up_runs | agent_run_minutes | claude_jobs | reviews | changes_requested | comments | thread_chars | commits_after_open | hours_open |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | files | 0.36 | 0.36 | 0.03 | 0.18 | 0.36 | 0.37 | 0.33 | 0.34 | 0.45 | 0.42 | 0.21 |
| ai-gene-review | additions | 0.26 | 0.26 | 0.01 | 0.07 | 0.30 | 0.31 | 0.31 | 0.19 | 0.39 | 0.33 | 0.12 |
| ai-gene-review | deletions | 0.07 | 0.08 | -0.02 | 0.07 | 0.11 | 0.07 | -0.00 | 0.05 | 0.10 | 0.15 | 0.23 |
| ai-gene-review | new_files | 0.35 | 0.35 | 0.04 | 0.17 | 0.34 | 0.37 | 0.36 | 0.32 | 0.44 | 0.39 | 0.13 |
| ai-gene-review | record_files | 0.27 | 0.27 | 0.02 | 0.11 | 0.28 | 0.29 | 0.24 | 0.24 | 0.37 | 0.33 | 0.14 |
| ai-gene-review | churn | 0.27 | 0.27 | 0.01 | 0.07 | 0.31 | 0.32 | 0.31 | 0.19 | 0.39 | 0.34 | 0.13 |
| ai-gene-review | touches_record | 0.05 | 0.05 | 0.01 | 0.04 | 0.03 | 0.03 | 0.04 | 0.04 | 0.05 | 0.05 | -0.03 |
| ai-gene-review | touches_schema | 0.03 | 0.03 | 0.01 | 0.01 | 0.03 | 0.04 | 0.02 | 0.04 | 0.04 | 0.04 | 0.06 |
| ai-gene-review | touches_workflow | -0.01 | -0.01 | 0.03 | -0.01 | -0.00 | -0.01 | -0.02 | -0.02 | -0.00 | 0.00 | 0.03 |
| ai-gene-review | touches_code | 0.08 | 0.08 | -0.02 | -0.04 | 0.08 | 0.10 | 0.02 | 0.08 | 0.12 | 0.15 | 0.10 |
| ai-gene-review | touches_docs | 0.04 | 0.04 | -0.00 | -0.00 | 0.05 | 0.06 | 0.01 | 0.05 | 0.05 | 0.06 | 0.07 |
| ai-gene-review | touches_tests | 0.04 | 0.04 | 0.00 | -0.02 | 0.04 | 0.05 | 0.02 | 0.05 | 0.06 | 0.05 | 0.08 |
| dismech | files | 0.01 | 0.01 | -0.03 | -0.16 | -0.03 | 0.17 | 0.07 | 0.00 | 0.12 | 0.16 | -0.22 |
| dismech | additions | -0.00 | -0.00 | -0.02 | -0.14 | -0.02 | 0.18 | 0.12 | 0.00 | 0.17 | 0.15 | -0.23 |
| dismech | deletions | -0.15 | -0.15 | -0.02 | -0.19 | -0.13 | 0.06 | -0.02 | -0.13 | -0.04 | -0.00 | -0.20 |
| dismech | new_files | 0.37 | 0.37 | -0.03 | 0.19 | 0.33 | 0.36 | 0.32 | 0.35 | 0.49 | 0.37 | 0.10 |
| dismech | record_files | -0.15 | -0.15 | -0.02 | -0.28 | -0.18 | 0.01 | -0.03 | -0.15 | -0.06 | 0.03 | -0.33 |
| dismech | churn | -0.02 | -0.02 | -0.02 | -0.15 | -0.03 | 0.17 | 0.12 | -0.01 | 0.15 | 0.14 | -0.24 |
| dismech | touches_record | 0.09 | 0.09 | 0.01 | 0.11 | 0.10 | 0.07 | 0.12 | 0.10 | 0.13 | 0.07 | 0.10 |
| dismech | touches_schema | 0.02 | 0.02 | -0.00 | -0.02 | 0.01 | 0.02 | -0.01 | 0.01 | -0.00 | 0.03 | -0.00 |
| dismech | touches_workflow | 0.01 | 0.01 | -0.00 | -0.01 | 0.00 | -0.01 | -0.05 | -0.00 | -0.01 | -0.01 | -0.02 |
| dismech | touches_code | -0.36 | -0.36 | -0.01 | -0.39 | -0.36 | -0.18 | -0.25 | -0.37 | -0.37 | -0.19 | -0.37 |
| dismech | touches_docs | 0.07 | 0.07 | -0.01 | 0.01 | 0.05 | 0.04 | -0.01 | 0.05 | 0.03 | 0.07 | -0.02 |
| dismech | touches_tests | 0.04 | 0.04 | 0.00 | -0.02 | 0.04 | 0.05 | -0.05 | 0.03 | 0.02 | 0.06 | -0.00 |

## All features together

Least squares of log2(agent_runs + 1) on the features at once, task class among them (R² = 0.495). `×(y+1)` is the factor on runs + 1 for one unit of the term (one doubling, for the log2 terms; being in the group, for the others), the others held fixed. Sorted by |t|.

| term | coef (log2) | se | ×(y+1) | t |
|---|---:|---:|---:|---:|
| author_type=Bot (vs User) | -0.62 | 0.02 | 0.65 | -28.27 |
| task_class=unclassified (vs single record) | -0.75 | 0.03 | 0.59 | -24.43 |
| repo=ai-gene-review (vs dismech) | 0.45 | 0.04 | 1.37 | 12.71 |
| model=claude-opus-5 (vs claude-opus-5.5) | 0.23 | 0.02 | 1.17 | 12.63 |
| log2(files + 1) | 0.08 | 0.01 | 1.06 | 12.41 |
| model=claude-sonnet-5.5 (vs claude-opus-5.5) | 0.60 | 0.05 | 1.52 | 11.57 |
| touches_docs | 0.41 | 0.04 | 1.33 | 10.69 |
| model=claude-haiku-5.5 (vs claude-opus-5.5) | 0.54 | 0.06 | 1.46 | 9.57 |
| task_class=single gene (vs single record) | -0.37 | 0.04 | 0.78 | -9.21 |
| model=claude-sonnet-5 (vs claude-opus-5.5) | 0.66 | 0.08 | 1.58 | 8.15 |
| touches_tests | 0.24 | 0.03 | 1.18 | 7.82 |
| model=gpt-rosalind-5.5 (vs claude-opus-5.5) | 0.24 | 0.03 | 1.18 | 7.82 |
| agent=antigravity (vs claude-code) | 0.26 | 0.03 | 1.20 | 7.68 |
| model=claude-opus-4.8 (vs claude-opus-5.5) | 0.21 | 0.03 | 1.16 | 6.33 |
| touches_code | -0.12 | 0.02 | 0.92 | -5.42 |
| task_class=project/analysis (vs single record) | -0.22 | 0.04 | 0.86 | -5.34 |
| task_class=multi-gene (vs single record) | -0.22 | 0.04 | 0.86 | -5.10 |
| task_class=GO-CAM (vs single record) | -0.26 | 0.06 | 0.83 | -4.46 |
| task_class=multi record (vs single record) | 0.10 | 0.02 | 1.07 | 4.29 |
| model=claude-opus-4-6 (vs claude-opus-5.5) | 0.26 | 0.06 | 1.19 | 4.14 |
| agent=unknown (vs claude-code) | -0.15 | 0.04 | 0.90 | -3.92 |
| model=claude-fable-5.2 (vs claude-opus-5.5) | -0.17 | 0.05 | 0.89 | -3.74 |
| model=gemini-4-argon (vs claude-opus-5.5) | -0.22 | 0.08 | 0.86 | -2.73 |
| agent=codex (vs claude-code) | 0.07 | 0.03 | 1.05 | 2.59 |
| task_class=family batch (vs single record) | -0.12 | 0.04 | 0.92 | -2.59 |
| model=gemini-3.1-pro (vs claude-opus-5.5) | 0.20 | 0.09 | 1.15 | 2.20 |
| model=claude-fable-5.1 (vs claude-opus-5.5) | 0.10 | 0.06 | 1.07 | 1.77 |
| touches_schema | -0.11 | 0.07 | 0.93 | -1.67 |
| touches_workflow | 0.08 | 0.05 | 1.06 | 1.54 |
| model=gemini-4-carbon (vs claude-opus-5.5) | -0.06 | 0.05 | 0.96 | -1.25 |
| model=gpt-6 (vs claude-opus-5.5) | 0.04 | 0.04 | 1.03 | 1.00 |
| touches_record | 0.36 | 0.41 | 1.28 | 0.87 |
| model=gpt-5 (vs claude-opus-5.5) | 0.07 | 0.09 | 1.05 | 0.75 |
| task_class=module (vs single record) | -0.02 | 0.04 | 0.98 | -0.59 |
| log2(lines changed + 1) | 0.00 | 0.00 | 1.00 | 0.40 |
| task_class=infra (vs single record) | -0.10 | 0.41 | 0.93 | -0.25 |
| new_files > 0 | 0.00 | 0.03 | 1.00 | 0.17 |
| model=unknown (vs claude-opus-5.5) | -0.00 | 0.03 | 1.00 | -0.07 |
| model=gpt-6-astra (vs claude-opus-5.5) | 0.00 | 0.06 | 1.00 | 0.04 |

## The long tail: the 15 costliest pull requests in each repository

| repo | pr | title | author | agent | model | record_type | files | agent_runs | changes_requested | comments | commits_after_open | hours_open |
|---|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| ai-gene-review | [#6499](https://github.com/ai4curation/ai-gene-review/pull/6499) | Audit PseudoCAP shared claims; fix the wbpX/wbpY divergence | cmungall | claude-code | claude-opus-5 | genes | 8 | 44 | 21 | 79 | 43 | 11.6 |
| ai-gene-review | [#7974](https://github.com/ai4curation/ai-gene-review/pull/7974) | Review human NLGN1/NLGN2/NLGN3 PTHR43903 family | cmungall | codex | gpt-rosalind-5.5 | genes | 99 | 40 | 12 | 90 | 25 | 74.2 |
| ai-gene-review | [#7514](https://github.com/ai4curation/ai-gene-review/pull/7514) | Review human ABO PTHR10462 family | cmungall | codex | gpt-rosalind-5.5 | genes | 73 | 36 | 15 | 66 | 16 | 57.2 |
| ai-gene-review | [#7522](https://github.com/ai4curation/ai-gene-review/pull/7522) | Review human IFITM family in PTHR13999 | cmungall | codex | gpt-rosalind-5.5 | genes | 98 | 36 | 13 | 54 | 14 | 48.9 |
| ai-gene-review | [#3229](https://github.com/ai4curation/ai-gene-review/pull/3229) | Epe1: fix JmjC triad claim (H297-E299-Y370, not HVD); PMID:25838386 ro | cmungall | claude-code | claude-opus-5.5 | genes | 104 | 35 | 21 | 64 | 44 | 37.6 |
| ai-gene-review | [#5312](https://github.com/ai4curation/ai-gene-review/pull/5312) | Add AI reviews for ~104 human surface/SurfaceBench genes + SURFACEOME  | cmungall | claude-code | claude-opus-4.8 | genes | 1727 | 35 | 17 | 25 | 45 | 351.8 |
| ai-gene-review | [#7623](https://github.com/ai4curation/ai-gene-review/pull/7623) | Review human NEDD4/SMURF family PTHR11254 | cmungall | codex | gpt-rosalind-5.5 | genes | 147 | 35 | 4 | 65 | 21 | 34.7 |
| ai-gene-review | [#7512](https://github.com/ai4curation/ai-gene-review/pull/7512) | Review human VAMP family PTHR45701 | cmungall | codex | gpt-rosalind-5.5 | genes | 76 | 33 | 10 | 49 | 12 | 49.5 |
| ai-gene-review | [#4819](https://github.com/ai4curation/ai-gene-review/pull/4819) | Add DISMECH metabolic alignment project page and audit scripts | cmungall | claude-code | claude-opus-5 | projects | 37 | 31 | 24 | 56 | 38 | 171.5 |
| ai-gene-review | [#7115](https://github.com/ai4curation/ai-gene-review/pull/7115) | PseudoCAP tier 3 complete: all 142 genes reviewed, and the GO:0016987  | cmungall | claude-code | claude-opus-5 | projects | 10 | 30 | 21 | 64 | 30 | 53.5 |
| ai-gene-review | [#5077](https://github.com/ai4curation/ai-gene-review/pull/5077) | Add 306 validated PANTHER family reviews (PTHR10000-PTHR19999) | cmungall | antigravity | unknown | (none) | 604 | 29 | 26 | 35 | 1 | 1396.6 |
| ai-gene-review | [#7322](https://github.com/ai4curation/ai-gene-review/pull/7322) | Analyze small-GTPase BP value loss | cmungall | claude-code | gpt-rosalind-5.5 | projects | 25 | 29 | 12 | 29 | 12 | 12.8 |
| ai-gene-review | [#6100](https://github.com/ai4curation/ai-gene-review/pull/6100) | Audit bacterial chemotaxis across receptor, reset and motor architectu | cmungall | unknown | unknown | analysis | 508 | 29 | 10 | 48 | 48 | 192.9 |
| ai-gene-review | [#7446](https://github.com/ai4curation/ai-gene-review/pull/7446) | Review human CHP1/CHP2 PTHR46002 family | cmungall | codex | gpt-rosalind-5.5 | genes | 43 | 29 | 10 | 35 | 10 | 60.1 |
| ai-gene-review | [#7281](https://github.com/ai4curation/ai-gene-review/pull/7281) | RIGI (RIG-I): gene review with Singleton-Merten syndrome 2 variant str | cmungall | claude-code | claude-opus-5 | genes | 168 | 29 | 1 | 73 | 30 | 357.7 |
| dismech | [#19705](https://github.com/monarch-initiative/dismech/pull/19705) | Module review 2026-11-28: per-batch findings (in progress) | dragon-ai-agent | claude-code | claude-fable-5.2 | experiments | 87 | 63 | 2 | 3 | 31 | 20.3 |
| dismech | [#13924](https://github.com/monarch-initiative/dismech/pull/13924) | Flesh out mechanism modules: 4 new, 21 extended, ~100 conformance wiri | cmungall | claude-code | claude-opus-5 | (none) | 356 | 19 | 14 | 45 | 21 | 449.6 |
| dismech | [#13860](https://github.com/monarch-initiative/dismech/pull/13860) | Metabolic disorders: causal-gene modelling aligned with ai-gene-review | cmungall | claude-code | claude-opus-5.5 | (none) | 563 | 18 | 1 | 14 | 53 | 7.3 |
| dismech | [#14121](https://github.com/monarch-initiative/dismech/pull/14121) | Curate El Hayek-Chahrour neurodevelopmental disorder (MONDO:0970951) | cmungall | antigravity-cli | gemini | disorders | 9 | 16 | 4 | 8 | 15 | 14.9 |
| dismech | [#13548](https://github.com/monarch-initiative/dismech/pull/13548) | Admit Alliance MOD and NCBIGene identifiers on model and dataset genes | caufieldjh | claude-code | claude-opus-5.5 | disorders | 31 | 15 | 13 | 27 | 13 | 900.0 |
| dismech | [#13381](https://github.com/monarch-initiative/dismech/pull/13381) | Add Serotonin Syndrome (MONDO:0018546) | caufieldjh | claude-code | claude-opus-4.8 | research | 46 | 15 | 4 | 24 | 14 | 9.6 |
| dismech | [#18415](https://github.com/monarch-initiative/dismech/pull/18415) | IMPC project: knockout-disease concordance, IMPC: reference source, an | cmungall | claude-code | claude-opus-5.5 | projects | 60 | 14 | 6 | 17 | 15 | 484.0 |
| dismech | [#11882](https://github.com/monarch-initiative/dismech/pull/11882) | IUIS campaign: Table 10 publication-completeness deep review — Good sy | cmungall | claude-code | claude-opus-5 | disorders | 8 | 14 | 6 | 16 | 5 | 313.7 |
| dismech | [#19826](https://github.com/monarch-initiative/dismech/pull/19826) | Curate the Carey-Fineman-Ziter syndrome series (OMIMPS:254940) | kevinschaper | claude-code | claude-opus-5.5 | disorders | 35 | 14 | 5 | 13 | 4 | 111.6 |
| dismech | [#20153](https://github.com/monarch-initiative/dismech/pull/20153) | Curate the congenital diarrhea series (OMIMPS:214700): grouping and 7  | mellybelly | claude-code | claude-opus-5.5 | disorders | 150 | 13 | 7 | 19 | 10 | 124.6 |
| dismech | [#12669](https://github.com/monarch-initiative/dismech/pull/12669) | curate: gene-defined subtypes under Jeune syndrome and AMC (#12232) | kevinschaper | claude-code | claude-opus-5 | disorders | 41 | 13 | 4 | 27 | 16 | 550.0 |
| dismech | [#19942](https://github.com/monarch-initiative/dismech/pull/19942) | Curate the congenital myopathy series (OMIMPS:117000) | realmarcin | codex | claude-opus-5.5 | disorders | 190 | 13 | 3 | 13 | 24 | 232.2 |
| dismech | [#13029](https://github.com/monarch-initiative/dismech/pull/13029) | Genetics pass (d2g series-068): subtype series under 13 parents | kevinschaper | claude-code | claude-opus-5 | disorders | 38 | 13 | 1 | 35 | 15 | 672.5 |
| dismech | [#12876](https://github.com/monarch-initiative/dismech/pull/12876) | curate(Primary_Ciliary_Dyskinesia): 24 gene-defined subtypes and three | kevinschaper | claude-code | claude-opus-5 | disorders | 47 | 13 | 0 | 21 | 6 | 352.8 |
| dismech | [#14091](https://github.com/monarch-initiative/dismech/pull/14091) | LOINC pass 1 batch M2: code biochemical markers on 23 entries | kevinschaper | claude-code | claude-opus-5.5 | disorders | 47 | 13 | 0 | 17 | 2 | 75.9 |

## Caveats

- Runs are matched to a pull request by the pull request the run names, a `Review PR #N` run title, or (for an `@claude` comment) a unique pull request title; runs on a title shared by two pull requests are dropped.
- Inline review comments are counted, not measured: `thread_chars` is conversation and review-summary text only.
- `hours_open` runs to now for open pull requests, so recent ones look shorter.
- Only the first 100 comments, 40 reviews, 100 commits and 100 files of a pull request are read.
