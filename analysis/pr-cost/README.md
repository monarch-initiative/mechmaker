# Review cost of agent-authored pull requests

Pull requests opened from 2026-09-14 to 2026-12-13 in dismech (7073), ai-gene-review (5098). Regenerate with `just pr-cost`. Headline findings, written by hand: [findings.md](findings.md). The method is in [scripts/pr_cost.py](../../scripts/pr_cost.py) and [scripts/prcost/](../../scripts/prcost/).

The cost measure throughout is **`agent_runs`**: runs of the agent workflows (review and `@claude` fixes) that did work on the pull request, skipped runs left out. Each is one model session, so it is the nearest thing here to spend.

## Overview

`top 10% share`: the share of a measure's total held by the costliest tenth of pull requests.

| repo | measure | median | p90 | max | total | top 10% share |
|---|---|---:|---:|---:|---:|---:|
| ai-gene-review | agent_runs | 3.0 | 7.0 | 44.0 | 18511.0 | 0.3 |
| ai-gene-review | agent_run_minutes | 40.0 | 222.8 | 1457.9 | 433466.9 | 0.4 |
| ai-gene-review | claude_jobs | 3.0 | 6.0 | 35.0 | 16495.0 | 0.3 |
| ai-gene-review | reviews | 2.0 | 5.0 | 112.0 | 16211.0 | 0.3 |
| ai-gene-review | changes_requested | 1.0 | 3.0 | 26.0 | 7674.0 | 0.3 |
| ai-gene-review | comments | 4.0 | 11.0 | 90.0 | 30515.0 | 0.3 |
| ai-gene-review | thread_chars | 25189.0 | 61777.2 | 604031.0 | 178865536.0 | 0.3 |
| ai-gene-review | commits_after_open | 1.0 | 5.0 | 83.0 | 12904.0 | 0.4 |
| ai-gene-review | hours_open | 8.8 | 143.4 | 2045.6 | 406581.0 | 0.8 |
| dismech | agent_runs | 2.0 | 4.0 | 63.0 | 14131.0 | 0.3 |
| dismech | agent_run_minutes | 19.9 | 165.4 | 1378.5 | 398270.5 | 0.5 |
| dismech | claude_jobs | 2.0 | 4.0 | 34.0 | 14917.0 | 0.3 |
| dismech | reviews | 2.0 | 3.0 | 18.0 | 14407.0 | 0.2 |
| dismech | changes_requested | 0.0 | 1.0 | 14.0 | 3954.0 | 0.4 |
| dismech | comments | 3.0 | 7.0 | 45.0 | 24974.0 | 0.3 |
| dismech | thread_chars | 9640.0 | 22736.4 | 133088.0 | 79623041.0 | 0.3 |
| dismech | commits_after_open | 1.0 | 3.0 | 53.0 | 8359.0 | 0.4 |
| dismech | hours_open | 10.4 | 157.9 | 1969.6 | 412077.0 | 0.7 |

![concentration](concentration.png)

![weekly](weekly.png)

## Rounds of requested changes

Each review asking for changes is a round the author answers with commits, and each push is reviewed again. Runs by the number of such rounds (5 and more together):

| repo | rounds | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | 0 | 851 | 1.00 | 1.67 | 3.00 | 0.08 | 0.00 | 2.00 | 0.00 | 3.80 |
| ai-gene-review | 1 | 2621 | 2.00 | 2.63 | 4.00 | 0.37 | 1.00 | 4.00 | 1.00 | 7.60 |
| ai-gene-review | 2 | 946 | 4.00 | 4.11 | 6.00 | 0.21 | 2.00 | 6.00 | 2.00 | 11.30 |
| ai-gene-review | 3 | 333 | 5.00 | 6.11 | 9.00 | 0.11 | 3.00 | 9.00 | 3.00 | 18.50 |
| ai-gene-review | 4 | 129 | 8.00 | 8.24 | 12.20 | 0.06 | 4.00 | 13.00 | 4.00 | 14.80 |
| ai-gene-review | 5+ | 218 | 13.00 | 14.72 | 24.00 | 0.17 | 7.55 | 22.00 | 8.00 | 28.05 |
| dismech | 0 | 3947 | 1.00 | 1.20 | 3.00 | 0.34 | 0.00 | 2.00 | 0.00 | 5.90 |
| dismech | 1 | 2561 | 2.00 | 2.65 | 4.00 | 0.48 | 1.00 | 4.00 | 1.00 | 19.40 |
| dismech | 2 | 418 | 3.00 | 3.96 | 6.00 | 0.12 | 2.00 | 6.00 | 2.00 | 23.65 |
| dismech | 3 | 91 | 5.00 | 5.46 | 9.00 | 0.04 | 3.00 | 8.00 | 4.00 | 48.50 |
| dismech | 4 | 28 | 6.00 | 6.75 | 10.20 | 0.01 | 4.00 | 9.50 | 6.00 | 133.15 |
| dismech | 5+ | 28 | 8.00 | 9.32 | 14.00 | 0.02 | 6.14 | 13.00 | 7.00 | 280.50 |

