"""Tests for credits.json v1 export, Field Notes (Tier 2), and per-result social cards."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import struct
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_site
import credits_feed
import result_cards


def _sample_paper(pid: str = "demo-bound-n5", *, artifact: str | None = "submissions/alice_12.json") -> dict:
    beat: dict = {
        "contributor": "Alice Researcher",
        "handle": "Alice-Dev",
        "date": "2026-12-20",
        "model": "Antigravity + C++20",
        "metric_value": 12,
        "summary": "Improved explicit construction.",
    }
    if artifact is not None:
        beat["artifact"] = artifact
    return {
        "id": pid,
        "arxiv_id": "2505.00001",
        "arxiv_url": "https://arxiv.org/abs/2505.00001",
        "title": "Demo explicit bound for n = 5",
        "authors": ["A. Baseline"],
        "published_date": "2025-05-01",
        "category": "math.CO",
        "status": "beaten",
        "difficulty": "stretch",
        "summary": "Beat baseline 10.",
        "bound": {
            "metric_name": "Demo size",
            "direction": "maximize",
            "paper_baseline": 10,
            "best_verified": 12,
            "next_target": 13,
            "baseline_label": "Table 1",
            "target_description": "Find a construction of size at least 13.",
        },
        "verification": {
            "kind": "executable-verifier",
            "verifier": "verify.py",
            "pins": "data/pins.json",
            "witness_format": "JSON",
            "witness_example": "data/baseline.json",
        },
        "tags": ["demo"],
        "source_attribution": {
            "origin": "Demo baseline",
            "license": "CC-BY-4.0",
            "url": "https://arxiv.org/abs/2505.00001",
        },
        "scouted_by": {
            "contributor": "Shannon (agy)",
            "handle": "Shannon (agy)",
            "date": "2026-12-10",
        },
        "verified_improvements": [beat],
        "literature_records": [
            {
                "author": "Earlier Author",
                "date": "2024-01-01",
                "metric_value": 11,
                "summary": "Earlier published bound.",
                "artifact": "submissions/earlier_11.json",
                "reported_by": {
                    "contributor": "Bob Historian",
                    "handle": "bob_hist",
                    "date": "2026-12-15",
                },
            }
        ],
    }


def test_credits_feed_v1_determinism_schema_dedup_attribution_and_sha256(tmp_path: Path) -> None:
    pdir = tmp_path / "papers" / "demo-bound-n5" / "submissions"
    pdir.mkdir(parents=True)
    witness_bytes = b'{"size": 12}\n'
    (pdir / "alice_12.json").write_bytes(witness_bytes)
    expected_sha = hashlib.sha256(witness_bytes).hexdigest()

    paper_a = _sample_paper("demo-bound-n5")
    # Add a coauthored beat pointing to the same artifact: distinct credit id, shared result_id.
    paper_a["verified_improvements"].append({
        "contributor": "Carol Coauthor",
        "handle": "carol",
        "date": "2026-12-20",
        "metric_value": 12,
        "summary": "Coauthored construction.",
        "artifact": "submissions/alice_12.json",
    })
    paper_b = _sample_paper("alpha-bound-n3", artifact=None)
    paper_b["verified_improvements"][0].pop("date")
    paper_b["verified_improvements"][0].pop("model")

    raw_ab = credits_feed.render_credits_json([paper_a, paper_b], root=tmp_path)
    raw_ba = credits_feed.render_credits_json([paper_b, paper_a], root=tmp_path)
    assert raw_ab == raw_ba

    feed = json.loads(raw_ab)
    assert "generated_at" not in feed
    assert feed["schema_version"] == 1
    assert feed["project"] == "onebetter"
    assert feed["project_name"] == "OneBetter"
    assert feed["project_url"] == "https://onebetter.beatarxiv.org/"
    assert credits_feed.validate_credits_feed(
        feed, expected_host="onebetter.beatarxiv.org", expected_project="onebetter"
    ) == []

    # Deterministic ordering: (date desc, id asc), undated entries last.
    entries = feed["contributions"]
    dates_and_ids = [(e.get("date", ""), e["id"]) for e in entries]
    expected_order = sorted(dates_and_ids, key=lambda x: x[1])
    expected_order.sort(key=lambda x: x[0], reverse=True)
    assert dates_and_ids == expected_order

    # Coauthored beats share result_id but have unique credit IDs.
    demo_beats = [e for e in entries if e["kind"] == "beat" and e["target_id"] == "demo-bound-n5"]
    assert len(demo_beats) == 2
    assert len({e["id"] for e in demo_beats}) == 2
    assert {e["result_id"] for e in demo_beats} == {"artifact:demo-bound-n5:alice_12"}

    alice_beat = next(e for e in demo_beats if e.get("handle") == "alice-dev")
    assert alice_beat["status"] == "verified"
    assert alice_beat["attribution"] == "authenticated"
    assert alice_beat["active_record"] is True
    assert alice_beat["artifact_sha256"] == expected_sha
    assert alice_beat["url"] == "https://onebetter.beatarxiv.org/problems/demo-bound-n5/"

    # Free-form handle ("Shannon (agy)") omits `handle` completely and sets attribution="claimed".
    scout = next(e for e in entries if e["kind"] == "scout" and e["target_id"] == "demo-bound-n5")
    assert "handle" not in scout
    assert scout["attribution"] == "claimed"
    assert scout["status"] == "reported"
    assert "result_id" not in scout

    # Unknown optional fields are omitted cleanly.
    undated_beat = next(e for e in entries if e["kind"] == "beat" and e["target_id"] == "alpha-bound-n3")
    assert "date" not in undated_beat
    assert "model" not in undated_beat
    assert "artifact_sha256" not in undated_beat

    # Schema rules: conditional result_id required for verified/scored, optional for reported/withdrawn;
    # open kind slugs (like Seed42's "solution") and optional github_user_id accepted.
    seed42_sample = {
        "schema_version": 1,
        "project": "seed42",
        "project_name": "Seed42",
        "project_url": "https://seed42.beatarxiv.org/",
        "contributions": [
            {
                "id": "challenges/submissions/open-1.json",
                "result_id": "program/abc123",
                "kind": "solution",
                "status": "verified",
                "attribution": "authenticated",
                "title": "open-1",
                "summary": "Matched all values.",
                "url": "https://seed42.beatarxiv.org/datasets/abc/history.html",
                "handle": "queelius",
                "github_user_id": 1896674,
            }
        ],
    }
    assert credits_feed.validate_credits_feed(seed42_sample, expected_host="seed42.beatarxiv.org") == []

    missing_result_id = json.loads(json.dumps(seed42_sample))
    del missing_result_id["contributions"][0]["result_id"]
    assert credits_feed.validate_credits_feed(missing_result_id)


def test_result_cards_svg_and_png_generation(monkeypatch: pytest.MonkeyPatch) -> None:
    unbeaten = _sample_paper("unbeaten-demo")
    unbeaten["verified_improvements"] = []
    assert result_cards.render_result_card_svg(unbeaten) is None

    beaten = _sample_paper("demo-bound-n5")
    beaten["title"] = 'Tighter bound for <n=5> & "symmetric" graphs'
    svg = result_cards.render_result_card_svg(beaten)
    assert svg is not None
    assert 'width="1200" height="630"' in svg
    assert "#f7f4ec" in svg
    assert "#1b1b18" in svg
    assert "#1e468a" in svg
    assert "@alice-dev" in svg
    assert "Alice Researcher" in svg
    assert "2026-12-20" in svg
    assert "Antigravity + C++20" in svg
    assert "onebetter.beatarxiv.org/problems/demo-bound-n5/" in svg
    assert "&lt;n=5&gt;" in svg
    assert "<n=5>" not in svg

    if shutil.which("rsvg-convert") is not None:
        png = result_cards.render_svg_to_png(svg)
        assert png is not None
        assert png.startswith(result_cards.PNG_SIGNATURE)
        # PNG IHDR chunk starts at byte 16 with big-endian (width, height).
        width, height = struct.unpack(">II", png[16:24])
        assert (width, height) == (1200, 630)

    # Gracefully skips PNG conversion when rsvg-convert is absent.
    monkeypatch.setattr(result_cards.shutil, "which", lambda _name: None)
    assert result_cards.render_svg_to_png(svg) is None
