import argparse
import gc
import json
import platform
import sys
from contextlib import suppress
from pathlib import Path
from typing import Iterator

from .cases import Case, gen_cases
from .implementations import IMPLEMENTATIONS, Implementation
from .runner import estimate, measure


def platform_freethreaded() -> bool:
    with suppress(AttributeError):
        return not sys._is_gil_enabled()
    return False


def estimate_cases(
    workdir: Path, implementation: Implementation, target_time: float
) -> dict[str, int]:
    estimates: dict[str, int] = {}
    for case in gen_cases(workdir):
        print("...running", case.digest())
        fct = getattr(implementation, case.name)
        iterations = estimate(target_time, case.stmt, fct=fct, **case.glob)
        estimates[case.digest()] = min(iterations, 100_000)
    return estimates


def run_cases(
    workdir: Path, implementation: Implementation, estimates: dict[str, int]
) -> Iterator[tuple[Case, int, float]]:
    for case in gen_cases(workdir):
        print("...running", case.digest())
        iterations = estimates[case.digest()]
        fct = getattr(implementation, case.name)
        yield case, iterations, measure(case.stmt, iterations, fct=fct, **case.glob)
        gc.collect()


def entrypoint() -> None:
    parser = argparse.ArgumentParser()
    parser_command = parser.add_subparsers(dest="command", required=True)

    parser_estimate = parser_command.add_parser("estimate")
    parser_estimate.add_argument("workdir", type=Path)
    parser_estimate.add_argument("estimates", type=Path)
    parser_estimate.add_argument("duration", type=float)

    parser_run = parser_command.add_parser("run")
    parser_run.add_argument("workdir", type=Path)
    parser_run.add_argument("estimates", type=Path)
    parser_run.add_argument(
        "implementation",
        choices=["backports", "pyzstd", "stdlib", "zstandard", "zstd"],
    )
    parser_run.add_argument("output", type=Path)

    opts = parser.parse_args()
    if opts.command == "estimate":
        implementation = IMPLEMENTATIONS["backports"]()
        estimates = estimate_cases(opts.workdir, implementation, opts.duration)
        opts.estimates.write_text(json.dumps(estimates, indent=2))

    elif opts.command == "run":
        estimates = json.loads(opts.estimates.read_text())
        implementation = IMPLEMENTATIONS[opts.implementation]()
        with opts.output.open("a") as f:
            for case, iterations, duration in run_cases(
                opts.workdir, implementation, estimates
            ):
                f.write(
                    json.dumps(
                        {
                            "name": case.name,
                            "size": case.size,
                            "level": case.level,
                            "python": {
                                "name": platform.python_implementation(),
                                "version": platform.python_version(),
                                "freethreaded": platform_freethreaded(),
                            },
                            "implementation": {
                                "name": implementation.name,
                                "version": implementation.version,
                            },
                            "iterations": iterations,
                            "duration": duration,
                        },
                        indent=None,
                    )
                )
                f.write("\n")
                f.flush()


if __name__ == "__main__":
    entrypoint()