## Who wrote it: agent, model, author

Agent comes from history record names (`...Z-<agent>-<hash>.yaml`), the branch prefix, body markers and commit trailers; model from `Co-Authored-By` trailers, then model names in the body and commit messages, then history record names. How much could be named:

| repo | n | agent named | model named | from trailer | from text | from history name |
|---|---:|---:|---:|---:|---:|---:|
| ai-gene-review | 5098 | 0.97 | 0.50 | 0.34 | 0.16 | 0.00 |
| dismech | 7073 | 0.80 | 0.66 | 0.65 | 0.00 | 0.00 |

| repo | agent | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | antigravity | 60 | 3.00 | 4.87 | 11.10 | 0.02 | 2.95 | 5.00 | 1.00 | 16.00 |
| ai-gene-review | unknown | 135 | 2.00 | 4.44 | 13.60 | 0.03 | 1.45 | 3.00 | 1.00 | 10.30 |
| ai-gene-review | codex | 3013 | 3.00 | 3.66 | 7.00 | 0.60 | 1.54 | 4.00 | 1.00 | 6.60 |
| ai-gene-review | claude-code | 1852 | 2.00 | 3.50 | 6.00 | 0.35 | 1.41 | 5.00 | 2.00 | 16.65 |
| ai-gene-review | annotation-reviewer | 23 | 3.00 | 3.17 | 5.00 | 0.00 | 1.57 | 5.00 | 2.00 | 1.40 |
| ai-gene-review | (other) | 15 | 2.00 | 2.93 | 4.60 | 0.00 | 1.33 | 4.00 | 2.00 | 24.60 |
| dismech | (other) | 35 | 3.00 | 3.91 | 9.60 | 0.01 | 1.20 | 4.00 | 1.00 | 12.80 |
| dismech | codex | 563 | 2.00 | 2.47 | 4.00 | 0.10 | 0.63 | 4.00 | 1.00 | 19.10 |
| dismech | antigravity | 571 | 2.00 | 2.40 | 3.00 | 0.10 | 0.88 | 5.00 | 1.00 | 299.60 |
| dismech | claude-code | 4477 | 2.00 | 2.32 | 4.00 | 0.73 | 0.59 | 3.00 | 1.00 | 10.50 |
| dismech | unknown | 1427 | 0.00 | 0.60 | 2.00 | 0.06 | 0.28 | 0.00 | 0.00 | 1.50 |

![agent](by_agent.png)

| repo | model | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | gpt-rosalind-5.5 | 796 | 3.00 | 4.94 | 11.00 | 0.21 | 2.14 | 6.00 | 2.00 | 6.70 |
| ai-gene-review | claude-opus-5 | 442 | 3.00 | 3.94 | 8.00 | 0.09 | 1.77 | 5.00 | 2.00 | 194.10 |
| ai-gene-review | claude-fable-5.1 | 29 | 3.00 | 3.76 | 5.00 | 0.01 | 1.55 | 7.00 | 2.00 | 192.40 |
| ai-gene-review | claude-opus-4.8 | 60 | 3.00 | 3.73 | 5.10 | 0.01 | 1.90 | 5.00 | 2.00 | 9.15 |
| ai-gene-review | claude-fable-5.2 | 52 | 2.00 | 3.73 | 6.00 | 0.01 | 1.48 | 5.00 | 2.00 | 11.40 |
| ai-gene-review | unknown | 2555 | 2.00 | 3.35 | 6.00 | 0.46 | 1.38 | 3.00 | 1.00 | 6.20 |
| ai-gene-review | claude-opus-5.5 | 1154 | 2.00 | 3.24 | 6.00 | 0.20 | 1.23 | 5.00 | 2.00 | 13.95 |
| ai-gene-review | (other) | 10 | 2.00 | 2.50 | 3.10 | 0.00 | 1.10 | 2.00 | 1.00 | 1.90 |
| dismech | claude-sonnet-5 | 52 | 2.00 | 3.52 | 8.90 | 0.01 | 1.15 | 4.00 | 2.00 | 19.70 |
| dismech | (other) | 7 | 3.00 | 3.14 | 4.80 | 0.00 | 1.14 | 7.00 | 2.00 | 178.70 |
| dismech | claude-opus-4.8 | 280 | 3.00 | 2.98 | 5.00 | 0.06 | 1.19 | 4.50 | 2.00 | 9.35 |
| dismech | claude-fable-5.1 | 77 | 2.00 | 2.84 | 6.00 | 0.02 | 0.62 | 4.00 | 1.00 | 14.70 |
| dismech | claude-opus-5 | 1117 | 2.00 | 2.63 | 5.00 | 0.21 | 0.71 | 4.00 | 1.00 | 10.90 |
| dismech | claude-haiku-4.5 | 22 | 2.00 | 2.27 | 3.00 | 0.00 | 1.14 | 4.00 | 1.00 | 23.95 |
| dismech | claude-fable-5.2 | 125 | 1.00 | 2.22 | 3.00 | 0.02 | 0.30 | 3.00 | 0.00 | 9.20 |
| dismech | claude-opus-5.5 | 2677 | 2.00 | 2.16 | 4.00 | 0.41 | 0.54 | 3.00 | 1.00 | 11.30 |
| dismech | claude-sonnet-5.5 | 150 | 2.00 | 2.07 | 3.00 | 0.02 | 0.43 | 2.00 | 1.00 | 13.85 |
| dismech | claude-haiku-5.5 | 126 | 1.00 | 1.80 | 3.00 | 0.02 | 0.42 | 2.00 | 0.00 | 12.35 |
| dismech | unknown | 2440 | 1.00 | 1.35 | 3.00 | 0.23 | 0.44 | 2.00 | 1.00 | 8.20 |

