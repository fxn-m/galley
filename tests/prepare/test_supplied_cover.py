"""One explicit SVG travels unchanged from the inspected preview to the checked EPUB."""

import json
from hashlib import sha256
from pathlib import Path

import pytest
from PIL import Image

from tests.support.article_fixtures import ARTICLE
from tests.support.article_server import served
from tests.support.markdown_fixtures import PLAIN_BOOK, write_markdown
from tests.support.prepared_epub import PreparedEpub
from tests.support.public_cli import prepare, run_cli


def artwork(root: Path, width: int = 480, height: int = 800) -> Path:
    cover = root / "a #1.svg"
    _ = cover.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Atkinson Hyperlegible">'
        '<rect width="100%" height="100%" fill="#3c80ab"/>'
        '<text x="15" y="100" font-size="60">A book</text></svg>'
    )
    return cover


@pytest.mark.parametrize("profile,w,h,mode", [("x4", 480, 800, "L"), ("kindle", 1600, 2560, "RGB")])
def test_preview_matches_prepared_pixels_and_retained_artwork(
    tmp_path: Path, profile: str, w: int, h: int, mode: str
) -> None:
    (tmp_path / "notes").mkdir()
    source = write_markdown(tmp_path / "notes" / "article.md", PLAIN_BOOK)
    original = source.read_bytes()
    svg = artwork(tmp_path, w, h)
    result = run_cli("cover", "preview", str(svg), "-p", profile, "--json")
    assert result.returncode == 0, result.stdout
    preview = json.loads(result.stdout)
    build = prepare(tmp_path, source, "--cover", str(svg), profile=profile)
    images = build.report["preparation"]["images"]
    assert images["cover"] == {"origin": "cover-artwork"}
    (record,) = images["records"]
    assert record["source"]["path"] == str(svg)
    assert (
        preview["source_sha256"]
        == record["source"]["sha256"]
        == sha256(svg.read_bytes()).hexdigest()
    )
    assert (build.evidence / "cover.svg").read_bytes() == svg.read_bytes()
    assert preview["renderer"] == record["packaged"]["renderer"]
    assert preview["renderer"]["system_fonts"] is False
    assert preview["renderer"]["messages"] == []
    assert (
        preview["packaged_sha256"] == record["artifact"]["sha256"] == record["packaged"]["sha256"]
    )
    book = PreparedEpub(build.output)
    ((document, src, _),) = book.image_sources(role="cover")
    assert book.resource_for(document, src) == book.cover_resource()
    assert all(not name.endswith(".svg") for name in book.media_resources())
    with Image.open(preview["path"]) as sheet:
        assert sheet.mode == mode
        with Image.open(build.evidence / record["previews"]["prepared"]) as image:
            assert sheet.crop((12, 12, w + 12, h + 12)).tobytes() == image.tobytes()
        if profile == "x4":
            with Image.open(build.evidence / record["previews"]["viewing"]) as image:
                assert sheet.crop((w + 24, 12, 2 * w + 24, h + 12)).tobytes() == image.tobytes()
            assert (
                len(set(sheet.crop((sheet.width - 132, 12, sheet.width - 12, 212)).tobytes())) <= 4
            )
        else:
            assert preview["viewing_levels"] is None
            assert sheet.width < 2 * w
    assert source.read_bytes() == original
    canonical = json.loads((build.evidence / "canonical-document.json").read_bytes())
    assert "cover-image" not in canonical["pandoc"]["meta"]


@pytest.mark.parametrize(
    "before,after,reason",
    [
        (None, "", "missing-resource"),
        ("</svg>", "", "invalid-svg"),
        ("480", "1600", "wrong-canvas"),
        ("Atkinson Hyperlegible", "Arial", "unsupported-font"),
        ("</svg>", '<image href="outside.png"/></svg>', "invalid-svg"),
        ("#3c80ab", "url(https://example.org/a.svg)", "invalid-svg"),
    ],
)
def test_bad_artwork_never_falls_back(
    tmp_path: Path, before: str | None, after: str, reason: str
) -> None:
    svg = artwork(tmp_path)
    if before is None:
        svg.unlink()
    else:
        _ = svg.write_text(svg.read_text().replace(before, after))
    result = run_cli("cover", "preview", str(svg), "-p", "x4", "--json")
    assert result.returncode == 3 and json.loads(result.stdout)["reason"] == reason
    assert not svg.with_suffix(".preview.png").exists()
    source = write_markdown(tmp_path / "article.md", PLAIN_BOOK)
    build = prepare(tmp_path, source, "--cover", str(svg), expected_exit=3)
    assert not build.output.exists()
    refusal = build.report["refusal"]
    assert refusal["boundary"] == "image-processing-failure"
    assert refusal["fact"]["failures"][0]["reason"] == reason


def test_replacement_is_deliberate_and_cannot_overwrite_inputs(tmp_path: Path) -> None:
    source = write_markdown(tmp_path / "book.md", "---\ncover-image: old.png\n---\n\nBody.\n")
    svg = artwork(tmp_path)
    original = svg.read_bytes()
    args = ("--cover", str(svg))
    failure = prepare(tmp_path, source, *args, "--overwrite", expected_exit=3)
    assert "--replace-cover" in failure.report["refusal"]["summary"]
    build = prepare(tmp_path, source, *args, "--replace-cover")
    assert build.report["preparation"]["images"]["cover"]["origin"] == "cover-artwork"
    assert "old.png" in source.read_text()
    for option in ("--report-out", "-o"):
        result = run_cli(
            "prepare",
            str(source),
            "-p",
            "x4",
            *args,
            "--replace-cover",
            "--overwrite",
            "--json",
            option,
            str(svg),
            *(["-o", str(tmp_path / "book.epub")] if option != "-o" else []),
        )
        assert json.loads(result.stdout)["refusal"]["boundary"] == "output-is-input"
    assert run_cli("cover", "preview", str(svg), "-p", "x4", "-o", str(svg)).returncode == 3
    assert svg.read_bytes() == original


def test_web_article_accepts_local_artwork(tmp_path: Path) -> None:
    with served(ARTICLE) as url:
        result = prepare(tmp_path, url, "--cover", str(artwork(tmp_path)))
    assert result.report["source"]["url"] == url
    assert result.report["preparation"]["images"]["cover"]["origin"] == "cover-artwork"
