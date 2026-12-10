"""Full-text requests, and what the reference cache says about each source's full text.

    python -m <slug>.fulltext                  # every open request, triaged; offline
    python -m <slug>.fulltext --refetch        # also retry the open-access fetch where it helps

An evidence item carries a `full_text_request` when its claim needs someone
with the full text: to read the snippet in context, to find support the
abstract lacks, or to check a figure or table. Its optional
`claims_to_check` lists the specific claims to check against the full text,
each a target for an excerpt; they are printed under the request. Only the
request is stored. Whether full text is available is never written into a record; it is worked
out from the reference's entry in references_cache/ (content_type,
full_text_attempted, full_text_declined, oa_status, license), here and on the
record pages. A request is resolved, never by an edit, but when its snippet
matches a signed excerpt or, for VERIFY_SNIPPET_IN_CONTEXT only, validates
against cached full text; then the request can be removed. FIND_SUPPORT and
CHECK_FIGURES_TABLES stay open until someone acts on them, for example by
adding a snippet or signed excerpt that answers them: a cached full text
does not mean anyone found the support or checked the figures. A request no
one can fill is marked `status: UNOBTAINABLE`, so it stops being retried.

Each request is listed with its state:

  resolved      a signed excerpt holds the snippet; or, for VERIFY_SNIPPET_IN_CONTEXT
                only, it validates against cached full text
  read          full text is cached and the request is not resolved: read it and act
  refetch       open access, but no full text cached: the public fetch may have missed it
  needs access  closed or unknown: needs someone with access to the full text
  not cached    the reference is not in references_cache/: `just fetch-reference` it
  unobtainable  marked so; not retried

Only the public tier is here. A Mech with a private full-text store (such as
signed excerpts from a claimstore) adds its own steps to `just full-text-requests`.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

from linkml_reference_validator.cli.shared import load_validation_config
from linkml_reference_validator.etl.reference_fetcher import NEEDS_FULL_TEXT_TYPES, ReferenceFetcher
from linkml_reference_validator.validation.supporting_text_validator import SupportingTextValidator

from .paths import REPO_ROOT
from .validate import _evidence_items, cached_meta, iter_records, load

CONFIG = REPO_ROOT / ".linkml-reference-validator.yaml"
STATES = ("resolved", "read", "refetch", "needs access", "not cached", "unobtainable")


def availability(meta: dict | None) -> str | None:
    """A short badge for a source's full text, worked out from its cache entry.

    None for a source that is not a paper (a web page, a file) or is not cached.

    >>> availability({"content_type": "abstract_only", "oa_status": "closed", "full_text_attempted": True})
    'abstract only · closed'
    >>> availability({"content_type": "full_text_xml", "oa_status": "green", "license": "cc-by"})
    'full text · green OA · CC-BY'
    >>> availability({"content_type": "abstract_only", "oa_status": "bronze", "full_text_declined": "bronze"})
    'abstract only · bronze OA · declined'
    >>> availability({"content_type": "abstract_only", "oa_status": "green"})
    'abstract only · green OA · not yet tried'
    >>> availability({"content_type": "full_text_pdf"})
    'full text'
    >>> availability({"content_type": "url"}) is None
    True
    >>> availability(None) is None
    True
    """
    if not meta:
        return None
    kind = str(meta.get("content_type", ""))
    if kind.startswith("full_text"):
        parts = ["full text"]
    elif kind in NEEDS_FULL_TEXT_TYPES:
        parts = [kind.replace("_", " ")]
    else:
        return None
    oa = meta.get("oa_status")
    if oa:
        parts.append("closed" if oa == "closed" else f"{oa} OA")
    licence = meta.get("license")
    if licence:
        parts.append(licence.upper() if str(licence).lower().startswith("cc") else str(licence))
    if kind in NEEDS_FULL_TEXT_TYPES:
        if meta.get("full_text_declined"):
            parts.append("declined")
        elif not meta.get("full_text_attempted"):
            parts.append("not yet tried")
    return " · ".join(parts)


@dataclass
class Request:
    """One evidence item's full-text request, with what the cache says about its source."""

    path: Path
    where: str
    reference: str
    snippet: str | None
    reason: str
    note: str | None
    status: str
    meta: dict | None
    claims_to_check: list[str] = field(default_factory=list)

    @property
    def badge(self) -> str | None:
        return availability(self.meta)


def collect(paths: list[Path]) -> list[Request]:
    """Every full-text request in these records, in file order."""
    found = []
    for path in paths:
        for where, ev in _evidence_items(load(path)):
            req = ev.get("full_text_request")
            if not req:
                continue
            ref = str(ev["reference"])
            found.append(Request(path, where, ref, ev.get("snippet"), req["reason"], req.get("note"),
                                 req.get("status", "OPEN"), cached_meta(ref),
                                 list(req.get("claims_to_check") or [])))
    return found


def _config(offline: bool):
    """linkml-reference-validator's settings; offline, it serves the cache as it stands."""
    config = load_validation_config(CONFIG if CONFIG.exists() else None)
    config.cache_dir = REPO_ROOT / config.cache_dir
    config.trust_cached_entries = offline
    return config


