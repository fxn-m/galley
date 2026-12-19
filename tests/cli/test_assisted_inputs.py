"""Review a small projection and reuse a single inspection on every route."""

import json
from hashlib import sha256
from pathlib import Path

from tests.localise.localisation_fixtures import (
    Response,
    file_hashes,
    illustrated_source,
    localised,
    png_bytes,
    serving,
)
from tests.support.article_fixtures import ARTICLE
from tests.support.article_server import served
from tests.support.image_fixtures import artwork
from tests.support.markdown_fixtures import write_markdown
from tests.support.prepared_epub import PreparedEpub
from tests.support.public_cli import NO_DEFUDDLE, prepare, run_cli


def test_inspect_and_ready_summaries_keep_complete_evidence(tmp_path: Path) -> None:
    source = write_markdown(
        tmp_path / "clip.md", '---\nauthor: ["[[@writer]]"]\n---\n\n# Title\n\nBody.\n'
    )
    original = source.read_bytes()
    inputs = tmp_path / "inspect"
    inspected = run_cli(
        "inspect", str(source), "-p", "x4", "--evidence-dir", str(inputs), "--summary"
    )
    summary = json.loads(inspected.stdout)
    assert summary["title"] == "Title" and summary["author"] == "@writer"
    assert summary["has_cover_image"] is False
    assert "constructors" not in summary
    snapshot = file_hashes(inputs)
    svg = artwork(tmp_path)
    result = run_cli(
        "prepare",
        str(source),
        "-p",
        "x4",
        "--ready",
        "--workspace",
        str(tmp_path / "workspace"),
        "--summary",
        "--cover",
        str(svg),
        "--from-inspection",
        str(inputs),
    )
    assert result.returncode == 0, result.stdout
    built = json.loads(result.stdout)
    evidence = Path(built["evidence"])
    full = json.loads((evidence / "report.json").read_bytes())
    assert built["path"] == full["artifact"]["path"]
    assert PreparedEpub(Path(built["path"])).metadata("creator") == ["@writer"]
    assert built["conformance"]["checked"] == full["artifact"]["conformance"]["checked"]
    assert built["text_preservation"]["claimed"] is True
    assert built["image_preservation"] == {"claimed": True, "unmapped": 0}
    assert built["cover"]["source_sha256"] == sha256(svg.read_bytes()).hexdigest()
    assert built["cover"]["packaged_sha256"] == built["cover"]["artifact_sha256"]
    assert built["cover"]["referenced"] and built["cover"]["cover"]
    assert built["cover"]["width"] == 480
    assert (evidence / "cover.svg").read_bytes() == svg.read_bytes()
    assert "manifest" not in built and "manifest" in full["artifact"]
    assert [o["name"] for o in built["observations"]] == [
        o["name"]
        for o in full["observations"]
        if o["fired"] is not False and o["applicability"] is not False
    ]
    assert full["source"]["repair"]["changed"] is False
    assert source.read_bytes() == original and file_hashes(inputs) == snapshot


def test_inspected_page_is_not_fetched_again_and_keeps_its_language(tmp_path: Path) -> None:
    evidence = tmp_path / "inspection"
    with served(ARTICLE.replace("<html>", '<html lang="fr">')) as url:
        inspected = run_cli(
            "inspect", url, "-p", "x4", "--evidence-dir", str(evidence), "--summary"
        )
        assert inspected.returncode == 0
    result = prepare(
        tmp_path,
        url,
        "--from-inspection",
        str(evidence),
        "--cover",
        str(artwork(tmp_path)),
        environment=NO_DEFUDDLE,
    )
    assert PreparedEpub(result.output).metadata("language") == ["fr"]
    assert result.report["source"]["repair"]["changed"] is False


def test_localised_pictures_and_a_repaired_heading_keep_their_lineage(tmp_path: Path) -> None:
    evidence = tmp_path / "localised"
    with serving({"/a.png": Response(png_bytes(tmp_path))}) as origin:
        source = illustrated_source(tmp_path / "clip.md", f"{origin}/a.png")
        with source.open("a") as stream:
            _ = stream.write("\n\n### A section\n\nBody.\n")
        assert localised(source, evidence)["outcome"] == "completed"
    snapshot = file_hashes(evidence)
    working = tmp_path / "working.json"
    copy = json.loads((evidence / "canonical-document.json").read_bytes())
    heading = next(
        block for block in copy["pandoc"]["blocks"] if block["t"] == "Header" and block["c"][0] == 3
    )
    heading["c"][0] = 2
    _ = working.write_text(json.dumps(copy))
    args = (
        "--from-inspection",
        str(evidence),
        "--canonical-document",
        str(working),
        "--cover",
        str(artwork(tmp_path)),
    )
    result = prepare(tmp_path, source, *args)
    assert result.report["source"]["repair"]["changed"]
    assert len(PreparedEpub(result.output).media_resources()) == 2
    assert file_hashes(evidence) == snapshot
    _ = source.write_text("A changed note.")
    failed = prepare(tmp_path, source, *args, expected_exit=3)
    assert failed.report["refusal"]["boundary"] == "repair-lineage-mismatch"


def test_summary_refusals_and_format_errors_do_not_publish(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "book.md", "# An essay\n\nWords.\n")
    book = tmp_path / "book.epub"
    args = ("prepare", str(source), "-p", "x4", "--summary", "-o", str(book))
    for flag in ("--json", "--brief", "--replace-cover"):
        assert run_cli(*args, flag).returncode == 2
    failed = run_cli(*args, "--cover", str(tmp_path / "missing.svg"))
    assert failed.returncode == 3
    summary = json.loads(failed.stdout)
    assert summary["refusal"]["boundary"] == "image-processing-failure"
    assert not book.exists()
    refused = run_cli(
        *args[:-1], str(tmp_path / "second.epub"), "--from-inspection", summary["evidence"]
    )
    assert refused.returncode == 3
    assert json.loads(refused.stdout)["refusal"]["fact"]["reason"] == "refused-inspection"
    assert not book.exists()


def test_repair_cannot_hide_source_cover_or_skip_expected_hash(tmp_path: Path) -> None:
    evidence = tmp_path / "inspection"
    source = write_markdown(tmp_path / "book.md", "---\ncover-image: original.png\n---\n\nBody.\n")
    result = run_cli(
        "inspect", str(source), "-p", "x4", "--summary", "--evidence-dir", str(evidence)
    )
    assert json.loads(result.stdout)["has_cover_image"]
    working = tmp_path / "working.json"
    copy = json.loads((evidence / "canonical-document.json").read_bytes())
    del copy["pandoc"]["meta"]["cover-image"]
    _ = working.write_text(json.dumps(copy))
    args = (
        "--from-inspection",
        str(evidence),
        "--canonical-document",
        str(working),
        "--cover",
        str(artwork(tmp_path)),
    )
    refused = prepare(tmp_path, source, *args, expected_exit=3)
    assert "--replace-cover" in refused.report["refusal"]["summary"]
    stale = prepare(
        tmp_path,
        source,
        *args,
        "--replace-cover",
        "--expected-source-hash",
        "0" * 64,
        expected_exit=3,
    )
    assert stale.report["refusal"]["boundary"] == "source-hash-mismatch"
