"""Time real CLI journeys and optionally keep the books for a reading comparison."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Any, cast

from PIL import Image, ImageDraw

PROSE = (
    "Early each morning the ferry left the quay, moving slowly past the breakwater. "
    "On the far shore, a light flashed twice. Nobody on deck could see the harbour yet."
)
TECHNICAL = """## The crossing

The **first** trip starts here.[^tide] See [the return](#return).

1. Check the departure board.

2. Confirm the berth and the time.

   Keep the receipt.

| Port | Morning | Afternoon | Evening |
|------|---------|-----------|---------|
| West | 06:30   | 13:45     | 18:15   |
| East | 07:15   | 14:30     | 19:00   |

```python
for departure in timetable:
    print(departure.port, departure.local_time, departure.connecting_service)
```

> Check the tide tables before setting out.

## The return {#return}

The ~~last~~ penultimate boat is the one to catch.

[^tide]: The times change in winter.
"""


def samples(directory: Path) -> dict[str, str]:
    """Synthetic, network-free inputs ranging from short prose to repeated illustrations."""

    chart = Image.new("RGB", (1800, 1200), "white")
    draw = ImageDraw.Draw(chart)
    for i in range(12):
        x = 60 + 140 * i
        draw.rectangle((x, 1000 - 65 * i, x + 100, 1050), fill=(24, 55 + 12 * i, 120))
        draw.text((x, 1060), f"Pier {i + 1}", fill="black", font_size=28)
    chart.save(directory / "piers.png")
    return {
        "short": PROSE,
        "prose": "\n\n".join(f"## Passage {n}\n\n" + (PROSE + "\n\n") * 20 for n in range(30)),
        "technical": TECHNICAL,
        "illustrated": "\n\n".join(
            f"{PROSE}\n\n![{label}](piers.png)"
            for label in ["Arrival times by pier", *["image"] * 11]
        ),
    }


def timed(*arguments: str) -> float:
    start = perf_counter()
    result = subprocess.run(
        [sys.executable, "-m", "galley", *arguments, "--json"], capture_output=True, text=True
    )
    elapsed = perf_counter() - start
    if result.returncode:
        raise RuntimeError(result.stderr or result.stdout)
    if arguments[0] == "prepare":
        report = cast(dict[str, Any], json.loads(result.stdout))
        if report["artifact"]["conformance"].get("valid") is not True:
            raise RuntimeError("A benchmark book did not pass EPUBCheck")
    return elapsed


def benchmark(root: Path, profile: str, runs: int) -> None:
    root.mkdir(parents=True, exist_ok=True)
    documents = samples(root)
    print(f"{profile}: median seconds over {runs} run(s)", flush=True)
    print(
        f"profiles list: {median(timed('profiles', 'list') for _ in range(runs)):.3f}", flush=True
    )
    for name, body in documents.items():
        source = root / f"{name}.md"
        source.write_text(f"# Ferry log: {name}\n\n{body}\n", encoding="utf-8")
        args = (str(source), "--profile", profile)
        inspections = [timed("inspect", *args) for _ in range(runs)]
        builds = [
            timed("prepare", *args, "--output", str(root / f"{name}-{n}.epub")) for n in range(runs)
        ]
        print(
            f"{name}: inspect {median(inspections):.3f}, prepare {median(builds):.3f}", flush=True
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument("--profile", default="x4-crosspoint")
    _ = parser.add_argument("--runs", type=int, default=3)
    _ = parser.add_argument("--keep", type=Path, help="Create this new directory for the samples")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    if args.keep:
        root = cast(Path, args.keep)
        root.mkdir(parents=True)
        benchmark(root, args.profile, args.runs)
    else:
        with TemporaryDirectory() as scratch:
            benchmark(Path(scratch), args.profile, args.runs)


if __name__ == "__main__":
    main()
