#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check that zones, conduits, requirements and tests agree with each other."""
import csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
def load(name):
    with open(ROOT / "data" / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
ENTERPRISE = {"EXT", "L5", "L4"}
EXISTING = {"L3-O", "L2", "L1", "L0", "SIS"}
OT = EXISTING | {"L3-S", "L3-D"}
def check(zones, conduits, reqs, tests, components, sizing=(), network=()):
    errors = []
    for label, rows in (("zone", zones), ("conduit", conduits), ("requirement", reqs), ("test", tests)):
        ids = [r["id"] for r in rows]
        errors += [f"duplicate {label} id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    known = {z["id"] for z in zones}
    for c in conduits:
        ends = {c["initiator"], c["target"]}
        errors += [f"{c['id']}: unknown zone {e}" for e in sorted(ends - known)]
        def bad(text):
            errors.append(f"{c['id']}: {text}")
        site = c["filtered_by"] == "Site"      # existing conduits, recorded but not controlled by the gateway
        # R-03: everything between the enterprise side and OT stops in the DMZ, except the one-way link.
        if ends & ENTERPRISE and ends & OT and c["filtered_by"] != "Physical":
            bad("direct path between the enterprise side and OT (R-03)")
        if "L5" in ends and ends != {"L5", "L4"}:
            bad("Level 5 only talks to Level 4")
        if ends == {"DMZ-R", "DMZ-D"}:
            bad("remote access and data exchange must not communicate")
        if c["initiator"] == "DMZ-F" and c["target"] not in {"L3-S", "DMZ-U"}:
            bad("the file gate may only send logs and fetch updates")
        if c["target"] == "DMZ-U" and c["initiator"] in ENTERPRISE | EXISTING:
            bad(f"{c['initiator']} must not use the update relay (R-34)")
        if c["initiator"].startswith("DMZ") and c["target"] in {"L1", "L0", "SIS"}:
            bad("a session must not end below Level 2 (R-37)")
        if "ADM" in ends and ends != {"ADM", "DMZ-U"}:
            bad("the administration network only reaches the update relay (R-40)")
        if "SIS" in ends or ("L0" in ends and not site):
            bad("no conduit to safety systems or field devices (R-37)")
    req = {r["id"]: r for r in reqs}
    covered = set()
    for t in tests:
        for i in (x.strip() for x in t["requirements"].split(",")):
            if i not in req:
                errors.append(f"{t['id']}: unknown requirement {i}")
                continue
            covered.add(i)
            if t["release"] < req[i]["release"]:
                errors.append(f"{t['id']}: planned before {i}")
    errors += [f"{i}: no test" for i in sorted(set(req) - covered)]
    errors += [f"{m['id']}: unknown zone {m['zone']}" for m in sizing if m["zone"] not in known | {"-", "Isolated"}]
    # R-39: one VLAN and one subnet per zone, and the machines of the plan are the machines that are sized
    for k in ("vlan", "zone", "example_subnet"):
        seen = [n[k] for n in network if n[k] != "None"]
        errors += [f"network: {k} {v} used twice" for v in sorted({v for v in seen if seen.count(v) > 1})]
    planned = {n["zone"] for n in network}
    errors += [f"{m['id']}: zone {m['zone']} has no VLAN" for m in sizing if network and m["zone"] not in planned | {"Isolated"}]
    modules = {c["module"] for c in components} | {"Architecture"}
    errors += [f"{r['id']}: unknown module {r['module']}" for r in reqs if r["module"] not in modules]
    return errors
def main():
    data = [load(n) for n in ("zones", "conduits", "requirements", "tests", "components", "sizing", "network")]
    errors = check(*data)
    for e in errors:
        print("ERROR", e)
    print("{} zones, {} conduits, {} requirements, {} tests, {} components, {} machines, {} networks: {}".format(
        *map(len, data), "FAILED" if errors else "consistent"))
    return bool(errors)
if __name__ == "__main__":
    sys.exit(main())
