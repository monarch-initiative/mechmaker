"""just full-text-requests: requests are read from records, availability from the cache."""

import doctest
from pathlib import Path

import pytest

from ingestmech import fulltext
from ingestmech.evidence import _yaml
from ingestmech.validate import load, schema_errors, slugify

EXAMPLE = Path(__file__).parent / "data" / "example_record.yaml"
CACHE = {
    "PMID:1": {"content_type": "full_text_xml", "oa_status": "green", "license": "cc-by"},
    "PMID:2": {"content_type": "abstract_only", "oa_status": "gold", "full_text_attempted": True},
    "PMID:3": {"content_type": "abstract_only", "oa_status": "closed", "full_text_attempted": True},
}


def request(reason="VERIFY_SNIPPET_IN_CONTEXT", **extra):
    return {"reason": reason, "note": "Check the cohort.", **extra}


@pytest.fixture
def record(tmp_path, monkeypatch):
    monkeypatch.setattr(fulltext, "cached_meta", CACHE.get)
    path = tmp_path / f"{slugify(load(EXAMPLE)['name'])}.yaml"
    y = _yaml()
    data = y.load(EXAMPLE.read_text(encoding="utf-8"))
    data["evidence"] = [
        {"reference": "PMID:1", "supports": "SUPPORT", "snippet": "In full.", "full_text_request": request()},
        {"reference": "PMID:2", "supports": "SUPPORT", "snippet": "Abstract.",
         "full_text_request": request("FIND_SUPPORT", requested_by="claude-code",
                                      claims_to_check=["Dose is 5 mg/kg.", "Effect lasts a week."])},
        {"reference": "PMID:3", "supports": "SUPPORT", "snippet": "Closed.",
         "full_text_request": request("CHECK_FIGURES_TABLES")},
        {"reference": "PMID:3", "supports": "SUPPORT", "snippet": "Given up.",
         "full_text_request": request(status="UNOBTAINABLE")},
        {"reference": "PMID:4", "supports": "SUPPORT", "snippet": "Not fetched.",
         "full_text_request": request()},
        {"reference": "PMID:1", "supports": "SUPPORT", "snippet": "No request."},
    ]
    with path.open("w", encoding="utf-8") as fh:
        y.dump(data, fh)
    return path


class Result:
    def __init__(self, valid: bool):
        self.is_valid, self.match_result = valid, None


def test_doctests():
    assert doctest.testmod(fulltext).failed == 0


def test_the_slot_is_in_the_schema(record):
    assert schema_errors(load(record)) == []
    data = load(record)
    data["evidence"][0]["full_text_request"]["status"] = "RESOLVED"  # never stored
    assert schema_errors(data)


def test_requests_are_collected_with_their_cache_entries(record):
    found = fulltext.collect([record])
    assert [r.reference for r in found] == ["PMID:1", "PMID:2", "PMID:3", "PMID:3", "PMID:4"]
    assert found[0].badge == "full text · green OA · CC-BY"
    assert found[2].badge == "abstract only · closed"
    assert found[4].meta is None and found[3].status == "UNOBTAINABLE"
    assert found[1].claims_to_check == ["Dose is 5 mg/kg.", "Effect lasts a week."]
    assert found[0].claims_to_check == []


@pytest.mark.parametrize("valid,states", [
    (True, ["resolved", "refetch", "needs access", "unobtainable", "not cached"]),
    (False, ["read", "refetch", "needs access", "unobtainable", "not cached"]),
])
def test_states(record, valid, states):
    assert [fulltext.state(r, lambda s, ref: Result(valid)) for r in fulltext.collect([record])] == states


@pytest.mark.parametrize("reason,expected", [
    ("VERIFY_SNIPPET_IN_CONTEXT", "resolved"),
    ("FIND_SUPPORT", "read"),  # cached full text alone does not mean anyone found the support
    ("CHECK_FIGURES_TABLES", "read"),
])
def test_only_verify_requests_resolve_on_cached_full_text(reason, expected):
    req = fulltext.Request(Path("x"), "evidence[0]", "PMID:1", "A quote.", reason, None, "OPEN",
                           CACHE["PMID:1"])
    assert fulltext.state(req, lambda s, r: Result(True)) == expected
    assert fulltext.state(req, lambda s, r: Result(True), lambda s, r: True) == "resolved"  # signed


class Validator:
    def __init__(self, config):
        pass

    def validate(self, snippet, reference):
        return Result(reference == "PMID:1")


def test_cli_lists_requests_by_state(record, monkeypatch, capsys):
    monkeypatch.setattr(fulltext, "SupportingTextValidator", Validator)
    assert fulltext.main([str(record)]) == 0
    out = capsys.readouterr().out
    assert "resolved (1)" in out
    assert "PMID:1  [full text · green OA · CC-BY]  VERIFY_SNIPPET_IN_CONTEXT" in out
    assert "refetch (1)" in out and "Pass --refetch" in out
    assert "      check: Dose is 5 mg/kg.\n      check: Effect lasts a week." in out
    assert "5 request(s): 1 resolved, 1 refetch, 1 needs access, 1 not cached, 1 unobtainable." in out
