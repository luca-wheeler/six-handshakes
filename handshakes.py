"""How many handshakes apart are the people in your social network?

1. Make a text file with one friendship per line, the two names separated by a comma:

       Reader,Anna
       Reader,Charlie
       Anna,Dan
       Charlie,Emma
       Dan,Emma

2. Run one of these:

       python3 handshakes.py friends.csv                  # the whole network
       python3 handshakes.py friends.csv Reader Emma      # the shortest path between two people

Needs Python 3 and nothing else. Friendships are mutual.
Code written with Claude (Anthropic).
"""
import csv
import sys
from collections import deque
from math import log


def load(filename):
    """Read the file into a dictionary: each person -> the set of their friends."""
    friends = {}
    with open(filename, newline="", encoding="utf-8-sig") as f:
        for row in csv.reader(f):
            names = [name.strip() for name in row]
            if len(names) < 2 or not names[0] or not names[1] or names[0] == names[1]:
                continue                                   # skip blank or incomplete lines
            a, b = names[:2]
            friends.setdefault(a, set()).add(b)
            friends.setdefault(b, set()).add(a)
    return friends


def search(friends, start):
    """Breadth-first search: check everyone 1 handshake away, then 2, and so on.

    Returns the distance to each person, and who they were reached through."""
    distance, reached_from = {start: 0}, {start: None}
    queue = deque([start])
    while queue:
        person = queue.popleft()
        for friend in friends[person]:
            if friend not in distance:                     # first visit = shortest route
                distance[friend] = distance[person] + 1
                reached_from[friend] = person
                queue.append(friend)
    return distance, reached_from


def show_path(friends, start, end):
    """Print one shortest path between two people."""
    for name in (start, end):
        if name not in friends:
            sys.exit(f"{name} isn't in the file.")
    distance, reached_from = search(friends, start)
    if end not in distance:
        sys.exit(f"No chain of friends connects {start} and {end}.")
    path = [end]
    while path[-1] != start:
        path.append(reached_from[path[-1]])
    print(" - ".join(reversed(path)))
    print(f"Handshakes: {distance[end]}")


def show_network(friends):
    """Print the average and maximum distance, and the estimate ln N / ln k."""
    lengths, possible = [], len(friends) * (len(friends) - 1)
    for person in friends:
        distance, _ = search(friends, person)
        lengths += [d for d in distance.values() if d > 0]
    n = len(friends)
    k = sum(len(f) for f in friends.values()) / n          # mean number of friends
    print(f"People (N): {n}")
    print(f"Friendships: {sum(len(f) for f in friends.values()) // 2}")
    print(f"Mean number of friends (k): {k:.2f}")
    print(f"Average shortest path length: {sum(lengths) / len(lengths):.2f}")
    print(f"Maximum shortest path length: {max(lengths)}")
    print(f"Pairs within 6 handshakes: {100 * sum(d <= 6 for d in lengths) / possible:.1f}%")
    if k > 1:
        print(f"Estimate ln(N) / ln(k): {log(n) / log(k):.2f}")
    if len(lengths) < possible:
        print("Some people aren't connected at all. The average only counts pairs who are.")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 4):
        sys.exit(__doc__)
    network = load(sys.argv[1])
    if not network:
        sys.exit("No friendships found. Put one on each line, like: Anna,Charlie")
    if len(sys.argv) == 4:
        show_path(network, sys.argv[2], sys.argv[3])
    else:
        show_network(network)
