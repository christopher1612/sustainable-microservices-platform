"""Order statistics for the stationary R2 matrix.

Kepler values stay estimates. A p-value does not attribute a saving.
Zones are not summed here.
"""

import math


def resumen(values):
    if not values:
        raise ValueError("empty sample")
    ordered = sorted(values)
    n = len(ordered)
    return {
        "n": n,
        "mediana": _median(ordered),
        "q1": _hinge(ordered, lower=True),
        "q3": _hinge(ordered, lower=False),
        "iqr": _hinge(ordered, lower=False) - _hinge(ordered, lower=True),
        "min": ordered[0],
        "max": ordered[-1],
    }


def cliff_delta(first, second):
    if not first or not second:
        raise ValueError("empty sample")
    greater = lesser = 0
    for left in first:
        for right in second:
            if left > right:
                greater += 1
            elif left < right:
                lesser += 1
    return (greater - lesser) / (len(first) * len(second))


def magnitud_cliff(delta):
    magnitude = abs(delta)
    if magnitude < 0.147:
        return "despreciable"
    if magnitude < 0.33:
        return "pequeno"
    if magnitude < 0.474:
        return "mediano"
    return "grande"


def mann_whitney(first, second):
    """Return U for `first` and a two-sided normal p-value with tie correction."""
    if not first or not second:
        raise ValueError("empty sample")
    n1 = len(first)
    n2 = len(second)
    greater = ties = 0
    for left in first:
        for right in second:
            if left > right:
                greater += 1
            elif left == right:
                ties += 1
    statistic = greater + 0.5 * ties
    mean = n1 * n2 / 2
    sigma = _mann_whitney_sigma(first, second)
    if sigma == 0:
        return statistic, 1.0
    distance = abs(statistic - mean) - 0.5
    z_score = max(distance, 0.0) / sigma
    p_value = min(1.0, 2.0 * _norm_sf(z_score))
    return statistic, p_value


def comparar(original, r2):
    statistic, p_value = mann_whitney(original, r2)
    delta = cliff_delta(original, r2)
    return {
        "u": statistic,
        "p": p_value,
        "delta": delta,
        "magnitud": magnitud_cliff(delta),
    }


def _median(ordered):
    n = len(ordered)
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return 0.5 * (ordered[mid - 1] + ordered[mid])


