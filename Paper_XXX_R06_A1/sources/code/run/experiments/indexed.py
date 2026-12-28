"""Regenerate the first 10,000 indexed zeros in independent FLINT batches."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from flint import acb, ctx
import sys

BITS = 640
TOTAL = 10000
BATCH = 250


def block(start):
    ctx.prec = BITS
    zeros = acb.zeta_zeros(start, BATCH)
    if len(zeros) != BATCH:
        raise ArithmeticError(f"incomplete batch at {start}")
    lines = []
    for n, z in enumerate(zeros, start):
        if not (z.real == ctx_half() and z.imag > 0 and z.imag.rel_accuracy_bits() >= BITS - 8):
            raise ArithmeticError(f"unresolved zero at {n}")
        lines.append(f"{n}\t{z.imag.str(192)}\n")
    return "".join(lines)


def ctx_half():
    # 0.5 is an exactly representable dyadic.
    return 0.5


def regenerate(target, workers):
    starts = range(1, TOTAL + 1, BATCH)
    with ProcessPoolExecutor(max_workers=workers) as pool, target.open("x", encoding="ascii", newline="") as f:
        for part in pool.map(block, starts):
            f.write(part)
            f.flush()


if __name__ == "__main__":
    regenerate(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv)>2 else 4)
