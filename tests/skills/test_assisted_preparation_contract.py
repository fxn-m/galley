"""Hold the installed Agent Skill to the Assisted Preparation contract."""

import re
from pathlib import Path

import pytest

from tests.skills.skill_fixtures import isolated_home
from tests.support.markdown_fixtures import PLAIN_BOOK, write_markdown
from tests.support.public_cli import cli_command, run_cli, run_command
from tests.support.ready_fixtures import ready_reports
from tests.support.workspace_fixtures import valid_workspace, workspace_environment

SKILL = Path("src/galley/skills/galley")
CONTRACT = "resources/assisted-preparation.md"


def _installed_contract(tmp_path: Path, index: int, installer: list[str]) -> str:
    """Install the public skill and return its Assisted Preparation contract."""

    target = tmp_path / f"installed-skills-{index}"
    result = run_command(
        installer,
        "--target",
        str(target),
        "--json",
        environment=isolated_home(tmp_path / f"home-{index}"),
    )
    assert (result.returncode, result.stderr) == (0, "")
    main = target / "galley" / "SKILL.md"
    installed = main.parent / CONTRACT
    assert main.read_bytes() == (SKILL / "SKILL.md").read_bytes()
    assert installed.read_bytes() == (SKILL / CONTRACT).read_bytes()
    entry = main.read_text(encoding="utf-8")
    assert f"]({CONTRACT})" in entry
    return " ".join((entry + "\n" + installed.read_text(encoding="utf-8")).split())


@pytest.fixture(scope="module")
def installed_contracts(tmp_path_factory: pytest.TempPathFactory) -> str:
    """Install the contract through the installed command for the documentation assertions."""

    tmp_path = tmp_path_factory.mktemp("assisted-preparation-contract")
    return _installed_contract(tmp_path, 0, cli_command("skill", "install"))


def test_assisted_preparation_uses_a_named_profile_and_asks_only_when_none_is_named(
    installed_contracts: str,
) -> None:
    """The request can name the profile; ambient state cannot, and an unnamed request must ask."""

    text = installed_contracts
    confirmation = text[text.index("galley profiles list --json") : text.index(f"]({CONTRACT})")]
    assert "proceed without another question" in confirmation
    assert "ask the user to choose and wait" in confirmation
    assert "**Kindle for iOS** for `kindle-ios-personal-documents`" in confirmation
    assert "**Xteink X4** for `x4-crosspoint`" in confirmation
    assert "Keep ids and observed phone models out of the conversation" in confirmation
    assert all(
        source in confirmation.casefold()
        for source in (
            "workspace configuration",
            "setup answers",
            "available hardware",
            "prior runs",
            "source content",
            "list order",
        )
    )


def test_assisted_preparation_validates_workspace_before_profile_or_source_work(
    installed_contracts: str,
) -> None:
    """A direct conversion request must enter setup before it spends work on an unusable
    Workspace or on the source itself."""

    text = installed_contracts
    validate = "galley config validate --json"
    profiles = "galley profiles list --json"
    assert text.count(validate) == text.count(profiles) == 1
    assert text.index(validate) < text.index(profiles) < text.index(f"]({CONTRACT})")
    gate = text[text.index(validate) : text.index(profiles)]
    assert "before reading the source" in gate
    assert "`galley-setup`" in gate
    assert "only after validation exits `0`" in gate


def test_assisted_preparation_inspects_before_it_classifies_or_changes_the_source(
    installed_contracts: str,
) -> None:
    """Every journey begins from inspection evidence and classifies the work internally before
    repair, cover work, Localisation or final preparation can change or package the source."""

    text = installed_contracts
    inspect = text.index("galley inspect SOURCE", text.index("# Prepare one book"))
    prepare = text.index("galley prepare SOURCE")
    assert inspect < prepare
    between = text[inspect:prepare]
    for resource in ("localisation.md", "repair-conventions.yaml", "cover-artwork.md"):
        assert f"]({resource})" in between
    assert "Routine Assisted Preparation" in between
    assert "Repairing Assisted Preparation" in between


def test_assisted_preparation_plainly_explains_a_later_repair_without_internal_labels(
    installed_contracts: str,
) -> None:
    """A later repair discovery reaches the reader as a concrete finding, not workflow jargon."""

    text = installed_contracts
    start = text.index("Routine Assisted Preparation")
    reclassification = text[start : text.index("## Decide whether to repair or ask")]
    assert "Switch to **Repairing Assisted Preparation**" in reclassification
    assert "including later in the run" in reclassification
    assert "specific finding" in reclassification
    assert "plain language" in reclassification
    assert "without naming the classification" in reclassification


