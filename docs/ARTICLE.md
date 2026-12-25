# OT Cyber Gateway: An Open Zone-and-Conduit Design for Small Critical Infrastructure Operators and Its Reachability Analysis

Adam Lanouar

**[Affiliation or Independent Researcher]**, **[City, Country]**, **[email]**, ORCID **[ORCID]**, **[Month Year]**

## Abstract

Small operators of critical services often connect their industrial networks to vendors and to enterprise IT through shared VPN accounts, unmanaged remote desktop tools and USB media. Guidance describes the target state, but few openly available designs can be built and tested by a small team. This paper presents OT Cyber Gateway (OTCG), an open design placed in front of an existing industrial network. It uses open-source software only and defines 16 zones placed on the Purdue levels, 43 conduits and 40 requirements, each linked to at least one test. A complete small site is sized for one 64 GB host and two physical firewall boxes, for an estimated \$3070 to \$4600 of hardware. We model the design as a directed graph and count the intermediate zones an attacker must compromise to reach the existing OT network, for two attacker models. Compared with a single demilitarized zone, the standard profile raises the count from one to three for an attacker in enterprise IT who only opens connections, and to two for an attacker who can also exploit clients. For remote maintenance, the count stays at one: the benefit there comes from access controls, not from topology. The analysis also shows that log collection is the only route from IT to the OT network that follows the direction of declared connections. Moving log collection to an isolated zone removes that route. The study is analytical: nothing has been deployed in production, and part of the sizing is estimated. Data files and analysis scripts are provided for independent checking.

**Keywords:** attack path analysis, critical infrastructure, IEC 62443, industrial control systems, network segmentation, operational technology, secure remote access

## 1. Introduction

Operational technology (OT) networks run pumps, substations, building systems and production lines. Many small operators have neither a security team nor the budget to redesign these networks, yet they need remote maintenance, file exchange and production data.

Recent events show the cost of weak connections. In July 2026, the U.S. Cybersecurity and Infrastructure Security Agency (CISA) reported attackers who locked operators out of water-sector controllers and disconnected them, which led to boil water notices and sustained manual operation [1]. In another case, commercial AI models helped an intruder in a Mexican water utility identify an industrial gateway. The attempt to enter OT failed, and the investigators found no novel industrial capability [2]. Known weaknesses are therefore sufficient, and finding them is becoming easier.

Joint government guidance now covers zero trust for OT [3] and secure OT connectivity [4]. The Purdue model describes the functional levels of an industrial site [5], and ISA/IEC 62443 provides the concepts of zones, conduits and security levels [6, 7]. A gap remains between these documents and a design that a small team can build, test and criticize.

This paper makes four contributions:

1. an open gateway design that adds zones in front of an existing network without changing controller addresses or installing software on controllers;
2. a sizing and an indicative budget for a small site, with a calculator that others can rerun;
3. a machine-readable specification in which every requirement is linked to a test, with an automated consistency check;
4. a reachability analysis that compares the design with two simpler ones and exposes a weakness in our own design.

## 2. Related work

*Architecture.* Zanasi *et al.* argue that the traditional industrial demilitarized zone (DMZ) no longer fits converged networks and combine an access proxy with a next-generation firewall. Their prototype blocked attempts based on stolen credentials and on a compromised IT machine [8]. OTCG keeps intermediate zones but separates them by function, so that remote access, files, live data and history do not share one DMZ.

*Risk and attack paths.* Brancati *et al.* follow the detailed risk assessment steps of ISA/IEC 62443-3-2 and use attack path analysis to choose countermeasures for each asset [9]. Our analysis is simpler. It works at zone level, before assets are known, and serves to compare designs rather than to assess a site.

*Building blocks.* Pöhler *et al.* present an open-source OT asset inventory [10]. Story and den Besten build data diodes from commodity hardware and identify the causes of packet loss [11]. Hahn *et al.* show that only about 28% of the observables they extracted from industrial incidents were fully supported by the STIX format [12]. This result supports our choice to treat threat indicators as a perimeter aid and to rely on behavior inside OT.

## 3. Requirements and threat model

### 3.1 Design goals

