# Findings: review cost in ai-gene-review and dismech

From the run of 2026-12-13, over pull requests opened from 2026-09-14 to
2026-12-13: 5,112 in ai4curation/ai-gene-review (aigr) and 7,077 in
monarch-initiative/dismech. The numbers are in [README.md](README.md), which
`just pr-cost` regenerates. This page is written by hand and is not
regenerated.

Cost here is `agent_runs`: the runs of the review, `@claude` and post-review
workflows that did work on a pull request. Each run is one Claude session on
the reviewer's account. **This is reviewer-side cost only.** The session that
wrote a pull request is not measured: Codex sessions (gpt-rosalind-5.5,
gpt-6) are paid on the LBL OpenAI account, and so is the Codex pre-review gate
that gpt-rosalind-5.5 pull requests pass before the Claude reviewer. Nothing
here is a total cost.

1. **Most of the cost comes from rounds of requested changes.** Each review
   that asks for changes adds about 1.3 to 1.5 runs. In aigr, a pull request
   with no such round averages 1.7 runs, one with two rounds 4.1, and one with
   five or more 14.7. aigr pull requests with two or more rounds are 32% of
   pull requests and 55% of runs. In dismech they are 8% of pull requests and
   18% of runs. Commits pushed after opening track runs closely (Spearman
   0.89 in aigr, 0.88 in dismech), because each push is reviewed again.

2. **aigr costs about 1.6 times what dismech does per pull request.** aigr
   averages 3.6 runs per pull request (median 3) and dismech 2.0 (median 2).
   The reviewer asks aigr for changes 1.5 times per pull request and dismech
   0.6 times. With agent, model, size and content held fixed, being in aigr
   still multiplies runs + 1 by about 1.24.

3. **gpt-rosalind-5.5 pull requests draw more reviewer runs than
   claude-opus-5.5 ones, within every task class and in the matched
   window.** See "gpt-rosalind-5.5 and task mix" below. Older Claude models
   (claude-opus-5, claude-opus-4.8) also cost more than claude-opus-5.5 in
   both repositories. Reading the `model:` field of history records raised
   the share of pull requests with a named model from 50% to 82% in aigr,
   and from 66% to 75% in dismech. The agent (codex, claude-code,
   antigravity) is named for 97% of aigr and 80% of dismech.

4. **The long tail is open-ended work, not big diffs.** Size matters little:
   lines changed have a Spearman correlation with runs of 0.27 in aigr and
   about 0 in dismech, and once the number of files is held fixed, more lines
   do not add runs. In aigr, the costliest
   pull requests are audits and multi-gene or whole-family batches: the
   `analysis/` record type averages 13.6 runs, and pull requests that add
   files cost more than ones that only modify. In dismech, the single
   costliest pull request is an in-progress batch of module reviews (#19705,
   63 runs, 31 commits after opening). The costliest tenth of pull requests
   accounts for about 30% of runs in both repositories. Cost is spread
   broadly, not concentrated in a few outliers.

5. **Pull requests opened by the bot account cost little.** In dismech, pull
   requests opened by ai4c-agent average 0.7 runs, against 2.4 for those
   opened by people's accounts. Most of them are `auto/` branches that are
   not reviewed. In aigr, ai4c-agent pull requests average 1.6 runs, against
   3.7 for cmungall's. Labels are almost unused (93% of pull requests have none), so
   they explain nothing yet.

## gpt-rosalind-5.5 and task mix

The worry: gpt-rosalind-5.5 does most of aigr's family and multi-gene
batches, the costliest kind of work whatever the model, so its higher cost
could be task mix. It is not, as far as these data go. All figures are
reviewer-side runs (`agent_runs`) in aigr.

Each pull request gets a task class from its paths, and failing those its
title. The rules are in the report. aigr: single gene 2,167, multi-gene 908,
project/analysis 707, family batch 632, module 360, GO-CAM 179, infra 83,
unclassified 76 (1.5%).

**Within task class, over all 90 days** (mean runs per pull request, n):

| task class | gpt-rosalind-5.5 | claude-opus-5.5 | gpt-6 |
|---|---|---|---|
| single gene | 3.19 (835) | 2.17 (284) | 2.99 (317) |
| multi-gene | 4.95 (426) | 3.95 (282) | 5.70 (10) |
| family batch | 5.62 (355) | 3.34 (155) | – |
| module | 3.67 (94) | 3.30 (133) | – |
| GO-CAM | 3.67 (151) | 3.10 (20) | – |
| project/analysis | 4.34 (148) | 3.67 (219) | 2.18 (44) |

