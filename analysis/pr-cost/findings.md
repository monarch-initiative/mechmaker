# Findings: review cost in ai-gene-review and dismech

From the run of 2026-12-13, over pull requests opened from 2026-09-14 to
2026-12-13: 5,098 in ai4curation/ai-gene-review (aigr) and 7,073 in
monarch-initiative/dismech. The numbers are in [README.md](README.md), which
`just pr-cost` regenerates. This page is written by hand and is not
regenerated.

Cost here is `agent_runs`: the runs of the review, `@claude` and post-review
workflows that did work on a pull request. Each run is one model session.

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

3. **Among the models, codex with gpt-rosalind-5.5 costs most in aigr, and
   claude-opus-5.5 costs least.** gpt-rosalind-5.5 pull requests average 4.9
   runs and 2.1 rounds of requested changes. claude-opus-5.5 pull requests
   average 3.2 runs and 1.2 rounds. Older Claude models (claude-opus-5,
   claude-opus-4.8) cost more than claude-opus-5.5 in both repositories.
   About half of aigr's pull requests name no model: codex commits carry no
   trailer. The agent (codex, claude-code, antigravity) is named for 97% of
   aigr and 80% of dismech.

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

## What might lower the cost

- Review fewer pushes: run the full review once the author asks for it, or
  on the last push of a burst, not on every push.
- Split audits and family-wide batches into smaller pull requests that each
  settle one question.
- Check why gpt-rosalind-5.5 pull requests in aigr draw more requested
  changes, using the long-tail links in the report.

## Not yet measured

- Tokens and cost per run. This needs the agent's session logs.
- Inline review comment text. Only the count is fetched.
- The model behind codex pull requests. aigr's history records may name it in
  their body, which is not fetched.