def test_assisted_preparation_keeps_semantic_and_editorial_repair_choices_with_the_user(
    installed_contracts: str,
) -> None:
    """Autonomy stops at the agreed repair boundary: all three safe properties must hold, while
    central-content, authorship, meaning and material editorial choices return to the user."""

    text = installed_contracts
    start = text.index("## Decide whether to repair or ask")
    boundary = text[start : text.index("## Settle the inputs")]

    assert all(
        criterion in boundary
        for criterion in ("unambiguous", "reversible", "outside the original source")
    )
    assert "only when all three hold" in boundary
    assert all(
        choice in boundary
        for choice in ("Central Content", "authorship", "meaning", "material editorial")
    )
    assert "ask the user" in boundary.casefold()


def test_assisted_preparation_delegates_complete_cover_ownership_with_a_main_agent_fallback(
    installed_contracts: str,
) -> None:
    """A focused cover subagent owns the creative loop without duplicate review; the main agent
    owns that whole loop only when delegation is unavailable."""

    text = installed_contracts
    cover = text[text.index("](cover-artwork.md)") : text.index("galley prepare SOURCE")]

    assert "focused cover subagent" in cover
    assert all(
        responsibility in cover
        for responsibility in (
            "interpretation",
            "identity-cue research",
            "SVG creation",
            "rendering",
            "visual judgment",
            "revision",
        )
    )
    assert "main agent" in cover
    assert all(fact in cover for fact in ("rasterised", "referenced", "packaged"))
    assert "second creative or visual review" in cover
    assert "delegation is unavailable" in cover
    assert "complete cover role" in cover


def test_assisted_preparation_batches_repairs_and_parallelises_only_independent_work(
    installed_contracts: str,
) -> None:
    """The workflow makes one coherent pass from initial evidence, previews the cover before the
    build, and reads compact facts instead of meandering through repeated work."""

    before, after = installed_contracts.casefold().split("galley prepare source")
    assert "one coherent repair pass" in before
    assert "parallelise only independent work" in before
    assert "preview the svg before packaging" in before
    assert "compact report facts" in after
    assert "apply the same rule to later failures" in before


def test_assisted_preparation_always_finishes_with_a_ready_artifact(
    installed_contracts: str,
) -> None:
    """A chosen source reaches the same immutable Workspace boundary for every profile; later
    delivery or personal-document submission belongs to a separate actor."""

    text = installed_contracts
    published = text.index("`artifact.path`", text.index("galley prepare SOURCE"))
    assert "immutable file" in text[published:]
    for handoff in ("kindle-ios-handoff.md", "x4-delivery.md"):
        assert text.index(f"]({handoff})") > published


def test_assisted_preparation_adds_no_orchestration_or_timing_system(
    installed_contracts: str,
) -> None:
    """The skill keeps the settled no-timing boundary and does not describe a hidden runtime
    subsystem for what remains an agent-guided use of Galley's existing interfaces."""

    assert "existing public interfaces" in installed_contracts
    assert "no extra workflow record, timer or telemetry" in installed_contracts
    assert "timing isn't a success measure" in installed_contracts


def test_routine_assisted_preparation_does_the_named_conversion_work(
    installed_contracts: str, tmp_path: Path
) -> None:
    """Run the installed guide's two command examples on a routine, synthetic source."""

    workflow = installed_contracts
    commands = [line.split() for line in re.findall(r"``` galley ([^`]+) ```", workflow)]
    assert [command[0] for command in commands] == ["inspect", "prepare"]
    workspace = tmp_path / "Galley"
    _ = valid_workspace(workspace)
    environment = workspace_environment(workspace, tmp_path / "home")
    source = write_markdown(workspace / "inbox" / "article.md", PLAIN_BOOK)
    original = source.read_bytes()
    inspection = workspace / "work" / "inspection.galley"
    values = {
        "SOURCE": str(source),
        "PROFILE": "x4-crosspoint",
        "INSPECTION.galley": str(inspection),
    }
    for command in commands:
        assert "--json" in command
        arguments = [values[arg] if arg in values else arg for arg in command]
        result = run_cli(*arguments, environment=environment)
        assert result.returncode == 0, result.stdout
        if command[0] == "inspect":
            for name in ("report.json", "canonical-document.json", "preservation-baseline.txt"):
                assert (inspection / name).is_file()
            assert not ready_reports(workspace)
    assert len(ready_reports(workspace)) == 1
    assert source.read_bytes() == original

    for option in ("--inspection-report", "--canonical-document", "--preservation-baseline"):
        assert option in workflow
    assert "--expected-missing-tokens" in workflow
    assert "material caveats" in workflow
    assert "without rewriting title or author metadata" in workflow
    assert "later eval or device-read" in workflow
    assert "Predicted Verdict" not in workflow
    assert "Do not write a technical report, helper script, or extra note" in workflow
