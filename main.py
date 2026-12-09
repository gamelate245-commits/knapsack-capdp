# 0/1 Knapsack Blitz — make.fun program/v1 entry (Python 3.13, standard library only).
# Reads the batch from /input/<id>.in (the only file in /input) and writes one
# answer line per case to /output/<id>.out. Standard input is closed and
# standard output is not read by the grader, so this program works on files.
# (For local testing, MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the
# directories; with no input directory at all it reads stdin and prints answers.)
# Primary method: capacity DP. Value DP / meet-in-the-middle are fallbacks for
# cases where capacity DP would blow up; every case still answers exactly.

import os
import sys
from bisect import bisect_right

LIMIT = 2_000_000


def solve_capacity_dp(items, W):
    """items: usable (weight, value) pairs, all weight <= W and value > 0.
    0/1 DP over capacities, optimised in two ways over the textbook loop:
    (1) items sorted by weight ascending, and each item's scan limited to
    capacities up to the cumulative weight processed so far — capacities
    beyond that cannot be reached yet; (2) before each scan, the plateau
    dp[sold+1 .. lim] is filled with dp[sold]: with capacity beyond the
    weight processed so far every processed item fits, so the "don't take"
    value there is dp[sold]. The fill is a C-speed slice assignment and is
    what keeps the limited scan exact (without it dp[c] above the old
    cumulative weight would read as 0 instead of dp[sold]).
    Returns max total value."""
    items = sorted(items)
    dp = [0] * (W + 1)
    total = 0
    for w, v in items:
        sold = total
        total += w
        lim = W if total > W else total
        if lim > sold:
            base = dp[sold]
            dp[sold + 1:lim + 1] = [base] * (lim - sold)
        for c in range(lim, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def solve_value_dp(items, W, total_value):
    """DP over values: dp[x] = min weight achieving total value x.
    Returns max value with weight <= W."""
    INF = 10 ** 30
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        for x in range(total_value, v - 1, -1):
            nw = dp[x - v] + w
            if nw < dp[x]:
                dp[x] = nw
    for x in range(total_value, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _subsets(items):
    """All (weight, value) subset sums of items, Pareto-pruned:
    sorted by weight, strictly increasing value."""
    sums = [(0, 0)]
    for w, v in items:
        sums = sums + [(sw + w, sv + v) for sw, sv in sums]
    sums.sort()
    pruned = []
    best = -1
    for w, v in sums:
        if v > best:
            pruned.append((w, v))
            best = v
    return pruned


def solve_mitm(items, W):
    """Meet in the middle for n <= 30. Exact."""
    half = len(items) // 2
    left = _subsets(items[:half])
    right = _subsets(items[half:])
    r_weights = [w for w, _ in right]
    r_values = [v for _, v in right]
    best = 0
    for wl, vl in left:
        if wl > W:
            continue
        i = bisect_right(r_weights, W - wl) - 1
        if i >= 0:
            tot = vl + r_values[i]
            if tot > best:
                best = tot
    return best


def solve_case(items, W):
    """items: raw (weight, value) pairs. Returns exact max total value."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    n = len(usable)
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n * W <= LIMIT:
        return solve_capacity_dp(usable, W)
    if n * total_v <= LIMIT:
        return solve_value_dp(usable, W, total_v)
    if n <= 30:
        return solve_mitm(usable, W)
    # Unreachable under the stated bounds; cheapest DP as a last resort.
    if W <= total_v:
        return solve_capacity_dp(usable, W)
    return solve_value_dp(usable, W, total_v)


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir) if f.endswith('.in')]
        if not names:
            return
        names.sort()
        name = names[0]
        with open(os.path.join(in_dir, name), 'r') as fh:
            data = fh.read()
        out_name = name[:-3] + '.out'
        out_path = os.path.join(out_dir, out_name)
    else:
        data = sys.stdin.read()
        out_path = None

    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n, W = nums[pos], nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, W)))

    text = '\n'.join(answers) + ('\n' if answers else '')
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, 'w') as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == '__main__':
    main()
