# Curating GoatMech

## The loop

1. Pick a target. From the source queue, an issue, or a gap in `just report`.
2. Scaffold or open the record. `just new-record [--id ...] --name ... --apply`.
   Each slot the schema requires is a required flag (`just new-record --help`).
   An id with the VBO prefix also goes in `record_term`, with
   the ontology's label: add `--term-label "<label>"`.
3. Research. Fetch every source you cite: `just fetch-reference PMID:NNN`.
   Read what came back. For a thin record in a large literature,
   `just research PROVIDER <stem>` writes a deep-research report to
   `research/`: a list of leads to check, never a source to cite.
4. Write. Terms through `just search-term` and `just term-info`. Quotes
   copied from the fetched text and added with `just add-evidence`, which
   checks each quote against its source before writing it.
5. Validate. `just fill-titles data/goat_breeds/<stem>.yaml --apply` fills
   any missing `reference_title` from the cache. Then
   `just validate data/goat_breeds/<stem>.yaml` until clean. Then set
   `status: PROPOSED`, never `REVIEWED`.
6. Record. Append a `curation_history` event to the record. Add a history
   record with `just new-history ... --apply`.
7. Open a pull request. A person reviews it.

## Evidence

Every claim that could be wrong carries evidence:

```yaml
evidence:
  - reference: PMID:<number>
    reference_title: <title, as fetched>
    supports: SUPPORT        # SUPPORT, REFUTE, PARTIAL, NO_EVIDENCE, WRONG_STATEMENT
    evidence_source: IN_VITRO
    snippet: <exact text from the abstract or full text>
    explanation: <how the quote bears on the claim, in your words>
```

- The description is a claim too. Each fact in it is quoted in
  `description_evidence` (`just add-evidence FILE --at description ...`), or
  stated with evidence in a section. `just compliance` flags a description
  with no `description_evidence`, and review checks each fact.
- The snippet is checked verbatim against the cached source. `...` marks
  omitted text between two exact spans. `[...]` marks an editorial note.
  Nothing else may differ from the source.
- Cite the source that states the claim, not a review that cites a review.
- `REFUTE` evidence is kept. A record that shows disagreement is better
  than one that hides it. Open a `CONTROVERSY` discussion.
- No source found? Say so. Open a `KNOWLEDGE_GAP` discussion. Do not reach.
- Only the abstract is cached, and the claim needs the paper? Add a
  `full_text_request` to the item (see below) for someone with the full text.

### Full-text requests

```yaml
    full_text_request:
      reason: VERIFY_SNIPPET_IN_CONTEXT   # or FIND_SUPPORT, CHECK_FIGURES_TABLES
      note: <what to look for>
      requested_by: <login or agent>       # optional
      claims_to_check:                     # optional: each a target for an excerpt
        - <a specific claim to check against the full text>
```

Only the request is stored. Whether the full text is available is never
written in a record; it is worked out from `references_cache/` and shown on
the record page as a badge, such as "abstract only · closed" or "full text ·
green OA · CC-BY". `just full-text-requests` lists every request with that
badge, its `claims_to_check` under it, and a state: `resolved` (the snippet matches a signed excerpt, or, for
`VERIFY_SNIPPET_IN_CONTEXT` only, validates against cached full text: remove
the request), `read` (full text is cached: read it and act on the request;
a `FIND_SUPPORT` or `CHECK_FIGURES_TABLES` request stays open until someone
does), `refetch` (open access but not cached: `--refetch` tries again), `needs
access`, `not cached`, or `unobtainable`. Set `status: UNOBTAINABLE` when no
one can get the paper, so it stops being retried.

## Terms

- Search, then inspect. Read the definition and the parents before you bind.
- The label is copied from the ontology. `preferred_term` says it your way.
- A term that is not under the enum root fails validation. That usually
  means the wrong term, not the wrong root.
- A missing term is a finding. Record it as a `CURATION_TODO` and consider
  a new-term request to the ontology.

## Status

`DRAFT`, then `PROPOSED` when complete and valid, then `REVIEWED` when a
person accepts it. Agents never set `REVIEWED`. `DEPRECATED` keeps a record
for provenance.
