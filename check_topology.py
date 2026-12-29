"""Check the drawing as an undirected graph, without contacting any devices."""
import csv
from itertools import combinations
from pathlib import Path

with (Path(__file__).parent / "topology/links.csv").open() as source:
    links = [(row["node_a"], row["node_b"]) for row in csv.DictReader(source)]

nodes = {n for link in links for n in link}
leaves = sorted(n for n in nodes if n.startswith("LEAF-"))
spines = sorted(n for n in nodes if n.startswith("SPINE-"))
pairs = list(combinations(leaves, 2))
if (len(nodes), len(links), len(pairs), len(spines)) != (10, 15, 6, 2):
    raise ValueError("Unexpected inventory. Check links.csv against the diagram.")

def check(failed=None):
    neighbors = {n: set() for n in nodes}
    for a, b in links:
        if failed not in (a, b):
            neighbors[a].add(b)
            neighbors[b].add(a)
    active = set(spines) - {failed}
    for a, b in pairs:
        shared = neighbors[a] & neighbors[b] & set(spines)
        if shared != active:
            raise ValueError(f"{a} and {b} share {shared}, expected {active}")
    print(f"Spine removed: {failed or 'none'} | {len(pairs)} leaf pairs | "
          f"{len(active)} two-link path(s) per pair")

print(f"{len(nodes)} nodes | {len(links)} links")
check()
for spine in spines:
    check(spine)
