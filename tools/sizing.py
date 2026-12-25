#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Add up data/sizing.csv and choose a host.

  python3 tools/sizing.py                     totals for the standard cases
  python3 tools/sizing.py --recording 40 500 3
        disk needed for 40 hours per month at 500 MB per hour, kept 3 months
"""
import csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
HOST_RAM = 4            # GB kept for the hypervisor
MAX_FILL = 0.92         # share of the host memory that may be allocated
RATIO = 2               # virtual CPUs per physical core
CLASSES = (32, 64, 96, 128, 256)
CASES = {
    "First release (v0.1)": ["v0.1"],
    "Small site, complete (v0.2)": ["v0.1", "v0.2"],
    "Small site with data to IT": ["v0.1", "v0.2", "IT data option"],
    "Medium site, second host": ["Medium site"],
}
def load(name="sizing"):
    with open(ROOT / "data" / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
def total(rows, groups):
    s = [r for r in rows if r["group"] in groups]
    n = lambda k, st=None: sum(int(r[k]) for r in s if st in (None, r["store"]))
    ram = n("ram_gb")
    return {"machines": len(s), "vcpu": n("vcpu"), "ram": ram, "main": n("disk_gb", "main"), "backup": n("disk_gb", "backup"),
            "cores": -(-n("vcpu") // RATIO), "host_ram": next(c for c in CLASSES if ram + HOST_RAM <= c * MAX_FILL)}
def markdown():
    rows = load()
    out = ["| Case | VMs | vCPU | VM memory | Main disk | Backup disk | Host: cores | Host: memory |", "|" + "---|" * 8]
    for name, g in CASES.items():
        t = total(rows, g)
        out.append(f"| {name} | {t['machines']} | {t['vcpu']} | {t['ram']} GB | {t['main']:,} GB | {t['backup'] and format(t['backup'], ',') + ' GB' or '-'} | {t['cores']} | {t['host_ram']} GB |")
    return "\n".join(out)
def budget():
    rows = load("budget")
    lo, hi = (sum(int(r[k]) for r in rows) for k in ("low_usd", "high_usd"))
    out = ["| Item | Low | High | Basis |", "|---|---|---|---|"]
    out += [f"| {r['item']} | ${int(r['low_usd']):,} | ${int(r['high_usd']):,} | {r['basis']} |" for r in rows]
    return "\n".join(out + [f"| **Total** | **${lo:,}** | **${hi:,}** | Before tax, labor and support |"])
if __name__ == "__main__":
    if "--recording" in sys.argv:
        h, mb, months = map(float, sys.argv[sys.argv.index("--recording") + 1:][:3])
        print(f"{h * mb * months / 1000:.0f} GB")
    else:
        print(markdown()); print(); print(budget())
