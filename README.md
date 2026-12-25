# OT Cyber Gateway (OTCG)

An open security gateway design for existing industrial networks. It controls remote maintenance, file transfer, OT-to-IT data exchange and backups, without changing controller addresses or installing software on controllers.

> **Status: v0.1.0, design for expert review.** No production deployment, no third-party test, no certification. The gateway software is not in this version. **Critical reviews are welcome.**

![Zones and firewalls](figures/architecture.svg)

## Start here

| You want to | Go to |
|---|---|
| Read the framework | [docs/FRAMEWORK.md](docs/FRAMEWORK.md) or the [Word copy](docs/OTCG-Framework.docx) |
| Read the scientific article | [docs/ARTICLE.md](docs/ARTICLE.md) or the [Word copy](docs/OTCG-Article.docx) |
| Review one module in about an hour | [review/REVIEW_GUIDE.md](review/REVIEW_GUIDE.md) |
| Reuse the zones, conduits, requirements and tests | [data/](data) (CSV) |
| Contribute | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Small budget first

A small site needs one refurbished host server and two small firewall boxes: about **$3,100 to $4,600** of hardware, before labor. See [section 2 of the framework](docs/FRAMEWORK.md#2-infrastructure-and-sizing) for the virtual machines, the calculation and the price sources.

| | VMs | Host memory |
|---|---|---|
| First release | 3 | 32 GB |
| Small site, complete | 8 | 64 GB |
| Small site with data to IT | 11 | 64 GB |

![Physical and virtual network](figures/network.svg)

The host runs Proxmox VE. Each zone has its own VLAN, and only the two physical firewalls route between them.

## Deployment from GitHub (planned)

The OTCG Deployer will install the gateway from a signed release: one site file, a preview, then the build and the tests. It is **not in this version**.

## Zones on the Purdue levels

The design uses the levels that OT teams know: enterprise at Levels 5 and 4, a DMZ in five segments at Level 3.5, and operations, supervision, control and process at Levels 3 to 0. Remote sessions never reach a controller, and safety systems have no conduit.

## What it covers

- **Remote access:** IPsec VPN, second factor, approval, recorded bastion, vendor cut-off
- **File gate:** USB kiosk, scanning, two-person release for controller files
- **OT data:** main MQTT broker kept hidden, control relay, read-only cache, historian
- **Updates:** allow-listed update relay, vulnerability agents on gateway servers
- **Identity and PKI:** simple accounts on small sites; security keys, offline root and OT directory on medium sites
- **Backup:** inventory, manual deposit, versioning, reminders
- **Detection:** passive monitoring, behavior alerts, expiring threat indicators
- **Evidence:** each requirement is linked to a test

## Who it is for

Small and mid-size operators of critical sites, the integrators and service providers who support them, and the small factories that larger industries depend on.

## Repository

```text
docs/      framework and article in Markdown, with Word copies
data/      zones, conduits, requirements, tests, components, sizing, budget, network plan, sectors
figures/   diagrams and the script that draws them
review/    guide for expert reviewers
tools/     consistency check, sizing, reachability analysis and document build
```

## Check and build

```bash
python3 tools/check.py          # zones, conduits, requirements and tests agree
python3 -m unittest discover -s tools
python3 tools/sizing.py         # virtual machines, host size and budget
python3 tools/reachability.py   # attack path length, compared with simpler designs
python3 tools/build.py          # regenerate docs/FRAMEWORK.md
python3 tools/build.py --docx   # also the Word copies (needs pandoc, rsvg-convert and python-docx)
```

## Safety

Never install or test this design on a live industrial site without written authorization, a maintenance window and a rollback plan.

## License

Text and figures: [CC BY 4.0](LICENSE-docs.md). Code and data files: [Apache License 2.0](LICENSE). The standards cited are referenced by number only. Product names belong to their owners, and no endorsement is implied.

© 2026 Adam LANOUAR. To cite this work, see [CITATION.cff](CITATION.cff).