def _hinge(ordered, lower):
    n = len(ordered)
    if n == 1:
        return ordered[0]
    if n % 2:
        half = ordered[: n // 2] if lower else ordered[n // 2 + 1 :]
    else:
        half = ordered[: n // 2] if lower else ordered[n // 2 :]
    return _median(half)


def _mann_whitney_sigma(first, second):
    n1 = len(first)
    n2 = len(second)
    n = n1 + n2
    tie_term = 0
    combined = sorted(first + second)
    index = 0
    while index < n:
        run = index
        while run < n and combined[run] == combined[index]:
            run += 1
        size = run - index
        if size > 1:
            tie_term += size * size * size - size
        index = run
    variance = n1 * n2 * (n + 1) / 12.0
    if n > 1:
        variance -= n1 * n2 * tie_term / (12.0 * n * (n - 1))
    return math.sqrt(max(variance, 0.0))


def _norm_sf(z_score):
    return 0.5 * math.erfc(z_score / math.sqrt(2.0))


# Paired analysis for Campaign 2 (block differences B - A).


def wilcoxon_signed_rank(diffs):
    """Exact two-sided Wilcoxon signed-rank test.

    Zero differences are dropped (Wilcoxon's convention). Tied absolute
    differences get average ranks and the null distribution is the exact
    conditional one over all 2^n sign patterns of those ranks.
    """
    nonzero = [float(d) for d in diffs if d != 0]
    zeros = len(diffs) - len(nonzero)
    n = len(nonzero)
    if n == 0:
        return {"n": 0, "zeros": zeros, "w_plus": 0.0, "p": 1.0}
    ranks = _average_ranks([abs(d) for d in nonzero])
    doubled = [int(round(2 * r)) for r in ranks]
    w_plus_doubled = sum(r for r, d in zip(doubled, nonzero) if d > 0)
    counts = _signed_rank_counts(doubled)
    total = 2**n
    lower = sum(c for s, c in counts.items() if s <= w_plus_doubled) / total
    upper = sum(c for s, c in counts.items() if s >= w_plus_doubled) / total
    w_plus = w_plus_doubled / 2
    if w_plus == int(w_plus):
        w_plus = int(w_plus)
    return {"n": n, "zeros": zeros, "w_plus": w_plus, "p": min(1.0, 2.0 * min(lower, upper))}


def hodges_lehmann(diffs, confidence=0.95):
    """Median of Walsh averages and its distribution-free interval.

    The interval uses the exact no-ties signed-rank distribution: with
    M = n(n+1)/2 Walsh averages, the bounds are the c-th and (M+1-c)-th
    order statistics, c the largest integer with P(T+ <= c-1) <= alpha/2.
    `ci` is None when n is too small for the requested confidence.
    """
    values = [float(d) for d in diffs]
    n = len(values)
    if n == 0:
        raise ValueError("empty sample")
    walsh = sorted((values[i] + values[j]) / 2 for i in range(n) for j in range(i, n))
    estimate = _median(walsh)
    counts = _signed_rank_counts(list(range(1, n + 1)))
    total = 2**n
    alpha_half = (1 - confidence) / 2
    cumulative = 0
    c = 0
    for s in range(0, n * (n + 1) // 2 + 1):
        cumulative += counts.get(s, 0)
        if cumulative / total <= alpha_half:
            c = s + 1
        else:
            break
    if c < 1:
        return {"estimate": estimate, "ci": None, "confidence": None, "n": n}
    tail = sum(counts.get(s, 0) for s in range(0, c)) / total
    m = len(walsh)
    return {
        "estimate": estimate,
        "ci": [walsh[c - 1], walsh[m - c]],
        "confidence": 1 - 2 * tail,
        "n": n,
    }


def holm(pvalues):
    """Holm step-down adjusted p-values, in the input order."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, index in enumerate(order):
        value = min(1.0, (m - rank) * pvalues[index])
        running = max(running, value)
        adjusted[index] = running
    return adjusted


def linear_fit(x, y):
    """Ordinary least squares y = intercept + slope * x, with R^2 and residuals."""
    n = len(x)
    if n != len(y) or n < 2:
        raise ValueError("need two or more paired points")
    mean_x = sum(x) / n
    mean_y = sum(y) / n
    sxx = sum((v - mean_x) ** 2 for v in x)
    if sxx == 0:
        raise ValueError("x has no spread")
    sxy = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
    slope = sxy / sxx
    intercept = mean_y - slope * mean_x
    residuals = [b - (intercept + slope * a) for a, b in zip(x, y)]
    ss_res = sum(r * r for r in residuals)
    ss_tot = sum((b - mean_y) ** 2 for b in y)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
    return {"intercept": intercept, "slope": slope, "r2": r2, "residuals": residuals, "n": n}


def quadratic_fit(x, y):
    """Least squares y = a + b x + c x^2 through the normal equations."""
    n = len(x)
    if n != len(y) or n < 3:
        raise ValueError("need three or more paired points")
    sums = [sum(v**k for v in x) for k in range(5)]
    rhs = [sum(b * a**k for a, b in zip(x, y)) for k in range(3)]
    matrix = [[sums[i + j] for j in range(3)] for i in range(3)]
    a, b, c = _solve3(matrix, rhs)
    residuals = [yy - (a + b * xx + c * xx * xx) for xx, yy in zip(x, y)]
    mean_y = sum(y) / n
    ss_res = sum(r * r for r in residuals)
    ss_tot = sum((v - mean_y) ** 2 for v in y)
    return {"a": a, "b": b, "c": c, "r2": 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0}


def normal_quantile(p):
    """Inverse standard normal CDF by bisection on erfc (enough for planning)."""
    if not 0 < p < 1:
        raise ValueError("p must be in (0, 1)")
    low, high = -12.0, 12.0
    for _ in range(200):
        mid = (low + high) / 2
        if 1 - _norm_sf(mid) < p:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def bootstrap_joint(groups, statistic, replicas=10000, seed=0, confidence=0.95):
    """Percentile bootstrap with every group resampled independently.

    Each group element is resampled whole, so a tuple (a pair, a block)
    stays together. `statistic` receives one resampled list per group and
    may return None for a degenerate resample, which is skipped and counted.
    """
    import random

    rng = random.Random(seed)
    groups = [list(group) for group in groups]
    if any(not group for group in groups):
        raise ValueError("empty group")
    estimate = statistic(*groups)
    values = []
    skipped = 0
    for _ in range(replicas):
        resampled = [[group[rng.randrange(len(group))] for _ in group] for group in groups]
        value = statistic(*resampled)
        if value is None:
            skipped += 1
        else:
            values.append(value)
    if not values:
        raise ValueError("every resample was degenerate")
    values.sort()
    alpha = 1 - confidence
    return {
        "estimate": estimate,
        "ci": [_percentile(values, alpha / 2), _percentile(values, 1 - alpha / 2)],
        "replicas": replicas,
        "skipped": skipped,
        "seed": seed,
    }


def _percentile(ordered, q):
    position = q * (len(ordered) - 1)
    low = int(math.floor(position))
    high = min(low + 1, len(ordered) - 1)
    weight = position - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def _average_ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    index = 0
    while index < len(order):
        run = index
        while run + 1 < len(order) and values[order[run + 1]] == values[order[index]]:
            run += 1
        average = (index + run) / 2 + 1
        for k in range(index, run + 1):
            ranks[order[k]] = average
        index = run + 1
    return ranks


def _signed_rank_counts(ranks):
    """Number of sign patterns giving each positive-rank sum (integer ranks)."""
    counts = {0: 1}
    for rank in ranks:
        fresh = dict(counts)
        for total, count in counts.items():
            fresh[total + rank] = fresh.get(total + rank, 0) + count
        counts = fresh
    return counts


def _solve3(matrix, rhs):
    rows = [list(row) + [value] for row, value in zip(matrix, rhs)]
    for col in range(3):
        pivot = max(range(col, 3), key=lambda r: abs(rows[r][col]))
        if abs(rows[pivot][col]) < 1e-15:
            raise ValueError("singular system")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        for r in range(3):
            if r != col:
                factor = rows[r][col] / rows[col][col]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[col])]
    return [rows[i][3] / rows[i][i] for i in range(3)]