The design follows five rules: (i) a gateway failure must not stop local control; (ii) no exchange crosses between Level 4 and Level 3 without stopping in the demilitarized zone (DMZ); (iii) OT opens connections where the use case allows it; (iv) access is named, limited in time and recorded; (v) IT applications can only read OT data.

### 3.2 Attacker

We consider an attacker who controls the external network (EXT) or the enterprise network (L4) and wants to reach the existing OT network, at Level 3, 2 or 1. The attacker may hold valid vendor credentials. Physical attacks, supply chain compromise of the gateway components and malicious insiders with approval rights are out of scope.

## 4. Infrastructure and sizing

Cost decides whether a small operator can apply a design, so sizing comes before architecture. A small site uses two small physical boxes for the firewalls and one host with the Proxmox VE hypervisor for all other functions. All software is open source.

**Table 1.** Virtual machines for a small site

| Release | Machine | vCPU | RAM (GB) | Disk (GB) | Basis |
|---|---|---:|---:|---:|---|
| v0.1 | Update relay | 2 | 4 | 40 | Vendor documentation [13] |
| v0.1 | Bastion | 2 | 4 | 200 | Estimate |
| v0.1 | Administration | 2 | 4 | 80 | Estimate |
| v0.2 | File gate | 2 | 6 | 100 | Vendor documentation [14] |
| v0.2 | Inventory and repository | 4 | 8 | 200 | Estimate |
| v0.2 | Disk images | 2 | 2 | 1000 | Estimate, separate backup disk |
| v0.2 | Vulnerability management | 4 | 8 | 100 | Vendor documentation [15] |
| v0.2 | Log collector | 1 | 2 | 50 | Estimate |
| Option | MQTT cache | 1 | 2 | 20 | Estimate |
| Option | OT broker and control relay | 2 | 2 | 20 | Estimate |
| Option | Historian | 2 | 4 | 200 | Estimate |
| **Total** | **11 machines** | **24** | **46** | **2010** | |

### 4.1 Physical and virtual network

Figure 1 shows the network of a small site. Each zone has one VLAN and one subnet. The host has two VLAN-aware bridges on two separate network ports: one for the DMZ and one for the Level 3 services of the gateway. Each virtual machine has one network card, and its VLAN tag is set on the host [16]. The host has no address on these bridges and does not route. Traffic between a DMZ machine and an OT service machine therefore leaves the host and crosses both physical firewalls.

![Figure 1. Physical and virtual network](../figures/network-gray.svg)

**Figure 1.** Physical and virtual network of a small site. Numbers are firewall ports.

A third port connects the host to an administration network, together with the management ports of both firewalls and one dedicated station. This network has its own switch with port isolation and no permanent route to the other zones.

The existing OT machines keep their addresses and need no new route. The back firewall uses one free address on their network and translates the sessions that enter. OT equipment therefore sees a single source address, and the identity of the person is found in the records of the bastion.

### 4.2 Host size

Table 1 lists the virtual machines. With 4 GB for the hypervisor, no memory overcommitment and at most two virtual CPUs per core, the full set needs 12 cores, 50 GB of memory and 1010 GB of main storage. It fits a 16-core host with 64 GB and four 960 GB drives in RAID 10. The first release needs 12 GB for its machines and fits a 32 GB host. OT network monitoring is left to medium sites, because Malcolm alone asks for 24 GB at minimum [17].

### 4.3 Indicative cost

Hardware for a small site is estimated at \$3070 to \$4600 before tax and labor. The host is the main item: one U.S. reseller listed refurbished 64 GB servers near \$1750 on October 30, 2026, and a new entry-level server with 32 GB at \$4948 [18]. About \$600 to \$1550 of the total consists of allowances set by the author for a switch, disks, battery backup and a USB kiosk. These figures are one price sample in a volatile memory market, not a cost study. The stable update repository of Proxmox VE also needs a yearly subscription for each processor socket, which is not included [19].

### 4.4 Automated deployment

A deployment tool based on Ansible is specified but not yet developed. An operator describes the site in one file, reviews a preview, and the tool then builds the machines, derives both firewall rule sets from the conduit list and runs the tests. Releases are signed and downloaded from GitHub on a preparation computer. The site does not depend on GitHub in operation, and the tool never configures process equipment. One gap is known: the Ansible collection for the front firewall marks its certificate modules as unstable [20], so certificates are first created by hand.

