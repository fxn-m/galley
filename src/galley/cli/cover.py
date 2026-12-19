"""Preview editable artwork without building an EPUB or opening a Workspace."""

import json
from pathlib import Path
from typing import Annotated

import typer

from galley.cli.profiles import PROFILE_OPTION
from galley.profile.loading import ProfileError, load_profile

cover_app = typer.Typer(help="Check profile-directed SVG artwork.")


@cover_app.command("preview")
def preview(
    source: Annotated[Path, typer.Argument(help="Self-contained SVG on the reader's canvas.")],
    profile_id: Annotated[str, PROFILE_OPTION],
    output: Annotated[
        Path | None, typer.Option("--output", "-o", help="New PNG (default: NAME.preview.png).")
    ] = None,
    as_json: Annotated[bool, typer.Option("--json", help="Print preview facts as JSON.")] = False,
) -> None:
    """Render the prepared cover, reduced levels where applicable, and a library thumbnail."""

    from galley.images.artwork import ArtworkError
    from galley.images.previews import preview_cover

    target = output or source.with_suffix(".preview.png")
    try:
        profile = load_profile(profile_id)
        result = preview_cover(source, target, profile)
    except (ArtworkError, ProfileError, OSError) as error:
        reason = error.reason if isinstance(error, ArtworkError) else type(error).__name__
        if as_json:
            typer.echo(json.dumps({"outcome": "refused", "reason": reason, "detail": str(error)}))
        else:
            typer.echo(f"Cannot preview cover: {error}", err=True)
        raise typer.Exit(3) from None
    typer.echo(json.dumps(result, sort_keys=True) if as_json else f"Preview: {target}")
