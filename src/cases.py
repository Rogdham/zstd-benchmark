from pathlib import Path
from typing import Iterator, NamedTuple


class Case(NamedTuple):
    name: str
    stmt: str
    glob: dict[str, object]
    size: str
    level: int

    def digest(self) -> str:
        return f"{self.name}.{self.size}.{self.level}"


def gen_cases(workdir: Path) -> Iterator[Case]:
    # compress direct
    for size in ("1k", "1M", "1G"):
        data = (workdir / f"enwik.{size}").read_bytes()
        for level in (3, 10, 17):
            if size == "1G" and level > 3:
                continue
            yield Case(
                name="compress",
                stmt="fct(data, level)",
                glob={"data": data, "level": level},
                size=size,
                level=level,
            )

    # decompress direct
    for size in ("1k", "1M", "1G"):
        for level in (3, 10, 17):
            data = (workdir / f"enwik.{size}.{level}.zst").read_bytes()
            yield Case(
                name="decompress",
                stmt="fct(data)",
                glob={"data": data},
                size=size,
                level=level,
            )
