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
