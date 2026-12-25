#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Measure how far an attacker can move through the declared conduits.

A zone is a node. Two kinds of step are modeled:
  direct    the attacker uses a conduit in the direction in which it is opened
  response  the attacker controls the server and attacks the client that connects to it
The number reported is the number of intermediate zones that must be compromised.
It counts steps. It does not measure how hard a step is.
"""
import csv, itertools, pathlib
from collections import deque
ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGS = {"C16", "C17", "C18", "C19"}
HIGH = {"C01", "C02", "C03", "C34", "C04", "C11", "C12", "C13", "C14"} | {f"C{n}" for n in range(27, 34)}  # update relay removed too
NETWORK = ("L3-O", "L2", "L1")   # existing OT network, often a single flat network on small sites
def load():
    with open(ROOT / "data" / "conduits.csv", newline="", encoding="utf-8") as f:
        return [(r["id"], r["initiator"], r["target"]) for r in csv.DictReader(f)]
def edges(conduits, response):
    e = {(a, b) for _, a, b in conduits}
    if response:
        # The optical diode and the passive sensor port have no return path.
        e |= {(b, a) for i, a, b in conduits if i not in {"C15", "C26", "C41"}}
    # EXT and L4 are where attackers start. Leaving a zone toward them is not a step forward:
    # a path that goes out and comes back is counted as an attack from EXT or L4.
    return {(a, b) for a, b in e if b not in {"EXT", "L4", "L5"}}
def distances(e, start):
    d, q = {start: 0}, deque([start])
    while q:
        n = q.popleft()
        for a, b in e:
            if a == n and b not in d:
                d[b] = d[n] + 1; q.append(b)
    return d
def between(e, a, targets=NETWORK):
    """Intermediate zones between a and the nearest target. By default, any level of the existing OT network."""
    d = distances(e, a)
    d = [d[t] for t in targets if t in d]
    return min(d) - 1 if d else None
def chokepoints(e, a, targets=NETWORK):
    nodes = {x for p in e for x in p} - {a} - set(targets)
    if between(e, a, targets) in (None, 0): return []
    return sorted(n for n in nodes if between({p for p in e if n not in p}, a, targets) is None)
def isolated_logs(conduits):
    """Send exchange-zone logs to a collector zone ZL that only L3-S reads from."""
    return [(i, a, "ZL") if i in LOGS else (i, a, b) for i, a, b in conduits] + [("CL", "L3-S", "ZL")]
def designs():
    c = load()
    c = [x for x in c if x[0] not in {"C40", "C43"}]        # closed by default
    std = [x for x in c if x[0] != "C15"]
    return {
        "A flat VPN": [("A1", "EXT", "L1"), ("A2", "L4", "L1")],
        "B single DMZ": [("B1", "EXT", "D"), ("B2", "L4", "D"), ("B3", "D", "L1"), ("B4", "L1", "D")],
        "C OTCG standard": std,
        "D OTCG standard, isolated logs": isolated_logs(std),
        "E OTCG high security": [x for x in c if x[0] not in HIGH],
        "F OTCG high security, isolated logs": isolated_logs([x for x in c if x[0] not in HIGH]),
    }
def main():
    show = lambda n: "none" if n is None else n
    for name, c in designs().items():
        for resp in (False, True):
            e = edges(c, resp)
            out = [f"{s}: OT network {show(between(e, s))} (via {','.join(chokepoints(e, s)) or '-'}), Level 1 {show(between(e, s, ('L1',)))}" for s in ("EXT", "L4")]
            print(f"{name:36} {'direct+response' if resp else 'direct':16} " + " | ".join(out))
if __name__ == "__main__":
    main()
