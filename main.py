"""Shortest-path solver: one Dijkstra run per distinct source.

Reads one case from /input/<id>.in, writes one answer per query to
/output/<id>.out. The directories come from MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR when the harness sets them, else /input and /output.
The env input dir is used only when it actually holds a .in file;
otherwise /input is used. No stdin fallback: stdin is closed in grading.

Design for speed (CPU time is the score):
  * whole-file parse: a single map(int, data.split()) pass;
  * flat adjacency arrays (head/next/to/w) built from C-speed slices
    of the token list -- no per-edge tuples or dicts;
  * one dist array shared by all sources, guarded by a version stamp, so a
    new source costs O(1) instead of a fresh O(N) list;
  * queries grouped by source, then by target, so each distinct (s, t) pair
    is answered once and Dijkstra stops as soon as every target of the
    current source is settled; targets of the running source are
    registered in a flat `want` list, so settling one is a list-index
    read instead of a dict pop per heap pop;
  * heap entries are single ints, (dist << shift) | node, instead of
    (dist, node) tuples: no tuple allocation per push and plain int
    comparison in the sift (shift covers the node id range);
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
    to = nums[4:3 + 3 * m:3]
    wt = nums[5:3 + 3 * m:3]
    nxt = [-1] * m
    for e, u in enumerate(nums[3:3 + 3 * m:3]):
        nxt[e] = head[u]
        head[u] = e

    ans = [-1] * q
    by_src = {}
    i = 3 + 3 * m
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
        want = [None] * n
        token = 0
        shift = max(1, (n - 1).bit_length())
        mask = (1 << shift) - 1
        push = heappush
        pop = heappop
        for s, tgts in by_src.items():
            token += 1
            dist[s] = 0
            seen[s] = token
            heap = [s]
            remaining = len(tgts)
            for t, lst in tgts.items():
                want[t] = lst
            while heap and remaining:
                key = pop(heap)
                du = key >> shift
                u = key & mask
                if du != dist[u]:
                    continue
                lst = want[u]
                if lst is not None:
                    want[u] = None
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
                        push(heap, (nd << shift) | v)
                    e = nxt[e]
            if remaining:
                for t in tgts:
                    want[t] = None
    return ans


def _in_files(d):
    try:
        names = sorted(os.listdir(d))
    except OSError:
        return []
    return [nm for nm in names if nm.endswith(".in")]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = _in_files(in_dir)
    if not names and in_dir != "/input":
        # Env dir has no .in file: fall back to the literal /input.
        in_dir = "/input"
        names = _in_files(in_dir)
    if not names:
        sys.stderr.write("error: no .in file found in %s\n" % in_dir)
        sys.exit(2)
    if len(names) > 1:
        sys.stderr.write(
            "error: multiple .in files in %s: %s\n" % (in_dir, ", ".join(names))
        )
        sys.exit(2)
    nm = names[0]
    with open(os.path.join(in_dir, nm), "rb") as f:
        data = f.read()
    out_path = os.path.join(out_dir, nm[:-3] + ".out")
    os.makedirs(out_dir, exist_ok=True)

    nums = list(map(int, data.split())) if data else []
    if not nums:
        with open(out_path, "w") as f:
            f.write("")
        return
    ans = solve(nums)
    text = "\n".join(map(str, ans)) + "\n"
    with open(out_path, "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
