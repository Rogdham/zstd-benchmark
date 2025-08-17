from importlib.metadata import version
from typing import Callable, NamedTuple


class Implementation(NamedTuple):
    name: str
    version: str
    compress: Callable[[bytes, int], bytes]
    decompress: Callable[[bytes], bytes]


def gen_backportzstd_implementation() -> Implementation:
    import backports.zstd

    return Implementation(
        name="backports.zstd",
        version=version("backports-zstd"),
        compress=backports.zstd.compress,
        decompress=backports.zstd.decompress,
    )


def gen_stdlib_implementation() -> Implementation:
    import compression.zstd

    return Implementation(
        name="stdlib",
        version="",
        compress=compression.zstd.compress,
        decompress=compression.zstd.decompress,
    )


def gen_pyzstd_implementation() -> Implementation:
    import pyzstd

    return Implementation(
        name="pyzstd",
        version=version("pyzstd"),
        compress=pyzstd.compress,
        decompress=pyzstd.decompress,
    )


def gen_zstandard_implementation() -> Implementation:
    import zstandard

    return Implementation(
        name="zstandard",
        version=version("zstandard"),
        compress=zstandard.compress,
        decompress=zstandard.decompress,
    )


def gen_zstd_implementation() -> Implementation:
    import zstd as python_zstd

    return Implementation(
        name="zstd",
        version=version("zstd"),
        compress=lambda data, level: python_zstd.compress(data, level, 1),
        decompress=python_zstd.decompress,
    )


IMPLEMENTATIONS: dict[str, Callable[[], Implementation]] = {
    "backports": gen_backportzstd_implementation,
    "stdlib": gen_stdlib_implementation,
    "pyzstd": gen_pyzstd_implementation,
    "zstandard": gen_zstandard_implementation,
    "zstd": gen_zstd_implementation,
}
