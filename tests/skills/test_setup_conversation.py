"""Hold setup's questions and confirmation to a portable harness contract."""

from pathlib import Path

SKILL = Path("src/galley/skills/galley-setup/SKILL.md")


def _skill_text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_setup_uses_native_questions_without_requiring_a_particular_harness() -> None:
    """The skill should exploit a picker when present and remain usable when it is absent."""

    skill = " ".join(_skill_text().split())
    assert "All recommended defaults" in skill
    assert "Customise" in skill
    assert "batches of at most three questions" in skill
    assert "native structured-question tool" in skill
    assert "ordinary chat without changing modes" in skill
    assert "Do you want custom covers?" in skill
    assert "`cover-artwork = true` only for custom covers" in skill
    assert "omit default connection values" in skill
    reconfiguration = " ".join(
        Path("src/galley/skills/galley-setup/resources/reconfiguration.md")
        .read_text(encoding="utf-8")
        .split()
    )
    assert "Turning custom covers on or off edits that key alone" in reconfiguration


def test_setup_scopes_x4_questions_without_creating_a_default_conversion_target() -> None:
    """Reader scope makes irrelevant setup questions disappear but cannot choose a later
    artifact's Device Profile."""

    skill = " ".join(_skill_text().split())
    scope = skill[: skill.index("| `workspace` |")]

    assert all(reader in scope for reader in ("Kindle for iOS", "Xteink X4", "both"))
    assert "only if the request leaves this open" in scope
    assert "neither save it nor use it to choose a conversion profile" in scope
    assert "Skip the last three rows for Kindle alone" in scope
    assert "accept the remaining defaults without further questions" in scope


def test_configuration_choices_and_mutation_authorisation_are_separate() -> None:
    """Accepting defaults must never silently authorise dependency installs or file writes."""

    skill = " ".join(_skill_text().split())
    consent = skill.index("Proceed / Revise / Cancel")
    install = skill.index("Run the approved installation commands yourself")
    validate = skill.index("galley config validate --workspace WORKSPACE --json")
    probe = skill.index("galley device status --workspace WORKSPACE --json")
    assert skill.index("All recommended defaults") < consent < install < validate < probe
    assert "Only **Proceed** authorises the listed installs and writes" in skill
    assert "before writing settings" in skill[install:validate]
    assert "explicit permission" in skill[validate:probe]


def test_setup_keeps_technical_inventory_out_of_the_primary_conversation() -> None:
    """Exact setup evidence remains available without making the user follow its machinery."""

    skill = " ".join(_skill_text().split())
    summary = skill[skill.index("## Get approval") : skill.index("Proceed / Revise / Cancel")]
    assert "Galley needs setting up first" in skill
    assert "All required tools are ready" in summary
    assert "selected readers" in summary
    assert "**Technical details** only for customised" in summary
    assert "diff" in summary
