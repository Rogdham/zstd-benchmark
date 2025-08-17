import math
from timeit import timeit


def measure(stmt: str, iterations: int, /, **glob: dict[str, object]) -> float:
    return timeit(stmt=stmt, globals=glob, number=iterations)


def estimate(target_time: float, stmt: str, /, **glob: dict[str, object]) -> int:
    iterations = 1
    while True:
        duration = measure(stmt, iterations, **glob)
        if duration > target_time / 20:
            break
        iterations *= 10
    return math.ceil(iterations * target_time / duration)