## 5. Architecture

### 5.1 Zones

Figure 2 shows the zones on the Purdue levels. Two physical firewalls based on different technologies (OPNsense at the front, Linux nftables at the back) enclose a DMZ at Level 3.5. The DMZ has five segments: jump server (DMZ-R), file gate (DMZ-F), data exchange (DMZ-D), historian mirror (DMZ-H) and update relay (DMZ-U). At Level 3, the gateway adds OT security services (L3-S) and OT data services (L3-D) beside the existing operations zone (L3-O). SCADA and HMI (L2), controllers (L1) and field devices (L0) stay in place. The rules of the back firewall are changed only from the administration network (ADM).

Levels describe functions and are not security zones by themselves. Level 3 and the DMZ are therefore divided by risk, and safety instrumented systems are kept apart, without any conduit. On many small sites, Levels 1 to 3 share one flat network. The gateway protects the entrance of that network and does not divide it.

![Figure 2. OTCG zones](../figures/architecture-gray.svg)

**Figure 2.** OTCG zones. Arrows show the main direction in which connections are opened. Logging, administration and polling flows are omitted from the figure and included in the analysis.

### 5.2 Conduits

A conduit is a tuple (initiator, target, protocol, firewall, control). Any flow that reaches a gateway firewall and is not listed is denied and logged. Level 5 communicates only with Level 4, and remote sessions end at Level 3 or 2, never on a controller. Table 2 gives the conduits that carry the main exchanges. The full list of 43 is in the data files [21].

**Table 2.** Main conduits

| ID | Direction | Purpose | Main control |
|---|---|---|---|
| C01 | EXT → DMZ-R | VPN tunnel | Personal certificate |
| C03, C34 | DMZ-R → L3-O, L2 | Session to one machine | Approval, recording |
| C06 | L4 → DMZ-F | File submission | Upload only, quarantine |
| C07 | L3-S → DMZ-F | Pull of released files | Signature and hash |
| C09 | L2 → L3-D | Measurements | Publish only |
| C11 | L3-D → DMZ-D | Validated copy | Schema check, signature |
| C12 | L4 → DMZ-D | IT subscription | One certificate per application |
| C14 | L4 → DMZ-H | History query | Read-only API |
| C15 | L3-D → L4 | File export | Optical diode, no return path |
| C16–C19 | DMZ-R, D, F, H → L3-S | Security logs | Write only, mutual TLS |
| C27 | DMZ-U → EXT | Updates, time | Domain allow list |
| C28–C33 | Gateway servers → DMZ-U | Updates, time | Named servers only |
| C40 | L3-D → L1 | Direct reading of controllers | Closed by default |

### 5.3 Remote access

A maintainer opens an IPsec tunnel with a personal certificate and then signs in to a browser-based bastion with a named account and a one-time code. An operator approves the session, which reaches one assigned machine at Level 3 or 2, is recorded and can be cut by the site. Medium sites replace the one-time code with a security key. These functions correspond to the intermediate system, encryption, multi-factor authentication and vendor session controls of NERC CIP-005-7 [22].

The selected bastion, Warpgate [23], remains subject to bench tests, because its RDP and VNC support dates from 2026. In the version examined, a session continues if its recording fails to start. A portal, to be developed, therefore raises an alert, and a test covers this case.

### 5.4 File transfer

USB storage is blocked on OT stations and replaced by a kiosk in DMZ-F, in line with recommendations on portable media [24]. Documents are rebuilt in a safe format. Firmware and controller projects are never altered: their hash or signature is checked and two people approve their release. OT pulls released files. The file gate opens connections only to send logs and to fetch updates.

### 5.5 Updates

Gateway servers reach the Internet only through an update relay with a domain allow list, and every package is verified before use. Threat indicators use the same relay. Agents report known vulnerabilities on these servers. Controllers, HMI and SCADA never use the relay and are never scanned: their updates enter through the file gate.

### 5.6 OT data

