"""Exact minimum vertex cover sizes for a batch of small graphs.

A minimum vertex cover is the complement of a maximum independent set,
and a maximum independent set of a graph is a maximum clique of its
complement graph.  So each graph is solved as a maximum-clique problem
on the complement, with a Tomita-style branch and bound: candidates are
greedily coloured (each colour class is an independent set of the
complement, so a clique takes at most one vertex per colour), vertices
are tried in reverse colour order, and a branch is pruned when its
depth plus the colour number cannot beat the best clique found.

Vertices are first relabelled by increasing degree in the original
graph, which is decreasing degree in the complement, so the colouring
meets the most connected complement vertices first and the bound stays
tight.  A greedy independent set (same order) seeds the lower bound.
Adjacency is kept in Python integer bitmasks, so candidate-set
intersections are single big-int operations.

Input: the only file in /input, a batch of graphs.  Output: one exact
minimum vertex cover size per line in /output/<id>.out.
"""

from os import listdir

BIT = [1 << i for i in range(40)]


def max_independent_set(adj, n):
    """Size of a maximum independent set of the graph given by adj."""
    # Relabel by increasing degree; build complement adjacency masks.
    order = sorted(range(n), key=lambda v: adj[v].bit_count())
    pos = [0] * n
    for i, v in enumerate(order):
        pos[v] = i
    full = (1 << n) - 1
    cadj = [0] * n
    for i, v in enumerate(order):
        comp = full & ~adj[v] & ~BIT[v]
        mask = 0
        while comp:
            low = comp & -comp
            mask |= BIT[pos[low.bit_length() - 1]]
            comp ^= low
        cadj[i] = mask
    cadj = tuple(cadj)

    # Greedy independent set in the same order: a starting lower bound.
    rest = full
    best = 0
    for v in order:
        if (rest >> v) & 1:
            best += 1
            rest &= ~(adj[v] | BIT[v])
            if not rest:
                break
    best = [best]

    def expand(candidates, depth):
        # Greedy colouring of the complement candidates.
        verts = []
        colors = []
        add_vert = verts.append
        add_color = colors.append
        pool = candidates
        color = 0
        while pool:
            color += 1
            avail = pool
            while avail:
                low = avail & -avail
                v = low.bit_length() - 1
                add_vert(v)
                add_color(color)
                pool ^= low
                avail ^= low
                avail &= ~cadj[v]
        # Try vertices from the largest colour number down; once the
        # colour bound cannot beat the incumbent, no earlier vertex can.
        for i in range(len(verts) - 1, -1, -1):
            if depth + colors[i] <= best[0]:
                return
            v = verts[i]
            nxt = candidates & cadj[v]
            if nxt:
                expand(nxt, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            candidates &= ~BIT[v]

    expand(full, 0)
    return best[0]


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    answers = []
    idx = 1
    for _ in range(nums[0]):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[idx]
            v = nums[idx + 1]
            idx += 2
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        answers.append(str(n - max_independent_set(adj, n)))
    return "\n".join(answers) + "\n"


def main():
    try:
        name = listdir("/input")[0]
    except OSError:
        # Local sample check only; grading always provides /input.
        with open(0, "rb") as fh:
            data = fh.read()
        with open(1, "w") as fh:
            fh.write(solve(data))
        return
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
