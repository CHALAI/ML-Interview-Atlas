"""Build the ranking lab's synthetic results with the notebook's frozen protocol."""
from math import ceil
from random import Random


def requests(seed, n):
    rng = Random(seed)
    for _ in range(n):
        head = rng.choice((3, 4, 6, 9, 13, 18))
        pool = []
        for i in range(24):
            score = rng.randint(70, 96) if i < head else rng.randint(30, 69)
            pool.append((i, score, rng.randint(-22, 22)))
        # Stable ties are broken by the original item number in both rankings.
        pool.sort(key=lambda row: -row[1])
        winners = sorted(pool, key=lambda row: (-(row[1] + row[2]), row[0]))[:2]
        yield [row[1] for row in pool], [pool.index(row) + 1 for row in winners]


def evaluate(rows, *, k=None, margin=None):
    sizes, hits = [], 0
    for scores, positions in rows:
        size = k if k is not None else min(16, max(2, sum(scores[0] - s <= margin for s in scores)))
        sizes.append(size)
        hits += sum(pos <= size for pos in positions)
    return dict(mean=sum(sizes) / len(rows), tail=sorted(sizes)[ceil(.95 * len(rows)) - 1],
                hits=hits, total=2 * len(rows))


def comparison():
    calibration = list(requests(418, 300))
    holdout = list(requests(419, 500))
    scores = {m: evaluate(calibration, margin=m) for m in range(0, 43, 2)}
    tests = {m: evaluate(holdout, margin=m) for m in scores}
    curve = []
    for k in range(2, 17):
        valid = [m for m, row in scores.items() if row["mean"] <= k]
        selected = max(valid, key=lambda m: (scores[m]["hits"], -scores[m]["mean"], -m), default=None)
        curve.append(dict(k=k, fixed=evaluate(holdout, k=k), margin=selected,
                          calibration=scores.get(selected), adaptive=tests.get(selected)))
    return curve