The main broker is never exposed to IT. A control relay reads each measurement, checks it against a declared schema and range, removes internal names, signs it and publishes it to a cache broker. Subscribers verify the signature, so a modified cache is detected. Two simpler options were rejected. A direct link between an OT broker and an IT broker creates an OT-to-IT conduit. A cache fed by a plain broker bridge hides the main broker but validates nothing, and transport encryption ends at each broker.

### 5.7 Profiles

The *standard* profile uses all conduits except C15 and C40. The *high-security* profile also closes C01–C04, C11–C14 and C27–C34, exports files through the optical diode (C15), and allows remote access only through a temporary physical connection.

### 5.8 Cryptography

NIST will deprecate RSA and elliptic-curve algorithms after 2030 and disallow them in its standards after 2035 [25]. External tunnels therefore use a hybrid key exchange that includes ML-KEM where both ends support it. The VPN client built into Windows does not, so it uses a classical profile with an end date. Real-time protection messages in substations are excluded: an ML-DSA-65 signature of 3309 bytes does not fit in a standard 1500-byte Ethernet payload.

## 6. Specification and traceability

Zones, conduits, requirements, tests, machine sizes and prices are stored as CSV files. A script checks that identifiers are unique, that every conduit joins known zones, that no conduit joins the enterprise side to Level 3 or below except the diode, that no gateway conduit gives a session to a controller or reaches a safety system, and that every requirement has a test. Table 3 summarizes the specification.

**Table 3.** Specification summary

| | v0.1 | v0.2 | v0.3 | Total |
|---|---:|---:|---:|---:|
| Requirements | 22 | 13 | 5 | 40 |
| Tests | 20 | 11 | 5 | 36 |

The mapping refers to 30 distinct system requirements of ISA/IEC 62443-3-3, across its seven foundational requirements, and 32 of the 40 requirements have a NERC CIP reference. It is the author’s informative reading and has not been validated by an assessor. The tests are defined but, at the time of writing, not yet executed on a complete gateway.

## 7. Reachability analysis

### 7.1 Model

Let *G* = (*V*, *E*) be a directed graph in which *V* is the set of zones. A *direct* edge (*a*, *b*) exists if a conduit is opened from *a* to *b*. A *response* edge (*b*, *a*) represents an attacker who controls the server *b* and attacks the client *a* that connects to it. Conduits without a return path (the diode and the passive sensor ports) produce no response edge. EXT, L4 and L5 are on the attacker's side and are not counted as intermediate zones, so a path that leaves through the Internet and returns is analyzed as an attack from EXT.

We define *k*(*s*, *t*) as the minimum number of intermediate zones between *s* and *t*, that is, the shortest path length minus one. The main target is the existing OT network, that is, the first zone reached among L3-O, L2 and L1. This is the cautious choice when these levels share one network. Two attacker models are used:

- *M1*: direct edges only;
- *M2*: direct and response edges.

### 7.2 Compared designs

- **A:** a VPN and an IT link that both end in the OT network;
- **B:** a single DMZ reached from EXT and L4, with flows to and from the OT network;
- **C:** OTCG, standard profile;
- **D:** design C with logs sent to an isolated collector zone, which L3-S reads and which opens no connection;
- **E:** OTCG, high-security profile;
- **F:** design E with the isolated log collector.

Designs A and B are reference models defined for this comparison. They are not measurements of real sites.

### 7.3 Results

**Table 4.** Minimum number of intermediate zones to compromise before reaching the existing OT network

| Design | From EXT, M1 | From EXT, M2 | From L4, M1 | From L4, M2 |
|---|---:|---:|---:|---:|
| A: flat VPN | 0 | 0 | 0 | 0 |
| B: single DMZ | 1 | 1 | 1 | 1 |
| C: OTCG standard | 1 | 1 | 3 | 2 |
| D: C with isolated logs | 1 | 1 | none | 2 |
| E: OTCG high security | none | none | 3 | 2 |
| F: E with isolated logs | none | none | none | 2 |

"none": no path exists in the model.

Table 4 leads to five observations.

*1) Remote access gains nothing from topology.* From EXT, designs B and C both give *k* = 1, because the bastion must reach a machine of the OT network. The added protection comes from the approval, the per-session rule, the second factor and the recording, which this model does not measure. The model finds no permanent path from EXT only when both remote access and the update relay are removed (design E). Temporary maintenance connections are not modeled.

