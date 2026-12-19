"""A short answer in the terminal leaves the complete report on disk."""

import json
from pathlib import Path

from tests.support.markdown_fixtures import write_markdown
from tests.support.public_cli import NO_EPUBCHECK, public_cli_commands, run_cli, run_command


def test_brief_build_identifies_the_file_and_risks_without_losing_evidence(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "chapter.md", "# Timetable\n\nThe ~~first~~ last ferry.\n")
    book = tmp_path / "chapter.epub"
    result = run_cli("prepare", str(source), "-p", "X4", "-o", str(book), "--brief")
    assert result.returncode == 0
    assert result.stdout.splitlines() == [
        f"Created: {book.resolve()}",
        "EPUBCheck passed.",
        "Check on the reader: struck-out text.",
    ]
    report = json.loads((tmp_path / "chapter.galley" / "report.json").read_bytes())
    assert report["profile"]["id"] == "x4-crosspoint"
    assert report["artifact"]["text_preservation"]["claimed"] is True
    assert report["reading_verdict"]["value"] == "not_tested"

    audit = run_cli("audit", str(book), "-p", "kindle", "--brief", environment=NO_EPUBCHECK)
    assert audit.returncode == 0
    assert "EPUBCheck unavailable" in audit.stdout
    assert "passed" not in audit.stdout


def test_short_profile_names_resolve_to_the_same_canonical_reports(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "trip.md", "# A journey\n\nBy boat.\n")
    for command in public_cli_commands():
        result = run_command(command, "inspect", str(source), "-p", "kindle", "--json")
        assert result.returncode == 0
        assert json.loads(result.stdout)["profile"]["id"] == "kindle-ios-personal-documents"
        result = run_command(command, "inspect", str(source), "-p", "kindle", "--brief")
        assert result.stdout == "Inspected: A journey\n"


def test_ambiguous_output_format_does_not_publish(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "note.md", "A short note.")
    output = tmp_path / "book.epub"
    result = run_cli("prepare", str(source), "-p", "x4", "-o", str(output), "--brief", "--json")
    assert result.returncode == 2
    assert "choose --brief or --json" in result.stderr
    assert list(tmp_path.iterdir()) == [source]


def test_brief_refusal_explains_how_to_handle_remote_pictures(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "note.md", "![Route](https://example.org/route.png)\n")
    output = tmp_path / "book.epub"
    result = run_cli("prepare", str(source), "-p", "x4", "-o", str(output), "--brief")
    assert result.returncode == 3
    assert "Remote images: 1" in result.stdout
    assert "galley localise" in result.stdout
    assert not output.exists()
