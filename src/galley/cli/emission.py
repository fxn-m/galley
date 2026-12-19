"""Emit one finished Report and every side effect the command that produced it owns."""

from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

import typer

from galley.output.emission import emit_outputs
from galley.output.evidence import EvidenceBundle
from galley.output.publication import Publication
from galley.report.envelope import Report, ReportRun, report_json
from galley.report.render import render_report
from galley.report.brief import render_brief

SUMMARY_OPTION = typer.Option(
    "--summary", help="Print compact JSON for review. Retained Reports stay complete."
)
BRIEF_OPTION = typer.Option(
    "--brief", help="Show the result and reading concerns, not the full report."
)


def require_format(*, brief: bool, as_json: bool, summary: bool = False) -> None:
    if summary and (brief or as_json):
        raise typer.BadParameter("choose only one output format", param_hint="--summary")
    if brief and as_json:
        raise typer.BadParameter("choose --brief or --json, not both", param_hint="--brief")


def require_destination(
    report_out: Path | None, evidence_dir: Path | None = None, *, overwrite: bool
) -> None:
    """Reject `--overwrite` where the command owns no output it could replace."""

    if overwrite and report_out is None and evidence_dir is None:
        raise typer.BadParameter(
            "requires --report-out or --evidence-dir", param_hint="--overwrite"
        )


def emit(
    report: Report,
    subject: Path | None,
    report_out: Path | None,
    *,
    as_json: bool,
    overwrite: bool,
    run: ReportRun,
    brief: bool = False,
    summary: bool = False,
    evidence: EvidenceBundle | None = None,
    artifact: Publication | None = None,
    additional_inputs: Sequence[Path] = (),
) -> NoReturn:
    """Write every owned output in the fixed order, then render the same Report to stdout."""

    emission = emit_outputs(
        report,
        source=subject,
        additional_inputs=additional_inputs,
        report_out=report_out,
        overwrite=overwrite,
        run=run,
        evidence=evidence,
        artifact=artifact,
    )
    if summary:
        from galley.report.summary import render_summary

        directory = str(evidence.directory.absolute()) if evidence is not None else None
        rendered = render_summary(emission.report, directory)
    else:
        render = report_json if as_json else render_brief if brief else render_report
        rendered = render(emission.report)
    typer.echo(rendered, nl=False)
    raise typer.Exit(emission.exit_code)