*2) Separation by function helps against an attacker in IT.* The count *k* rises from one to three under M1 and to two under M2. Under M2, no single intermediate zone lies on every path in design C, so hardening one zone is not enough.

*3) Log collection is an attack path.* Under M1, every path from L4 in design C uses a log conduit (C17, C18 or C19) into L3-S. The log server is a listening service that accepts data from exposed zones, inside a zone that also holds administration. Moving log reception to an isolated zone removes all M1 paths from IT.

*4) Pulled content remains a path.* Under M2, two-zone paths remain in every OTCG variant, for instance L4 → DMZ-F → L3-S → L3-O, where OT retrieves a malicious file. In the standard profile, the update relay adds paths of the same kind from EXT. Network design cannot remove this risk as long as content enters OT. It depends on the hash check, the two-person release and the robustness of the clients.

*5) Dividing Levels 1 to 3 adds a step, and direct reading of controllers can remove it.* If the site separates these levels, an attacker needs one more zone to reach a controller in design C: two from EXT, and four under M1 or three under M2 from L4. Opening C40 brings the counts from L4 back to three and two. This conduit should stay closed when a SCADA server can provide the data.

## 8. Discussion

### 8.1 Consequences for the design

Observation 3 concerns our own version 0.1. An isolated log collector is a low-cost correction and is proposed for the next version. On a small site, where the DMZ and the OT services share one host, the count *k* assumes that virtualization isolates them. If the hypervisor is compromised, these zones fall together, and only the back firewall remains before the existing OT network. Its separate box and administration port limit this risk but do not remove it.

### 8.2 Threats to validity

- *k* counts steps, not effort. Two steps through weak services can be easier than one through a hardened bastion.
- The administration network has no permanent conduit, so it is on no path of the model. An attacker who controls it controls the host and both firewalls.
- The model assumes that firewalls enforce the declared conduits without error, and does not treat the firewalls as nodes.
- Designs A and B were chosen by the author. Real sites may be better or worse.
- The author designed the system being evaluated.
- Sizing is partly estimated. The disk space taken by recordings and the load of the combined tools have not been measured.
- Prices come from few sources and exclude labor, which may exceed the cost of hardware.
- No implementation, performance or usability result is reported.

### 8.3 Applicability

The controls are independent of the sector. Electric utilities, water systems, hospital facilities and small manufacturers differ by their references and default settings. Using the gateway does not make a site compliant. In a regulated power site, the gateway may itself come within the scope of the audit.

## 9. Conclusion and future work

OTCG is an open zone-and-conduit design for operators that must connect an existing industrial network with limited means. Its complete small-site version is sized for one 64 GB host and two firewall boxes. A simple graph model shows that it lengthens the paths available from enterprise IT, that it does not shorten or lengthen the remote maintenance path, and that log collection deserves the same attention as remote access. Publishing the specification as data made this weakness visible and lets others repeat or dispute the result.

Future work covers the deployment tool, the isolated log collector, a test bench with simulated controllers, measurement of the sizing, execution of the 36 tests, a model weighted by the difficulty of each step, and measured pilots in which an installer works without the author. Independent criticism is invited before implementation.

## Data availability

The framework, data files and scripts are published under open licenses [21]. Table 1 and Table 4 are reproduced by `tools/sizing.py` and `tools/reachability.py`. Repository: **[GitHub URL]**.

## Acknowledgment

**[To be confirmed by the author:]** The author used Claude (Anthropic) to draft the text of all sections, the figure, the sizing and the analysis scripts, from design decisions made by the author. The author reviewed and edited the content and takes full responsibility for it.

## References