def state(req: Request, check, signed=lambda snippet, reference: False) -> str:
    """Where a request stands. The same rule as DisMech's `just full-text-requests`.

    `check(snippet, reference)` is the validator's result. `signed(snippet,
    reference)` says whether the snippet is exactly a signed excerpt; a Mech
    with a signed-excerpt store passes it, since the validator stops at the
    first match and a snippet also in the abstract never reaches the store.

    A signed excerpt resolves any request. Public full text in the cache
    resolves only VERIFY_SNIPPET_IN_CONTEXT, when the snippet validates against
    it: a cached full text also holds the abstract, so a snippet validating
    there says nothing about a table or about support the abstract lacked.
    FIND_SUPPORT and CHECK_FIGURES_TABLES on a cached full text stay `read`
    until someone reads it and acts on the request.

    >>> found = lambda s, r: type("R", (), {"is_valid": True, "match_result": None})()
    >>> missing = lambda s, r: type("R", (), {"is_valid": False, "match_result": None})()
    >>> full = {"content_type": "full_text_xml"}
    >>> def req(reason, meta, snippet="a quote", status="OPEN"):
    ...     return Request(Path("x"), "evidence[0]", "PMID:1", snippet, reason, None, status, meta)
    >>> state(req("VERIFY_SNIPPET_IN_CONTEXT", full), found)
    'resolved'
    >>> state(req("FIND_SUPPORT", full), found), state(req("CHECK_FIGURES_TABLES", full), found)
    ('read', 'read')
    >>> state(req("VERIFY_SNIPPET_IN_CONTEXT", full), missing)
    'read'
    >>> state(req("FIND_SUPPORT", full), found, lambda s, r: True)
    'resolved'
    >>> via_signed = lambda s, r: type("R", (), {"is_valid": True,
    ...     "match_result": type("M", (), {"match_location": "signed_excerpts"})()})()
    >>> state(req("FIND_SUPPORT", {"content_type": "abstract_only"}), via_signed)
    'resolved'
    >>> green = {"content_type": "abstract_only", "oa_status": "green"}
    >>> state(req("VERIFY_SNIPPET_IN_CONTEXT", green), found), state(req("FIND_SUPPORT", green), missing)
    ('refetch', 'refetch')
    >>> state(req("FIND_SUPPORT", {"content_type": "abstract_only"}), missing)
    'needs access'
    >>> state(req("FIND_SUPPORT", None, None, "UNOBTAINABLE"), missing)
    'unobtainable'
    """
    if req.status == "UNOBTAINABLE":
        return "unobtainable"
    if req.meta is None:
        return "not cached"
    full = str(req.meta.get("content_type", "")).startswith("full_text")
    if req.snippet:
        result = check(req.snippet, req.reference)
        via_signed = getattr(result.match_result, "match_location", None) == "signed_excerpts"
        if via_signed or signed(req.snippet, req.reference):
            return "resolved"
        if result.is_valid and full and req.reason == "VERIFY_SNIPPET_IN_CONTEXT":
            return "resolved"
    if full:
        return "read"
    oa = req.meta.get("oa_status")
    if oa and oa != "closed" and not req.meta.get("full_text_declined"):
        return "refetch"
    return "needs access"


def refetch(references: list[str]) -> None:
    """Fetch these references again, so the full-text chain gets another try."""
    fetcher = ReferenceFetcher(_config(offline=False))
    for ref in references:
        fetcher.fetch(ref, force_refresh=True)
        print(f"  {ref}: {availability(cached_meta(ref))}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="*", type=Path, help="records; default every record")
    parser.add_argument("--refetch", action="store_true",
                        help="fetch again the open-access references with no full text cached (network)")
    args = parser.parse_args(argv)

    paths = [p.resolve() for p in args.files] or iter_records()
    requests = collect(paths)
    if not requests:
        print("No full-text requests.")
        return 0
    check = SupportingTextValidator(_config(offline=True)).validate
    by_state: dict[str, list[Request]] = {s: [] for s in STATES}
    for req in requests:
        by_state[state(req, check)].append(req)
    for name in STATES:
        if not by_state[name]:
            continue
        print(f"\n{name} ({len(by_state[name])})")
        for req in by_state[name]:
            rel = req.path.relative_to(REPO_ROOT) if req.path.is_relative_to(REPO_ROOT) else req.path
            badge = f"  [{req.badge}]" if req.badge else ""
            note = f"  {req.note}" if req.note else ""
            print(f"  {req.reference}{badge}  {req.reason}  {rel}:{req.where}{note}")
            for claim in req.claims_to_check:
                print(f"      check: {claim}")
    if by_state["resolved"]:
        print("\nResolved requests can be removed: a signed excerpt or the full text confirms the snippet.")
    if by_state["refetch"]:
        if args.refetch:
            print("\nFetching again:")
            refetch(sorted({r.reference for r in by_state["refetch"]}))
        else:
            print("\nPass --refetch to retry the open-access fetch for those marked refetch.")
    print(f"\n{len(requests)} request(s): "
          + ", ".join(f"{len(v)} {k}" for k, v in by_state.items() if v) + ".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