![model](by_model.png)

| repo | author | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | cmungall | 4674 | 3.00 | 3.74 | 7.00 | 0.95 | 1.54 | 4.00 | 1.00 | 7.80 |
| ai-gene-review | dragon-ai-agent | 178 | 3.00 | 3.33 | 5.00 | 0.03 | 1.41 | 6.00 | 2.50 | 49.70 |
| ai-gene-review | (other) | 23 | 2.00 | 2.83 | 4.80 | 0.00 | 1.04 | 4.00 | 1.00 | 598.10 |
| ai-gene-review | ai4c-agent | 223 | 1.00 | 1.61 | 3.00 | 0.02 | 0.85 | 3.00 | 0.00 | 198.70 |
| dismech | kevinschaper | 316 | 3.00 | 4.07 | 9.00 | 0.09 | 0.63 | 5.00 | 2.00 | 32.80 |
| dismech | realmarcin | 280 | 2.00 | 2.97 | 6.00 | 0.06 | 1.05 | 4.00 | 2.00 | 30.40 |
| dismech | evanc1648 | 48 | 2.00 | 2.94 | 5.30 | 0.01 | 0.48 | 5.00 | 1.00 | 16.35 |
| dismech | mellybelly | 31 | 2.00 | 2.90 | 6.00 | 0.01 | 1.03 | 4.00 | 1.00 | 14.80 |
| dismech | tannerzhang | 31 | 3.00 | 2.84 | 4.00 | 0.01 | 0.90 | 4.00 | 2.00 | 47.60 |
| dismech | AO33 | 38 | 2.00 | 2.55 | 4.00 | 0.01 | 0.76 | 4.50 | 1.00 | 20.35 |
| dismech | (other) | 58 | 2.00 | 2.48 | 4.00 | 0.01 | 0.64 | 4.00 | 1.00 | 10.60 |
| dismech | cmungall | 1991 | 2.00 | 2.48 | 4.00 | 0.35 | 0.82 | 4.00 | 1.00 | 30.60 |
| dismech | caufieldjh | 354 | 2.00 | 2.47 | 4.00 | 0.06 | 0.77 | 3.00 | 1.00 | 4.35 |
| dismech | Phillip-a-richmond | 20 | 2.00 | 2.45 | 4.00 | 0.00 | 0.65 | 3.00 | 1.00 | 26.40 |
| dismech | gingin77 | 434 | 2.00 | 2.40 | 4.00 | 0.07 | 0.60 | 4.00 | 1.00 | 6.90 |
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
| dismech | ai4c-agent | 1762 | 0.00 | 0.66 | 2.00 | 0.08 | 0.16 | 0.00 | 0.00 | 2.10 |

![author](by_author.png)

## What it changed

By record type (the most-changed record folder; `(none)` touches no record):

