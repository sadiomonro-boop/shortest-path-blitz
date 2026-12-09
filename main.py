"""Shortest-path solver: one Dijkstra run per distinct source.

Reads one case from /input/<id>.in, writes one answer per query to
/output/<id>.out. The directories come from MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR when the harness sets them, else /input and /output.
Falls back to stdin/stdout only when the input directory is empty.

Design for speed (CPU time is the score):
  * whole-file parse: a single map(int, data.split()) pass;
  * flat adjacency arrays (head/next/to/w) -- no per-edge tuples or dicts;
  * one dist array shared by all sources, guarded by a version stamp, so a
    new source costs O(1) instead of a fresh O(N) list;
  * queries grouped by source, then by target, so each distinct (s, t) pair
    is answered once and Dijkstra stops as soon as every target of the
    current source is settled;
  * exact Python ints throughout -- answers pass 2**53, so no floats.
"""

import os
import sys
from heapq import heappop, heappush


def solve(nums):
    n = nums[0]
    m = nums[1]
    q = nums[2]

    head = [-1] * n
    to = [0] * m
    wt = [0] * m
    nxt = [-1] * m
    i = 3
    for e in range(m):
        u = nums[i]
        v = nums[i + 1]
        w = nums[i + 2]
        i += 3
        to[e] = v
        wt[e] = w
        nxt[e] = head[u]
        head[u] = e

    ans = [-1] * q
    by_src = {}
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        if s == t:
            ans[qi] = 0
            continue
        tgts = by_src.get(s)
        if tgts is None:
            by_src[s] = {t: [qi]}
        else:
            lst = tgts.get(t)
            if lst is None:
                tgts[t] = [qi]
            else:
                lst.append(qi)

    if by_src:
        dist = [0] * n
        seen = [0] * n
        token = 0
        push = heappush
        pop = heappop
        for s, tgts in by_src.items():
            token += 1
            dist[s] = 0
            seen[s] = token
            heap = [(0, s)]
            remaining = len(tgts)
            while heap and remaining:
                du, u = pop(heap)
                if du != dist[u]:
                    continue
                lst = tgts.pop(u, None)
                if lst is not None:
                    for qi in lst:
                        ans[qi] = du
                    remaining -= 1
                    if remaining == 0:
                        break
                e = head[u]
                while e != -1:
                    v = to[e]
                    nd = du + wt[e]
                    if seen[v] != token or nd < dist[v]:
                        seen[v] = token
                        dist[v] = nd
                        push(heap, (nd, v))
                    e = nxt[e]
            if remaining:
                for t, lst in tgts.items():
                    if seen[t] != token:
                        for qi in lst:
                            ans[qi] = -1
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = []
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        pass
    names = [nm for nm in names if nm.endswith(".in")]
    if names:
        nm = names[0]
        with open(os.path.join(in_dir, nm), "rb") as f:
            data = f.read()
        out_path = os.path.join(out_dir, nm[:-3] + ".out")
        os.makedirs(out_dir, exist_ok=True)
    else:
        data = sys.stdin.buffer.read()
        out_path = None

    nums = list(map(int, data.split())) if data else []
    if not nums:
        if out_path is not None:
            with open(out_path, "w") as f:
                f.write("")
        return
    ans = solve(nums)
    text = "\n".join(map(str, ans)) + "\n"
    if out_path is not None:
        with open(out_path, "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
