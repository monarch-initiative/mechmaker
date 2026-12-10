"""The record browser's layout rules: labels, links, tables, cards, escaping."""

from pathlib import Path

import pytest

from ingestmech import render, shapes


@pytest.fixture(autouse=True)
def schema(monkeypatch):
    slots = {"spdx_id": ("SPDX id", "SPDX license identifier."), "horn_status": (None, "Horned or not.")}
    values = {"HORNED": "Normally horned.", "SUPPORT": "SUPPORT"}
    monkeypatch.setattr(render, "schema_info", lambda: (slots, values))


def test_labels_are_readable():
    assert render.label("horn_status") == "Horn status"
    assert render.label("spdx_id") == "SPDX id"  # a schema title wins
    assert render.help_text("horn_status") == "Horned or not."


@pytest.mark.parametrize("ref,url", [
    ("PMID:123", "https://pubmed.ncbi.nlm.nih.gov/123"),
    ("WIKIPEDIA:Boer_goat", "https://en.wikipedia.org/wiki/Boer_goat"),
    ("url:https://example.org/a.txt", "https://example.org/a.txt"),
    ("VBO:0000736", "https://bioregistry.io/VBO:0000736"),
])
def test_curie_links(ref, url):
    assert render.curie_url(ref) == url


def test_scalars_link_badge_and_escape():
    assert '<a href="https://example.org/x">' in render.scalar("https://example.org/x")
    assert 'title="Normally horned."' in render.scalar("HORNED") and ">horned<" in render.scalar("HORNED")
    assert render.scalar("ZFIN") == "ZFIN"  # capitals alone do not make an enum value
    assert "<script>" not in render.scalar("<script>alert(1)</script>")
    assert "&lt;script&gt;" in render.card({"preferred_term": "<script>x</script>"})


def test_long_references_are_shortened():
    ref = "url:https://raw.githubusercontent.com/org/repo/" + "a" * 40 + "/README.md"
    text = render.ref_text(ref)
    assert len(text) == 64 and text.startswith("raw.githubusercontent.com") and text.endswith("README.md")


def test_quotes_show_cached_availability_and_full_text_requests(monkeypatch):
    cache = {"PMID:1": {"content_type": "abstract_only", "oa_status": "closed", "full_text_attempted": True}}
    monkeypatch.setattr(render, "cached_meta", cache.get)
    html = render.evidence_list([
        {"reference": "PMID:1", "supports": "SUPPORT", "snippet": "A quote.",
         "full_text_request": {"reason": "FIND_SUPPORT", "note": "<b>the cohort</b>",
                               "requested_by": "tester", "claims_to_check": ["<i>Dose</i> is 5 mg."]}},
        {"reference": "PMID:2", "supports": "SUPPORT", "snippet": "Not cached."},
    ])
    assert html.count('class="badge access"') == 1 and "abstract only · closed" in html
    assert "Full text requested:" in html and ">find support<" in html and "(tester)" in html
    assert "&lt;b&gt;the cohort&lt;/b&gt;" in html
    assert '<ul class="ft-claims"><li>&lt;i&gt;Dose&lt;/i&gt; is 5 mg.</li></ul>' in html
    unobtainable = render.full_text_request({"reason": "FIND_SUPPORT", "status": "UNOBTAINABLE"})
    assert "Full text unobtainable:" in unobtainable


def test_tables_for_uniform_rows_cards_for_mentions():
    rows = [{"trait": {"id": "VT:1", "label": "body mass"}, "value": 115, "unit": "kg"}]
    assert render.tabular(rows) == ["trait", "value", "unit"]
    assert render.tabular([{"preferred_term": "white body", "notes": "x"}]) is None
    assert render.tabular([{"a": "x" * 200, "b": 1}]) is None
    assert render.tabular([{"a": 1, "b": {"nested": [1]}}]) is None


def test_record_body_splits_overview_and_sections():
    data = {"id": "x:1", "name": "X", "repository": "https://example.org", "horn_status": "HORNED",
            "origins": [{"preferred_term": "here"}],
            "curation_history": [{"timestamp": "2026-01-01T00:00:00Z"}],
            "secret_section": [{"a": 1}]}
    body = render.record_body(data, hidden=["secret_section"])
    assert [name for name, _, _ in body["overview"]] == ["Repository", "Horn status"]
    assert [s["key"] for s in body["sections"]] == ["origins", "curation_history"]
    assert "<details" in body["sections"][1]["html"]


@pytest.fixture
def places(monkeypatch):
    """Records of the shape tests' Place class, from their own schema."""
    monkeypatch.setattr(shapes, "SCHEMA_PATH", Path(__file__).parent / "data" / "shapes_schema.yaml")
    monkeypatch.setattr(shapes, "RECORD_CLASS", "Place")


def test_every_shape_is_on_the_map_named_by_what_holds_it(places):
    box = {"west": -83.7, "south": 43.0, "east": -83.6, "north": 43.1}
    data = {"name": "X", "area": {"name": "Flint", **box},
            "sites": [{"name": "<b>Plant</b>", "lat": 43.0, "longitude": -83.7},
                      {"lat": 43.1, "longitude": -83.6}],
            "neighbours": {"north": "Lake County", "south": "Porter County"},
            "secret": box}
    found = render.map_shapes(data, hidden=["secret"])
    assert [b["name"] for b in found] == ["Area: Flint", "Sites: &lt;b&gt;Plant&lt;/b&gt;", "Sites"]
    assert [b["group"] for b in found] == [0, 1, 1]
    assert found[0]["geometry"]["coordinates"][0][:2] == [[-83.7, 43.0], [-83.6, 43.0]]
    assert found[1]["geometry"] == {"type": "Point", "coordinates": [-83.7, 43.0]}


def test_lines_and_areas_are_drawn_from_wkt(places):
    found = render.map_shapes({"area": {"outline": "LINESTRING (-83.7 43.0, -83.6 43.1)"}})
    assert found[0]["geometry"] == {"type": "LineString", "coordinates": [[-83.7, 43.0], [-83.6, 43.1]]}


def test_no_shape_no_map_and_map_can_be_turned_off(places):
    box = {"west": 1, "south": 2, "east": 3, "north": 4}
    assert render.record_body({"name": "X", "area": {"name": "a"}}, hidden=[])["map"] is None
    placed = {"name": "X", "area": box}
    assert render.record_body(placed, hidden=[], show_map=False)["map"] is None
    shown = render.record_body(placed, hidden=[])["map"]
    assert '"coordinates": [[[1, 2], [3, 2], [3, 4], [1, 4], [1, 2]]]' in shown


def test_a_shape_the_validator_rejects_is_left_off_and_json_cannot_end_the_script(places):
    bad = {"west": 10, "south": 1, "east": -10, "north": 0}
    assert render.map_shapes({"area": bad}) == []
    box = {"name": "</script><script>alert(1)</script>", "west": 0, "south": 0, "east": 1, "north": 1}
    assert "</" not in render.map_data({"area": box})