| repo | record_type | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | analysis | 29 | 14.00 | 13.59 | 22.20 | 0.02 | 3.86 | 16.00 | 25.00 | 167.30 |
| ai-gene-review | (root) | 21 | 3.00 | 3.95 | 7.00 | 0.00 | 1.52 | 5.00 | 2.00 | 12.80 |
| ai-gene-review | gocams | 175 | 3.00 | 3.85 | 8.00 | 0.04 | 1.51 | 5.00 | 1.00 | 4.50 |
| ai-gene-review | modules | 89 | 3.00 | 3.80 | 6.20 | 0.02 | 1.69 | 5.00 | 1.00 | 15.30 |
| ai-gene-review | genes | 3803 | 3.00 | 3.67 | 7.00 | 0.75 | 1.55 | 4.00 | 2.00 | 9.30 |
| ai-gene-review | projects | 245 | 2.00 | 3.54 | 6.60 | 0.05 | 1.43 | 4.00 | 1.00 | 10.20 |
| ai-gene-review | (other) | 32 | 3.00 | 3.47 | 5.90 | 0.01 | 1.56 | 5.00 | 2.00 | 12.30 |
| ai-gene-review | publications | 308 | 2.00 | 3.31 | 6.00 | 0.06 | 1.30 | 4.00 | 1.00 | 7.55 |
| ai-gene-review | (none) | 85 | 2.00 | 3.20 | 6.60 | 0.01 | 1.69 | 3.00 | 1.00 | 15.20 |
| ai-gene-review | conf | 22 | 3.00 | 3.14 | 5.00 | 0.00 | 1.14 | 6.00 | 1.00 | 9.65 |
| ai-gene-review | interpro | 89 | 2.00 | 2.83 | 5.00 | 0.01 | 1.24 | 3.00 | 1.00 | 4.70 |
| ai-gene-review | pages | 177 | 1.00 | 2.50 | 5.00 | 0.02 | 0.75 | 2.00 | 0.00 | 3.20 |
| ai-gene-review | issues | 23 | 1.00 | 1.52 | 1.00 | 0.00 | 0.43 | 2.00 | 0.00 | 10.80 |
| dismech | (other) | 100 | 2.00 | 2.86 | 4.00 | 0.02 | 0.55 | 3.00 | 1.00 | 11.30 |
| dismech | research | 1177 | 2.00 | 2.66 | 4.00 | 0.22 | 0.95 | 4.00 | 1.00 | 8.50 |
| dismech | projects | 53 | 2.00 | 2.64 | 4.00 | 0.01 | 0.57 | 3.00 | 1.00 | 14.30 |
| dismech | (root) | 111 | 2.00 | 2.58 | 5.00 | 0.02 | 0.43 | 3.00 | 1.00 | 5.70 |
| dismech | modules | 78 | 2.00 | 2.56 | 4.00 | 0.01 | 0.68 | 4.00 | 1.00 | 10.50 |
| dismech | disorders | 4026 | 2.00 | 2.31 | 4.00 | 0.66 | 0.63 | 4.00 | 1.00 | 17.50 |
| dismech | groupings | 109 | 2.00 | 2.11 | 4.00 | 0.02 | 0.32 | 4.00 | 1.00 | 19.30 |
| dismech | stubs | 146 | 1.00 | 1.55 | 2.00 | 0.02 | 0.23 | 2.50 | 0.50 | 30.55 |
| dismech | (none) | 251 | 1.00 | 1.39 | 3.00 | 0.02 | 0.21 | 2.00 | 0.00 | 4.10 |
| dismech | elements | 41 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.10 |
| dismech | pages | 952 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.20 |
| dismech | dashboard | 29 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.20 |

![record_type](by_record_type.png)

By the kind of file most changed (support files such as history records left out):

| repo | main_kind | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | support | 18 | 2.50 | 5.72 | 13.60 | 0.01 | 3.61 | 6.00 | 1.00 | 24.40 |
| ai-gene-review | tests | 46 | 3.00 | 4.37 | 9.00 | 0.01 | 1.76 | 5.00 | 2.00 | 14.50 |
| ai-gene-review | record | 4940 | 3.00 | 3.63 | 7.00 | 0.97 | 1.50 | 4.00 | 1.00 | 8.60 |
| ai-gene-review | code | 69 | 3.00 | 3.25 | 5.20 | 0.01 | 1.51 | 4.00 | 2.00 | 15.30 |
| ai-gene-review | docs | 6 | 2.00 | 2.83 | 5.50 | 0.00 | 1.83 | 3.00 | 1.00 | 11.95 |
| ai-gene-review | workflow | 17 | 1.00 | 2.29 | 4.80 | 0.00 | 1.24 | 1.00 | 0.00 | 66.40 |
| ai-gene-review | (other) | 2 | 2.00 | 2.00 | 2.80 | 0.00 | 0.50 | 5.50 | 1.00 | 22.45 |
| dismech | docs | 56 | 2.00 | 2.82 | 4.50 | 0.01 | 0.95 | 4.00 | 1.00 | 9.20 |
| dismech | code | 138 | 2.00 | 2.35 | 4.00 | 0.02 | 0.42 | 3.00 | 1.00 | 5.50 |
| dismech | record | 6663 | 2.00 | 2.01 | 4.00 | 0.95 | 0.57 | 3.00 | 1.00 | 10.80 |
| dismech | workflow | 25 | 1.00 | 1.76 | 3.00 | 0.00 | 0.16 | 2.00 | 0.00 | 7.40 |
| dismech | tests | 144 | 1.00 | 1.38 | 3.00 | 0.01 | 0.13 | 2.00 | 1.00 | 3.25 |
| dismech | support | 43 | 0.00 | 0.88 | 2.00 | 0.00 | 0.09 | 0.00 | 0.00 | 2.10 |
| dismech | (other) | 4 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.50 | 1.05 |

By size (lines added plus deleted, in quartiles):

