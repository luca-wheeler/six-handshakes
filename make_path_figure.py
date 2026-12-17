"""Highlight paths between two students in the school friendship network.

Uses the same data, friendship rule and layout as make_school_graph.py, so the
picture lines up with the one it draws. Everyone else is greyed out.

Usage (get the data first: see make_school_graph.py):
    python3 make_path_figure.py data/school1 school1_paths
    python3 make_path_figure.py data/school1 school1_paths 12 287   # choose the two students

Data: Ruiz-Garcia et al., PNAS 120(13) e2215041120 (2023); Zenodo 10.5281/zenodo.7647000 (CC BY 4.0).
Needs: networkx, matplotlib  (pip install networkx matplotlib)
Code written with Claude (Anthropic).
"""
import random
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

sys.path.insert(0, str(Path(__file__).parent))
from make_school_graph import SEED, friendship_graph, load, small_world_stats  # noqa: E402

# ---------- settings you might change ----------
TARGET_DISTANCE = 6     # when no students are given, pick a pair this many handshakes apart
N_ALTERNATIVES = 3      # longer routes to show alongside the shortest one
GREY_NODE, GREY_EDGE = "#d9d9d9", "#e6e6e6"
SHORTEST_COLOUR = "#D55E00"
ALT_COLOURS = ["#0072B2", "#009E73", "#CC79A7", "#56B4E9"]   # Okabe-Ito; no orange/red, so only the shortest path uses the accent
LEGEND_FONTSIZE = 18


def pick_pair(H):
    """A reproducible pair of students exactly TARGET_DISTANCE apart, each with a few friends."""
    rng = random.Random(SEED)
    nodes = sorted(n for n in H if H.degree(n) >= 4)
    rng.shuffle(nodes)
    for a in nodes:
        dist = nx.single_source_shortest_path_length(H, a)
        far = sorted(b for b, k in dist.items() if k == TARGET_DISTANCE and H.degree(b) >= 4)
        if far:
            return a, rng.choice(far)
    raise ValueError(f"No pair of students at distance {TARGET_DISTANCE}")


def choose_paths(H, a, b):
    """The shortest path, then strictly longer routes that share no in-between students:
    remove the students used so far and find the next shortest route. Routes of the same
    length as the shortest (there are often several) are removed but not drawn."""
    shortest = nx.shortest_path(H, a, b)
    chosen, used = [], set(shortest[1:-1])
    for _ in range(50):
        try:
            path = nx.shortest_path(H.subgraph(set(H) - used), a, b)
        except nx.NetworkXNoPath:
            break
        used |= set(path[1:-1])
        if len(path) > len(shortest):
            chosen.append(path)
        if len(chosen) == N_ALTERNATIVES:
            break
    return shortest, sorted(chosen, key=len)


def path_edges(path):
    return list(zip(path, path[1:]))


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/school1")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("school1_paths")
    ratings, groups = load(folder)
    H, _, _ = small_world_stats(friendship_graph(ratings, groups))
    a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else pick_pair(H)
    shortest, alternatives = choose_paths(H, a, b)
    n_shortest = sum(1 for _ in nx.all_shortest_paths(H, a, b))

    # identical layout to make_school_graph.py
    pos = nx.spring_layout(H, seed=SEED, iterations=300, k=0.08)
    fig, ax = plt.subplots(figsize=(8, 8))
    nx.draw_networkx_edges(H, pos, ax=ax, width=0.4, edge_color=GREY_EDGE)
    nx.draw_networkx_nodes(H, pos, ax=ax, node_size=14, node_color=GREY_NODE, linewidths=0)

    for path, colour in zip(alternatives, ALT_COLOURS):
        nx.draw_networkx_edges(H, pos, edgelist=path_edges(path), ax=ax, width=2.2,
                               edge_color=colour, alpha=0.85)
        nx.draw_networkx_nodes(H, pos, nodelist=path[1:-1], ax=ax, node_size=45,
                               node_color=colour, edgecolors="white", linewidths=0.6)
        ax.plot([], [], color=colour, lw=2.2, label=f"{len(path) - 1} handshakes")

    nx.draw_networkx_edges(H, pos, edgelist=path_edges(shortest), ax=ax, width=4,
                           edge_color=SHORTEST_COLOUR)
    nx.draw_networkx_nodes(H, pos, nodelist=shortest[1:-1], ax=ax, node_size=70,
                           node_color=SHORTEST_COLOUR, edgecolors="white", linewidths=0.8)
    ax.plot([], [], color=SHORTEST_COLOUR, lw=4, label=f"{len(shortest) - 1} handshakes (shortest"
            + (f"; one of {n_shortest} routes this short)" if n_shortest > 1 else ")"))

    nx.draw_networkx_nodes(H, pos, nodelist=[a, b], ax=ax, node_size=320, node_color="black",
                           edgecolors="white", linewidths=1.5)
    nx.draw_networkx_labels(H, pos, labels={a: "A", b: "B"}, ax=ax, font_color="white",
                            font_weight="bold", font_size=11)

    handles, labels = ax.get_legend_handles_labels()
    order = [len(handles) - 1] + list(range(len(handles) - 1))   # shortest first, then by length
    ax.legend([handles[i] for i in order], [labels[i] for i in order], loc="upper left",
              frameon=False, fontsize=LEGEND_FONTSIZE)
    ax.axis("off")
    ax.margins(0.02)
    fig.tight_layout()
    fig.savefig(out.with_suffix(".pdf"))
    fig.savefig(out.with_suffix(".png"), dpi=200)

    print(f"Students A = {a}, B = {b}")
    print(f"Shortest: {len(shortest) - 1} handshakes via {shortest}")
    for p in alternatives:
        print(f"Alternative: {len(p) - 1} handshakes via {p}")
    print(f"Number of different shortest paths A-B: {n_shortest}")
    print(f"Saved {out.with_suffix('.pdf')} and {out.with_suffix('.png')}")


if __name__ == "__main__":
    main()