1. Cybersecurity and Infrastructure Security Agency. CISA urges water and wastewater systems sector to protect OT against activity targeting PLCs. Alert, July 2026. <https://www.cisa.gov/news-events/alerts/2026/07/30/cisa-urges-water-and-wastewater-systems-sector-protect-ot-against-activity-targeting-plcs>.
2. Dragos, Inc. AI in the breach: How an adversary leveraged AI to target a water utility’s OT, May 2026. <https://www.dragos.com/blog/ai-assisted-ics-attack-water-utility>.
3. Cybersecurity and Infrastructure Security Agency and others. Adapting zero trust principles to operational technology. Technical report, CISA, April 2026. <https://www.ic3.gov/CSA/2026/260429.pdf>.
4. National Cyber Security Centre and others. Secure connectivity principles for operational technology, January 2026. <https://www.ncsc.gov.uk/collection/operational-technology/secure-connectivity>.
5. T. J. Williams. The Purdue enterprise reference architecture. *Computers in Industry*, 24(2–3):141–158, 1994. doi: 10.1016/0166-3615(94)90017-5.
6. International Society of Automation. Security for industrial automation and control systems, part 3-2: Security risk assessment for system design. ANSI/ISA-62443-3-2, 2020.
7. International Society of Automation. Security for industrial automation and control systems, part 3-3: System security requirements and security levels. ANSI/ISA-62443-3-3 (99.03.03), 2013.
8. C. Zanasi, F. Magnanini, S. Russo, and M. Colajanni. A zero trust approach for the cybersecurity of industrial control systems. In *Proc. IEEE Int. Symp. Network Computing and Applications (NCA)*, 2022. doi: 10.1109/NCA57778.2022.10013559.
9. F. Brancati, D. Mongelli, F. Mariotti, and P. Lollini. A cybersecurity risk assessment methodology for industrial automation control systems. *Int. J. Inf. Secur.*, 24, 2025. Art. no. 76, doi: 10.1007/s10207-025-00990-9.
10. L. Pöhler, M. Schuba, T. Höner, S. Hack, and G. Neugebauer. An open-source approach to OT asset management in industrial environments. In *Proc. 10th Int. Conf. Information Systems Security and Privacy (ICISSP)*, pages 128–136, 2024. doi: 10.5220/0012362200003648.
11. P. Story and G.-J. den Besten. Implementing data diodes using commodity hardware and open source software. arXiv:2609.35256, 2026.
12. A. Hahn, R. Krief, D. Rebori-Carretero, R. Puzis, A. Elyashar, and N. Urlaub. An evidence-driven analysis of threat information sharing challenges for industrial control systems and future directions. arXiv:2512.18714, 2026.
13. OPNsense. Hardware sizing and setup. <https://docs.opnsense.org/manual/hardware.html>. Accessed: Dec. 25, 2026.
14. Cisco Talos. ClamAV documentation: Recommended system requirements. <https://docs.clamav.net>. Accessed: Dec. 25, 2026.
15. Wazuh. Quickstart. <https://documentation.wazuh.com/current/quickstart.html>. Accessed: Dec. 25, 2026.
16. Proxmox. Network configuration. <https://pve.proxmox.com/wiki/Network_Configuration>. Accessed: Dec. 25, 2026.
17. Cybersecurity and Infrastructure Security Agency. Malcolm: Recommended system requirements. <https://cisagov.github.io/Malcolm/docs/system-requirements.html>. Accessed: Dec. 25, 2026.
18. PCSP. Small business server 2026: What to buy and what it costs, 2026. Reseller prices of Oct. 30, 2026. <https://pcserverandparts.com/news/small-business-server-2026/>.
19. Proxmox. Proxmox VE subscription pricing. <https://proxmox.com/en/products/proxmox-virtual-environment/pricing>. Accessed: Dec. 25, 2026.
20. O-X-L. Ansible collection for OPNsense. <https://github.com/O-X-L/ansible-opnsense>. Accessed: Dec. 25, 2026.
21. A. Lanouar. OT cyber gateway: An open security gateway design for existing industrial networks, version 0.1.0, 2026. Zenodo. **[DOI to be added after publication]**.
22. North American Electric Reliability Corporation. Cyber security – electronic security perimeter(s). Reliability Standard CIP-005-7.
23. Warpgate contributors. Warpgate: Bastion host. <https://github.com/warp-tech/warpgate>. Accessed: Dec. 25, 2026.
24. M. Powell, F. Philip, and S. Saravia. Reducing the cybersecurity risks of portable storage media in OT environments. Technical Report SP 1334, NIST, September 2025. doi: 10.6028/NIST.SP.1334.
25. National Institute of Standards and Technology. Transition to post-quantum cryptography standards. Technical Report IR 8547, NIST, October 2026. doi: 10.6028/NIST.IR.8547.