| repo | lines_changed | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | (5621.5, 41436219.0] | 1778 | 3.00 | 4.66 | 10.00 | 0.45 | 1.99 | 5.00 | 2.00 | 13.90 |
| ai-gene-review | (1524.0, 5621.5] | 1286 | 3.00 | 3.43 | 6.00 | 0.24 | 1.53 | 4.00 | 2.00 | 7.30 |
| ai-gene-review | (337.0, 1524.0] | 1304 | 2.00 | 3.15 | 5.00 | 0.22 | 1.25 | 5.00 | 1.00 | 7.50 |
| ai-gene-review | (-0.001, 337.0] | 730 | 2.00 | 2.32 | 4.00 | 0.09 | 0.75 | 3.00 | 1.00 | 6.85 |
| dismech | (1524.0, 5621.5] | 1756 | 2.00 | 2.59 | 4.00 | 0.32 | 0.85 | 4.00 | 1.00 | 10.60 |
| dismech | (337.0, 1524.0] | 1737 | 2.00 | 2.25 | 4.00 | 0.28 | 0.65 | 4.00 | 1.00 | 13.90 |
| dismech | (-0.001, 337.0] | 2315 | 2.00 | 1.72 | 3.00 | 0.28 | 0.35 | 3.00 | 1.00 | 13.00 |
| dismech | (5621.5, 41436219.0] | 1265 | 0.00 | 1.35 | 3.00 | 0.12 | 0.40 | 0.00 | 1.00 | 2.80 |

By whether the pull request adds a file (a new record, usually) or only modifies:

| repo | adds_files | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | True | 4977 | 3.00 | 3.65 | 7.00 | 0.98 | 1.52 | 4.00 | 1.00 | 8.70 |
| ai-gene-review | False | 121 | 2.00 | 2.94 | 6.00 | 0.02 | 0.93 | 3.00 | 1.00 | 10.70 |
| dismech | True | 6298 | 2.00 | 2.16 | 4.00 | 0.96 | 0.62 | 3.00 | 1.00 | 11.70 |
| dismech | False | 775 | 0.00 | 0.66 | 2.00 | 0.04 | 0.08 | 0.00 | 0.00 | 1.80 |

By label (a pull request with several labels counts in each):

| repo | label | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | (none) | 5060 | 3.00 | 3.64 | 7.00 | 0.99 | 1.51 | 4.00 | 1.00 | 8.70 |
| ai-gene-review | curation | 31 | 3.00 | 2.94 | 4.00 | 0.00 | 1.13 | 4.00 | 2.00 | 141.90 |
| ai-gene-review | (other) | 17 | 1.00 | 1.65 | 3.00 | 0.00 | 0.71 | 0.00 | 1.00 | 1007.50 |
| dismech | scope-override | 193 | 3.00 | 3.99 | 7.00 | 0.05 | 1.20 | 6.00 | 3.00 | 43.40 |
| dismech | (other) | 44 | 3.00 | 2.61 | 4.00 | 0.01 | 0.30 | 3.50 | 1.00 | 14.80 |
| dismech | medium_effort | 58 | 2.00 | 1.98 | 3.00 | 0.01 | 0.40 | 2.00 | 1.00 | 13.00 |
| dismech | curation | 417 | 2.00 | 1.95 | 3.00 | 0.06 | 0.45 | 2.00 | 1.00 | 12.70 |
| dismech | (none) | 6473 | 2.00 | 1.95 | 4.00 | 0.86 | 0.55 | 3.00 | 1.00 | 10.00 |
| dismech | high_effort | 47 | 1.00 | 1.81 | 4.00 | 0.01 | 0.60 | 2.00 | 0.00 | 12.70 |
| dismech | low_effort | 51 | 1.00 | 1.75 | 3.00 | 0.01 | 0.45 | 2.00 | 0.00 | 9.70 |
| dismech | evidence-claim-mismatch | 40 | 1.00 | 1.38 | 2.10 | 0.00 | 0.10 | 1.00 | 0.00 | 7.50 |

By branch prefix:

