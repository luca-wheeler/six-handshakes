"""Draw a friendship network from the Spanish high schools data and compute
small-world statistics for the MA3L3 written piece.

Data: Ruiz-Garcia, Ozaita, Pereda & Sanchez, "Triadic influence as a proxy for
compatibility in social relationships", PNAS 120(13) e2215041120 (2023).
Zenodo DOI 10.5281/zenodo.7647000, CC BY 4.0. Processed CSV from Netzschleuder.

Get the data: download the "1" network (CSV) from
https://networks.skewed.de/net/spanish_highschools and unzip it into data/school1.

Usage:
    python3 make_school_graph.py data/school1 school1

where data/school1 contains edges.csv and nodes.csv.
Needs: networkx, matplotlib  (pip install networkx matplotlib)
Code written with Claude (Anthropic).
"""
import csv
import random
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

# ---------- settings you might change ----------
MUTUAL_ONLY = True      # True: a friendship needs both students to rate each other positively
RANDOM_SAMPLES = 20     # random graphs to average over for the comparison
SEED = 42               # fixes the layout and the random graphs, so results repeat
COLOUR_BY = "community" # "community": friendship groups found from the network itself
                        # "class": year + class from the survey (about half the students have none, shown grey)


def load(folder: Path):
    """Return (ratings, groups): ratings[(i, j)] = weight, groups[i] = 'year+class' or None."""
    groups = {}
    with open(folder / "nodes.csv", newline="") as f:
        reader = csv.reader(f)
        header = [h.strip() for h in next(reader)]
        header[0] = header[0].lstrip("# ")
        idx, year, cls = header.index("index"), header.index("Curso"), header.index("Grupo")
        for row in reader:
            g = f"{row[year]}{row[cls]}" if row[year] and row[cls] else None
            groups[int(row[idx])] = g
    ratings = {}
    with open(folder / "edges.csv", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        for s, t, w in reader:
            ratings[(int(s), int(t))] = int(w)
    return ratings, groups


def friendship_graph(ratings, groups):
    """Undirected graph of friendships (positive ratings only)."""
    positive = {(s, t) for (s, t), w in ratings.items() if w > 0}
    G = nx.Graph()
    for s, t in positive:
        if not MUTUAL_ONLY or (t, s) in positive:
            G.add_edge(s, t)
    nx.set_node_attributes(G, {n: groups.get(n) for n in G}, "group")
    return G


def small_world_stats(G):
    """Clustering C and average shortest path L on the largest connected component."""
    H = G.subgraph(max(nx.connected_components(G), key=len)).copy()
    return H, nx.average_clustering(H), nx.average_shortest_path_length(H)


def random_comparison(n, m):
    """Average C and L of random graphs with the same numbers of vertices and edges."""
    rng = random.Random(SEED)
    Cs, Ls = [], []
    for _ in range(RANDOM_SAMPLES):
        R = nx.gnm_random_graph(n, m, seed=rng.randrange(10**9))
        R = R.subgraph(max(nx.connected_components(R), key=len))
        Cs.append(nx.average_clustering(R))
        Ls.append(nx.average_shortest_path_length(R))
    return sum(Cs) / len(Cs), sum(Ls) / len(Ls)


def node_colours(H):
    cmap = plt.get_cmap("tab20" if COLOUR_BY == "class" else "tab10")
    if COLOUR_BY == "community":
        # Louvain method: splits the network into groups with many links inside, few between
        comms = sorted(nx.community.louvain_communities(H, seed=SEED), key=len, reverse=True)
        which = {n: i for i, c in enumerate(comms) for n in c}
        print(f"Friendship groups found: {len(comms)} (sizes {[len(c) for c in comms]})")
        return [cmap(which[n] % 10) for n in H]
    labels = sorted({g for _, g in H.nodes(data="group") if g})
    colour = {g: cmap(i % 20) for i, g in enumerate(labels)}
    return [colour.get(g, (0.75, 0.75, 0.75, 1)) for _, g in H.nodes(data="group")]


def draw(H, out: Path):
    colours = node_colours(H)
    sizes = [12 + 6 * d for _, d in H.degree()]

    pos = nx.spring_layout(H, seed=SEED, iterations=300, k=0.08)
    fig, ax = plt.subplots(figsize=(8, 8))
    nx.draw_networkx_edges(H, pos, ax=ax, width=0.4, alpha=0.25, edge_color="#444444")
    nx.draw_networkx_nodes(H, pos, ax=ax, node_size=sizes, node_color=colours,
                           linewidths=0.4, edgecolors="white")
    ax.axis("off")
    ax.margins(0.02)
    fig.tight_layout()
    fig.savefig(out.with_suffix(".pdf"))            # for LaTeX
    fig.savefig(out.with_suffix(".png"), dpi=200)   # for previewing
    plt.close(fig)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/school1")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("school1")
    out.parent.mkdir(parents=True, exist_ok=True)

    ratings, groups = load(folder)
    G = friendship_graph(ratings, groups)
    H, C, L = small_world_stats(G)
    C_rand, L_rand = random_comparison(G.number_of_nodes(), G.number_of_edges())
    draw(H, out)

    print(f"Friendship rule: {'mutual positive ratings' if MUTUAL_ONLY else 'any positive rating'}")
    print(f"Students with a friendship: {G.number_of_nodes()}, friendships: {G.number_of_edges()}")
    print(f"Largest connected component: {H.number_of_nodes()} students")
    print(f"Clustering C = {C:.3f}   (random graph: {C_rand:.3f})")
    print(f"Average path length L = {L:.2f}   (random graph: {L_rand:.2f})")
    print(f"Diameter (longest shortest path) = {nx.diameter(H)}")
    print(f"Saved {out.with_suffix('.pdf')} and {out.with_suffix('.png')}")


if __name__ == "__main__":
    main()
