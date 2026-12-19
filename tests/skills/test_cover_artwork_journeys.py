"""One-source and Inbox journeys follow the Cover Artwork setting."""

from pathlib import Path

import pytest

from tests.skills.skill_fixtures import isolated_home
from tests.support.public_cli import run_cli

SKILL = Path("src/galley/skills/galley")


@pytest.fixture(scope="module")
def installed_texts(tmp_path_factory: pytest.TempPathFactory) -> dict[str, str]:
    root = tmp_path_factory.mktemp("cover-artwork-journeys")
    target = root / "installed-skills-0"
    result = run_cli(
        "skill",
        "install",
        "--target",
        str(target),
        "--json",
        environment=isolated_home(root / "home-0"),
    )
    assert (result.returncode, result.stderr) == (0, "")
    galley = target / "galley"
    files = {
        "assisted": galley / "resources" / "assisted-preparation.md",
        "skill": galley / "SKILL.md",
        "inbox": galley / "resources" / "galley-my-inbox.md",
        "delivery": galley / "resources" / "x4-delivery.md",
    }
    for name, path in files.items():
        assert path.read_bytes() == (SKILL / path.relative_to(galley)).read_bytes(), name
    return {name: path.read_text(encoding="utf-8") for (name, path) in files.items()}


def test_one_source_preparation_reads_the_setting_from_config_validate(
    installed_texts: dict[str, str],
) -> None:
    texts = installed_texts
    assisted = " ".join(texts["assisted"].split())
    skill = " ".join(texts["skill"].split())

    assert "Read `cover_artwork` from the successful `config validate`" in assisted
    assert skill.index("galley config validate") < skill.index("resources/assisted-preparation.md")
    assert "A source `cover-image` stands" in assisted
    assert "use `value` (off if omitted)" in assisted
    assert "skip artwork entirely" in assisted
    assert "When on, follow [the cover guide](cover-artwork.md)" in assisted
    assert "make a nice cover for this one" in assisted
    assert "plain cover only" in assisted
    assert "overrides it for this request only" in assisted


def test_inbox_preparation_never_authors_cover_artwork(
    installed_texts: dict[str, str],
) -> None:
    texts = installed_texts
    inbox = " ".join(texts["inbox"].split())
    skill = " ".join(texts["skill"].split())

    assert "Inbox preparation never authors Cover Artwork" in inbox
    assert "regardless of the Workspace setting" in inbox
    assert "](resources/galley-my-inbox.md)" in skill


def test_a_later_cover_change_is_a_new_artifact_with_a_new_send(
    installed_texts: dict[str, str],
) -> None:
    texts = installed_texts
    assisted = " ".join(texts["assisted"].split())
    delivery = " ".join(texts["delivery"].split())

    assert "](x4-delivery.md)" in assisted
    assert "A new file needs its own delivery decision" in assisted
    assert "Artwork and send are never one question" in delivery
    assert "later cover change" in assisted
    assert "new Ready Artifact" in assisted
    assert "output-exists" in assisted
    assert "Republishing the same source and hash" in assisted
    assert "Send it to X4?" in delivery