| repo | branch_prefix | n | agent_runs median | agent_runs mean | agent_runs p90 | share of repo total | changes_requested mean | comments median | commits_after_open median | hours_open median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | codex | 1283 | 3.00 | 4.41 | 9.00 | 0.31 | 1.88 | 5.00 | 2.00 | 10.60 |
| ai-gene-review | claude | 761 | 3.00 | 3.65 | 6.00 | 0.15 | 1.42 | 5.00 | 2.00 | 26.60 |
| ai-gene-review | (other) | 90 | 2.00 | 3.47 | 7.00 | 0.02 | 1.73 | 4.00 | 1.00 | 7.55 |
| ai-gene-review | cmungall | 2177 | 2.00 | 3.44 | 6.00 | 0.40 | 1.42 | 4.00 | 1.00 | 5.70 |
| ai-gene-review | (none) | 482 | 2.00 | 3.27 | 6.00 | 0.09 | 1.43 | 4.00 | 1.00 | 31.70 |
| ai-gene-review | curation | 29 | 3.00 | 3.07 | 5.40 | 0.00 | 1.31 | 4.00 | 2.00 | 769.80 |
| ai-gene-review | paint | 233 | 2.00 | 2.53 | 4.00 | 0.03 | 0.91 | 3.00 | 1.00 | 0.80 |
| ai-gene-review | auto | 43 | 1.00 | 0.56 | 1.00 | 0.00 | 0.00 | 2.00 | 0.00 | 5.10 |
| dismech | series | 20 | 3.50 | 4.05 | 7.00 | 0.01 | 0.70 | 4.50 | 1.00 | 36.15 |
| dismech | codex | 252 | 2.00 | 2.86 | 5.00 | 0.05 | 1.11 | 3.00 | 1.00 | 31.15 |
| dismech | review | 1275 | 2.00 | 2.53 | 4.00 | 0.23 | 0.96 | 4.00 | 1.00 | 43.70 |
| dismech | cmungall | 199 | 2.00 | 2.47 | 4.00 | 0.03 | 0.38 | 4.00 | 1.00 | 26.60 |
| dismech | caufieldjh | 53 | 2.00 | 2.43 | 4.00 | 0.01 | 0.58 | 3.00 | 1.00 | 6.30 |
| dismech | (none) | 1469 | 2.00 | 2.42 | 4.00 | 0.25 | 0.49 | 3.00 | 1.00 | 8.80 |
| dismech | (other) | 102 | 2.00 | 2.32 | 3.90 | 0.02 | 0.65 | 3.00 | 1.00 | 8.80 |
| dismech | claude | 2013 | 2.00 | 2.20 | 4.00 | 0.31 | 0.61 | 4.00 | 1.00 | 10.10 |
| dismech | curate | 432 | 2.00 | 2.18 | 4.00 | 0.07 | 0.59 | 3.00 | 1.00 | 12.10 |
| dismech | curation | 89 | 2.00 | 1.98 | 3.00 | 0.01 | 0.39 | 3.00 | 1.00 | 25.00 |
| dismech | fix | 59 | 2.00 | 1.83 | 3.00 | 0.01 | 0.46 | 3.00 | 1.00 | 8.50 |
| dismech | ecm | 21 | 1.00 | 1.19 | 2.00 | 0.00 | 0.10 | 1.00 | 0.00 | 6.10 |
| dismech | auto | 1089 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 1.20 |

## Rank correlations

Spearman correlation of size and content with each cost measure (pull requests pooled).

| repo | feature | agent_runs | agent_run_minutes | claude_jobs | reviews | changes_requested | comments | thread_chars | commits_after_open | hours_open |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ai-gene-review | files | 0.36 | 0.18 | 0.36 | 0.37 | 0.33 | 0.34 | 0.45 | 0.42 | 0.21 |
| ai-gene-review | additions | 0.26 | 0.07 | 0.30 | 0.31 | 0.31 | 0.19 | 0.39 | 0.33 | 0.12 |
| ai-gene-review | deletions | 0.07 | 0.07 | 0.11 | 0.07 | -0.00 | 0.05 | 0.09 | 0.15 | 0.23 |
| ai-gene-review | new_files | 0.35 | 0.17 | 0.34 | 0.37 | 0.36 | 0.32 | 0.44 | 0.39 | 0.13 |
| ai-gene-review | record_files | 0.27 | 0.11 | 0.28 | 0.29 | 0.24 | 0.24 | 0.37 | 0.33 | 0.14 |
| ai-gene-review | churn | 0.27 | 0.07 | 0.30 | 0.31 | 0.31 | 0.19 | 0.39 | 0.34 | 0.13 |
| ai-gene-review | touches_record | 0.05 | 0.04 | 0.03 | 0.03 | 0.04 | 0.04 | 0.05 | 0.05 | -0.03 |
| ai-gene-review | touches_schema | 0.03 | 0.01 | 0.03 | 0.04 | 0.02 | 0.04 | 0.04 | 0.04 | 0.06 |
| ai-gene-review | touches_workflow | -0.01 | -0.02 | -0.00 | -0.01 | -0.02 | -0.02 | -0.00 | 0.00 | 0.03 |
| ai-gene-review | touches_code | 0.08 | -0.04 | 0.08 | 0.10 | 0.02 | 0.08 | 0.12 | 0.15 | 0.10 |
| ai-gene-review | touches_docs | 0.04 | -0.00 | 0.05 | 0.06 | 0.01 | 0.05 | 0.05 | 0.06 | 0.07 |
| ai-gene-review | touches_tests | 0.04 | -0.01 | 0.04 | 0.05 | 0.02 | 0.05 | 0.06 | 0.06 | 0.08 |
| dismech | files | 0.01 | -0.16 | -0.03 | 0.17 | 0.07 | 0.00 | 0.13 | 0.16 | -0.22 |
| dismech | additions | -0.00 | -0.14 | -0.02 | 0.18 | 0.12 | 0.00 | 0.17 | 0.15 | -0.23 |
| dismech | deletions | -0.15 | -0.19 | -0.13 | 0.06 | -0.02 | -0.12 | -0.04 | -0.00 | -0.21 |
| dismech | new_files | 0.37 | 0.19 | 0.33 | 0.36 | 0.32 | 0.36 | 0.49 | 0.37 | 0.10 |
| dismech | record_files | -0.15 | -0.28 | -0.18 | 0.01 | -0.03 | -0.15 | -0.06 | 0.03 | -0.33 |
| dismech | churn | -0.02 | -0.15 | -0.03 | 0.17 | 0.12 | -0.01 | 0.15 | 0.14 | -0.24 |
| dismech | touches_record | 0.09 | 0.11 | 0.10 | 0.07 | 0.11 | 0.10 | 0.13 | 0.07 | 0.10 |
| dismech | touches_schema | 0.02 | -0.02 | 0.01 | 0.02 | -0.01 | 0.01 | -0.00 | 0.04 | -0.00 |
| dismech | touches_workflow | 0.01 | -0.01 | 0.00 | -0.01 | -0.05 | -0.00 | -0.01 | -0.01 | -0.02 |
| dismech | touches_code | -0.36 | -0.39 | -0.36 | -0.18 | -0.25 | -0.37 | -0.37 | -0.19 | -0.37 |
| dismech | touches_docs | 0.07 | 0.01 | 0.05 | 0.04 | -0.01 | 0.05 | 0.03 | 0.07 | -0.02 |
| dismech | touches_tests | 0.04 | -0.02 | 0.04 | 0.05 | -0.05 | 0.03 | 0.02 | 0.06 | -0.00 |