**Matched window: opened from 2026-11-20**, when both models were active
under the stricter reviewer rules:

| task class | gpt-rosalind-5.5 | claude-opus-5.5 |
|---|---|---|
| single gene | 3.49 (522) | 1.95 (20) |
| multi-gene | 6.72 (243) | 2.25 (52) |
| family batch | 5.66 (351) | 2.93 (15) |
| module | 4.11 (53) | 2.76 (25) |
| GO-CAM | 3.67 (151) | 2.46 (13) |
| project/analysis | 3.95 (39) | 2.97 (61) |

In the regression on log2(runs + 1), claude-opus-5.5 against
gpt-rosalind-5.5 is ×0.70 with no task class, ×0.69 with task class, and
×0.63 with task class in the matched window. Adding task class does not
shrink the gap. When the two are compared only in the same week and task
class (26 cells), gpt-rosalind-5.5 averages 3.48 runs against 2.64 for
claude-opus-5.5, reweighted to the same mix: ×1.32. The gap is small up to
mid-November (cell ratios mostly 0.9 to 1.35) and wide from 2026-11-23
(1.3 to 2.8). The extra runs are review runs after pushes, not `@claude`
follow-ups. In the matched window, gpt-rosalind-5.5 family batches draw 2.8
rounds of requested changes, against 1.1 for claude-opus-5.5.

**gpt-6 against gpt-rosalind-5.5**, the choice for aigr's Codex sessions:
gpt-6 wrote 381 aigr pull requests, nearly all from 2026-09-28 to
2026-11-08, and almost none from 2026-11-09 on. So there is no matched-window
estimate. In the 7 week-by-class cells where both wrote five or more pull
requests (254 gpt-6, 325 gpt-rosalind-5.5, mostly single genes), gpt-6
averages 2.81 runs against 3.02 (×0.93), but 1.36 rounds of requested
changes against 1.07. The regression gives gpt-6 ×0.83 on runs + 1. On
single-gene reviews the two are about even (2.99 against 3.19 over the 90
days). gpt-6's lower average comes mostly from project/analysis work (2.18
runs, n=44). Read this as no clear difference on reviewer-side cost, not as
evidence for either model.

**What limits the comparison**

- Model is tangled with workflow. gpt-rosalind-5.5 pull requests come from
  the Ros-orchestrate sessions (mostly `codex/` and `cmungall/` branches),
  pass a Codex pre-review gate, and must carry the PANTHER family review
  file. claude-opus-5.5 pull requests mostly come from interactive Claude
  Code sessions. A model term picks up the whole pipeline, not the model
  alone.
- In the matched window, claude-opus-5.5 has few pull requests in some
  classes (13 to 61). gpt-rosalind-5.5 wrote 1,362 aigr pull requests in
  the same weeks, so the reviewer's load and rules differ by volume as well.
- Authoring cost and the pre-review gate's cost are on the OpenAI account and
  are not measured. A model that is cheaper to run but draws more review
  rounds, or the reverse, is only half seen.
- Task class comes from path and title rules: 1.5% of aigr is unclassified.
  In dismech, 19% is unclassified, mostly `auto/` bot pull requests. A family
  batch is a pull request with a PANTHER family review file, whatever its
  size.
- Pull requests with no named model are left out of the model comparison:
  18% of aigr after history records were read.

## What might lower the cost

- Review fewer pushes: run the full review once the author asks for it, or
  on the last push of a burst, not on every push.
- Split audits and family-wide batches into smaller pull requests that each
  settle one question.
- Find out what changed for gpt-rosalind-5.5 pull requests around
  2026-11-20, when their reviewer cost rose against claude-opus-5.5. Its
  multi-gene and family batches draw about 2.9 and 2.8 rounds of requested
  changes. The long-tail links in the report are a place to start.

## Not yet measured

- Tokens and cost per run. This needs the agent's session logs.
- Inline review comment text. Only the count is fetched.
- The authoring side: Codex (OpenAI account) and Claude Code sessions, and
  the Codex pre-review gate.
