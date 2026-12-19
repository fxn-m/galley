"""Hold one-source conversion work behind Workspace validation."""

from pathlib import Path

MAIN_SKILL = Path("src/galley/skills/galley/SKILL.md")


def test_the_main_skill_validates_workspace_before_profile_or_source_work() -> None:
    """A one-source Ready Artifact request must discover missing setup before doing source work."""

    main = MAIN_SKILL.read_text(encoding="utf-8")
    validation = main.index("galley config validate --json")
    confirmation = main.index("galley profiles list --json")
    assisted = main.index("](resources/assisted-preparation.md)")
    gate = " ".join(main[validation:confirmation].split())

    assert validation < confirmation < assisted
    assert "before reading the source or listing profiles" in gate
    assert "any configuration refusal" in gate
    assert "`galley-setup`" in gate
    assert "only after validation exits `0`" in gate
    assert "customisation.instructions" in gate
    for command in ("inspect", "prepare", "localise"):
        assert f"galley {command} " not in main[:assisted]