## All features together

Least squares of log2(agent_runs + 1) on the features at once (R² = 0.463). `×(y+1)` is the factor on runs + 1 for one unit of the term (one doubling, for the log2 terms; being in the group, for the others), the others held fixed. Sorted by |t|.

| term | coef (log2) | se | ×(y+1) | t |
|---|---:|---:|---:|---:|
| author_type=Bot (vs User) | -0.83 | 0.02 | 0.56 | -39.65 |
| repo=ai-gene-review (vs dismech) | 0.31 | 0.01 | 1.24 | 21.60 |
| log2(files + 1) | 0.10 | 0.01 | 1.07 | 17.21 |
| model=claude-sonnet-5.5 (vs claude-opus-5.5) | 0.75 | 0.05 | 1.68 | 14.20 |
| agent=unknown (vs claude-code) | -0.42 | 0.03 | 0.75 | -13.20 |
| model=claude-haiku-5.5 (vs claude-opus-5.5) | 0.74 | 0.06 | 1.67 | 12.81 |
| model=claude-opus-5 (vs claude-opus-5.5) | 0.23 | 0.02 | 1.18 | 12.73 |
| touches_code | -0.25 | 0.02 | 0.84 | -11.89 |
| new_files > 0 | 0.31 | 0.03 | 1.24 | 11.56 |
| model=gpt-rosalind-5.5 (vs claude-opus-5.5) | 0.35 | 0.03 | 1.27 | 10.80 |
| model=claude-sonnet-5 (vs claude-opus-5.5) | 0.73 | 0.08 | 1.66 | 8.72 |
| touches_tests | 0.25 | 0.03 | 1.19 | 7.85 |
| agent=antigravity (vs claude-code) | 0.19 | 0.03 | 1.14 | 6.82 |
| model=claude-opus-4.8 (vs claude-opus-5.5) | 0.21 | 0.03 | 1.15 | 6.04 |
| touches_docs | 0.22 | 0.04 | 1.16 | 5.67 |
| log2(lines changed + 1) | -0.02 | 0.00 | 0.99 | -4.04 |
| model=claude-fable-5.2 (vs claude-opus-5.5) | -0.14 | 0.05 | 0.90 | -3.12 |
| model=unknown (vs claude-opus-5.5) | 0.05 | 0.02 | 1.04 | 2.19 |
| model=claude-fable-5.1 (vs claude-opus-5.5) | 0.11 | 0.06 | 1.08 | 1.83 |
| agent=codex (vs claude-code) | -0.03 | 0.02 | 0.98 | -1.20 |
| touches_schema | -0.04 | 0.07 | 0.97 | -0.57 |
| touches_workflow | 0.03 | 0.05 | 1.02 | 0.52 |
| touches_record | -0.02 | 0.04 | 0.99 | -0.47 |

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
| ai-gene-review | [#5077](https://github.com/ai4curation/ai-gene-review/pull/5077) | Add 306 validated PANTHER family reviews (PTHR10000-PTHR19999) | cmungall | antigravity | unknown | (none) | 604 | 29 | 26 | 35 | 1 | 1396.1 |
| ai-gene-review | [#7322](https://github.com/ai4curation/ai-gene-review/pull/7322) | Analyze small-GTPase BP value loss | cmungall | claude-code | unknown | projects | 25 | 29 | 12 | 29 | 12 | 12.8 |
| ai-gene-review | [#6100](https://github.com/ai4curation/ai-gene-review/pull/6100) | Audit bacterial chemotaxis across receptor, reset and motor architectu | cmungall | unknown | unknown | analysis | 508 | 29 | 10 | 48 | 48 | 192.9 |
| ai-gene-review | [#7446](https://github.com/ai4curation/ai-gene-review/pull/7446) | Review human CHP1/CHP2 PTHR46002 family | cmungall | codex | gpt-rosalind-5.5 | genes | 43 | 29 | 10 | 35 | 10 | 60.1 |
| ai-gene-review | [#7281](https://github.com/ai4curation/ai-gene-review/pull/7281) | RIGI (RIG-I): gene review with Singleton-Merten syndrome 2 variant str | cmungall | claude-code | claude-opus-5 | genes | 168 | 29 | 1 | 73 | 30 | 357.2 |
| dismech | [#19705](https://github.com/monarch-initiative/dismech/pull/19705) | Module review 2026-11-28: per-batch findings (in progress) | dragon-ai-agent | claude-code | claude-fable-5.2 | experiments | 87 | 63 | 2 | 3 | 31 | 20.3 |
| dismech | [#13924](https://github.com/monarch-initiative/dismech/pull/13924) | Flesh out mechanism modules: 4 new, 21 extended, ~100 conformance wiri | cmungall | claude-code | claude-opus-5 | (none) | 356 | 19 | 14 | 45 | 21 | 449.6 |
| dismech | [#13860](https://github.com/monarch-initiative/dismech/pull/13860) | Metabolic disorders: causal-gene modelling aligned with ai-gene-review | cmungall | claude-code | claude-opus-5.5 | (none) | 563 | 18 | 1 | 14 | 53 | 7.3 |
| dismech | [#14121](https://github.com/monarch-initiative/dismech/pull/14121) | Curate El Hayek-Chahrour neurodevelopmental disorder (MONDO:0970951) | cmungall | antigravity-cli | unknown | disorders | 9 | 16 | 4 | 8 | 15 | 14.9 |
| dismech | [#13548](https://github.com/monarch-initiative/dismech/pull/13548) | Admit Alliance MOD and NCBIGene identifiers on model and dataset genes | caufieldjh | claude-code | claude-opus-5.5 | disorders | 31 | 15 | 13 | 27 | 13 | 900.0 |
| dismech | [#13381](https://github.com/monarch-initiative/dismech/pull/13381) | Add Serotonin Syndrome (MONDO:0018546) | caufieldjh | claude-code | claude-opus-4.8 | research | 46 | 15 | 4 | 24 | 14 | 9.6 |
| dismech | [#18415](https://github.com/monarch-initiative/dismech/pull/18415) | IMPC project: knockout-disease concordance, IMPC: reference source, an | cmungall | claude-code | claude-opus-5.5 | projects | 60 | 14 | 6 | 17 | 15 | 484.0 |
| dismech | [#11882](https://github.com/monarch-initiative/dismech/pull/11882) | IUIS campaign: Table 10 publication-completeness deep review — Good sy | cmungall | claude-code | claude-opus-5 | disorders | 8 | 14 | 6 | 16 | 5 | 313.7 |
| dismech | [#19826](https://github.com/monarch-initiative/dismech/pull/19826) | Curate the Carey-Fineman-Ziter syndrome series (OMIMPS:254940) | kevinschaper | claude-code | claude-opus-5.5 | disorders | 35 | 14 | 5 | 13 | 4 | 111.6 |
| dismech | [#20153](https://github.com/monarch-initiative/dismech/pull/20153) | Curate the congenital diarrhea series (OMIMPS:214700): grouping and 7  | mellybelly | claude-code | claude-opus-5.5 | disorders | 150 | 13 | 7 | 19 | 10 | 124.6 |
| dismech | [#12669](https://github.com/monarch-initiative/dismech/pull/12669) | curate: gene-defined subtypes under Jeune syndrome and AMC (#12232) | kevinschaper | claude-code | claude-opus-5 | disorders | 41 | 13 | 4 | 27 | 16 | 550.0 |
| dismech | [#19942](https://github.com/monarch-initiative/dismech/pull/19942) | Curate the congenital myopathy series (OMIMPS:117000) | realmarcin | codex | claude-opus-5.5 | disorders | 190 | 13 | 3 | 13 | 24 | 231.6 |
| dismech | [#13029](https://github.com/monarch-initiative/dismech/pull/13029) | Genetics pass (d2g series-068): subtype series under 13 parents | kevinschaper | claude-code | claude-opus-5 | disorders | 38 | 13 | 1 | 35 | 15 | 672.5 |
| dismech | [#12876](https://github.com/monarch-initiative/dismech/pull/12876) | curate(Primary_Ciliary_Dyskinesia): 24 gene-defined subtypes and three | kevinschaper | claude-code | claude-opus-5 | disorders | 47 | 13 | 0 | 21 | 6 | 352.8 |
| dismech | [#14091](https://github.com/monarch-initiative/dismech/pull/14091) | LOINC pass 1 batch M2: code biochemical markers on 23 entries | kevinschaper | claude-code | claude-opus-5.5 | disorders | 47 | 13 | 0 | 17 | 2 | 75.9 |

## Caveats

- Runs are matched to a pull request by the pull request the run names, a `Review PR #N` run title, or (for an `@claude` comment) a unique pull request title; runs on a title shared by two pull requests are dropped.
- Inline review comments are counted, not measured: `thread_chars` is conversation and review-summary text only.
- `hours_open` runs to now for open pull requests, so recent ones look shorter.
- Only the first 100 comments, 40 reviews, 100 commits and 100 files of a pull request are read.
