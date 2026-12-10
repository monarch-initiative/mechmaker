---
name: evidence-references
description: >-
  Find, fetch, quote and validate the evidence behind a claim in GoatMech.
  Use when adding or fixing an `evidence` item, when a snippet fails
  reference validation, when choosing between sources, or when asked whether
  a claim is supported.
---

# Evidence and references

Every evidence item is checked by `linkml-reference-validator`. It fetches
the cited source, caches it under `references_cache/`, and requires the
snippet to appear in it verbatim.

## Writing an item

1. Find a primary source that states the claim. Prefer the paper that
   showed it over a review that repeats it.
2. Fetch it and read it:

   ```bash
   just fetch-reference PMID:<n>
   ```

3. Copy the snippet from the fetched text. `...` joins two exact spans.
   `[...]` marks an editorial note. Nothing else may differ.
4. Add it with `just add-evidence`. `--at` names where it goes: `record` for
   the record's own evidence, or a path to one entry of a section, such as
   `<section>[0]` or `<section>[2].<subsection>[1]`:

   ```bash
   just add-evidence data/goat_breeds/<stem>.yaml --at <place> \
     --ref PMID:<n> --snippet "<verbatim>" --source <EvidenceSourceEnum value> \
     --explanation "<how it bears on the claim>" --model <model-id>
   ```

   That is a dry run: it fetches the source if needed, checks the quote with
   the same validator `just validate` uses, fills `reference_title`, and
   prints the diff. Add `--apply` to write it. It also appends a
   `curation_history` event, and refuses a quote it cannot find, a
   duplicate, or a place the schema gives no `evidence`.

   The item it writes:

   ```yaml
   - reference: PMID:<n>
     reference_title: <as fetched>
     supports: SUPPORT
     evidence_source: <EvidenceSourceEnum value>
     snippet: <verbatim>
     explanation: <how it bears on the claim>
   ```

   An item written another way, by hand or by a conversion script, gets its
   title from the cache with `just fill-titles <file> --apply`.

5. Validate the whole record once its evidence is in:

   ```bash
   just validate data/goat_breeds/<stem>.yaml
   ```

## `supports`

| Value | When |
|---|---|
| `SUPPORT` | The quote states or directly shows the claim. |
| `PARTIAL` | It supports part of the claim, or with a caveat that matters. |
| `REFUTE` | It contradicts the claim. Keep it. Open a `CONTROVERSY` discussion. |
| `NO_EVIDENCE` | Relevant context that does not bear on the claim. |
| `WRONG_STATEMENT` | The claim was found wrong. Kept for provenance. |

## When validation fails

- **Snippet not found.** Your quote differs from the source. Fetch again and
  copy. If the text is in the full paper but only the abstract is cached,
  quote the abstract or find an open-access copy. Do not paraphrase. If the
  claim still needs the paper, add a full-text request (below).
- **Reference not found.** The identifier is wrong. Search PubMed for the
  title. Never adjust digits until something resolves.
- **Unknown prefix.** The reference type is not supported by the validator.
  Use a PMID or DOI for the same work.

## When the claim needs the full text

Only an abstract is cached for many papers. When a claim needs more than
the abstract gives, add a `full_text_request` to its evidence item, so
someone with the full text can check it:

```yaml
- reference: PMID:<n>
  supports: SUPPORT
  snippet: <verbatim, from the abstract>
  full_text_request:
    reason: VERIFY_SNIPPET_IN_CONTEXT
    note: <what to look for>
    requested_by: <your harness name>
    claims_to_check:
      - <a specific claim the full text should settle>
```

`claims_to_check` is optional: list each specific claim the reader should
check against the full text, one per entry, written so it can be found or
refuted. Each becomes a target for an excerpt.

| `reason` | When |
|---|---|
| `VERIFY_SNIPPET_IN_CONTEXT` | The snippet is quoted, but its context (the population, the condition, a caveat) needs checking. |
| `FIND_SUPPORT` | The abstract does not state the claim; the paper likely does. |
| `CHECK_FIGURES_TABLES` | The claim rests on a figure or table. |

Never write whether the full text is available (no `full_text_unavailable`
flag): that is worked out from the reference's entry in `references_cache/`
(its `content_type`, `oa_status`, `license`, `full_text_attempted`), and
shown as a badge on the record page, such as "abstract only · closed".
Nor is a request ever marked resolved: it is resolved when its snippet
matches a signed excerpt or, for `VERIFY_SNIPPET_IN_CONTEXT` only, validates
against cached full text. A `FIND_SUPPORT` or `CHECK_FIGURES_TABLES` request
stays open until someone acts on it: a cached full text does not mean anyone
found the support or checked the figures.

```bash
just full-text-requests             # every request, with its badge and state
just full-text-requests --refetch   # retry the open-access fetch where it may have missed
```

Remove a request listed as `resolved`. Read the full text of one listed as
`read` and act on it: add the snippet that supports the claim, or check the
figure or table, then remove the request. Set `status: UNOBTAINABLE` on one no one can get, so it is not
retried.

## When no source exists

Do not reach. Write the claim as a `KNOWLEDGE_GAP` discussion with
`rationale` saying what evidence would settle it. Sketch a
`proposed_experiments` entry if one is obvious.
