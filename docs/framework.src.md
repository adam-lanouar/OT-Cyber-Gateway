## 1. Summary

OT Cyber Gateway (OTCG) is an open design for a security gateway placed in front of an existing industrial network. It controls remote maintenance, file transfer, data exchange with IT and backups, without changing controller addresses or installing software on controllers.

It is written for small and mid-size operators of critical sites: municipal and cooperative utilities, water systems, hospital facilities, and the small factories that larger industries depend on.

**Status of this version.** Version 0.1 is a design for expert review. It has not been deployed on a production site, tested by a third party or certified. The author's field experience informs it, but does not replace those steps.

| Question | Answer |
|---|---|
| What is new here? | Not the individual tools, which already exist. The contribution is a defined set of zones and conduits, a test for each requirement, a sizing for a small budget, seven small components that connect the tools, and evidence produced by default. |
| What does it replace? | Unmanaged remote desktop tools, shared VPN accounts, uncontrolled USB keys and direct IT-to-OT data links. |
| What does it leave alone? | Controllers, safety systems and local control loops. |

## 2. Infrastructure and sizing

This section comes first because a small operator asks two questions before any other: which machines are needed, and what do they cost? The zones follow the Purdue levels and are defined in section 5.1.

### 2.1 Two firewall boxes and one host

A small site needs **two small physical boxes** for the firewalls and **one host server** for all other functions, as virtual machines.

| Choice | Reason |
|---|---|
| One host with Proxmox VE, managed in its web interface | One machine to buy, patch and replace |
| Front firewall on its own box | The host is not connected directly to the Internet |
| Back firewall on its own box | A compromised host still faces a filter before the existing OT network |
| Five ports on the front box, four on the back box | Each network has its own cable. With two or three ports, one switch setting error can join two zones |
| Three network ports on the host | DMZ, OT services and administration stay on separate cables |
| Open source software only | No license fee. Labor and support still cost money |
| Modules added release by release | The first release uses 3 virtual machines, not 11 |

Both firewalls may run as virtual machines on a **test bench only**. If a site can afford one box, it should be the back firewall, because the consequences are more serious on that side.

### 2.2 Network design

![Figure 1. Physical and virtual network of a small site](../figures/network.svg)

**One zone, one VLAN, one subnet.** The addresses below are examples. Change them if they overlap with a network of the site.

{{network}}

**Cabling.** Most links go directly from one device to another, so a setting error on a switch cannot join two zones.

{{ports}}

Rules for the virtual network:

1. The host has two VLAN-aware bridges: vmbr1 for the DMZ and vmbr2 for Level 3. Each virtual machine has one network card, with the VLAN tag set in Proxmox and not in the guest [24].
2. The host has no address on these two bridges and does not route or translate addresses. Only the two firewalls do.
3. The front firewall is the gateway of the DMZ. The back firewall is the gateway of the gateway's own Level 3 zones.
4. Each trunk accepts only the VLANs of the table. The untagged VLAN is not used.
5. Several machines share VLAN 310. The Proxmox firewall limits the exchanges between them. It is a second layer and does not replace the physical firewalls.
6. The administration network has its own switch, with port isolation: each device can talk to the administration station, but not to the other devices. This matters because the front firewall is exposed and also has a port on that network.

**Existing OT network.** The machines of Levels 0 to 3 keep their addresses and need no new route. The back firewall takes **one free address** on that network. Sessions that enter are translated to this address, and machines that send files or data to the gateway use it as their destination. One consequence must be known: OT equipment sees all sessions coming from this single address, so the name of the person is found in the bastion records.

### 2.3 Why Proxmox VE

| | Proxmox VE | KVM with Cockpit |
|---|---|---|
| VLANs and bridges | In the web interface, for the host and each machine | Possible, more manual work |
| Snapshots and scheduled backup of machines | Built in | Partly manual |
| Firewall per machine | Built in | Separate configuration |
| Automation | Ansible modules for machines and host network [27] | Ansible modules for libvirt |
| Base system | Debian | Same family as the other servers |
| License | AGPL-3.0 | GPL and LGPL |

Proxmox VE is selected because a technician can see and change the network, the machines and their backups in one interface. Three points must be known:

- **Updates.** Proxmox does not recommend its free repository for production servers [25]. The stable repository needs a yearly subscription for each occupied processor socket. The production plans start at 370 euros; the 120 euro plan is presented by the vendor for non-production use [26]. A server with two processors needs two subscriptions, so a single-processor host costs less to run. This cost is not in the hardware budget.
- **Processor type.** AlmaLinux 10 needs x86-64-v3. In Proxmox, set the processor type of these machines to "host" or "x86-64-v3", otherwise they may not start.
- **Storage.** With a hardware RAID controller, use LVM. ZFS needs direct access to the drives and about 1 GB of memory more per TB used.

### 2.4 Virtual machines

{{sizing}}

"Estimate" means a planning value set by the author, to be measured on the test bench. The other values come from the documentation of each tool [15] [16] [17] [18].

### 2.5 Host size

{{sizing_totals}}

Calculation rules:

- **Memory:** virtual machine memory, plus 4 GB for the hypervisor, must stay below 92% of the host. Memory is never overcommitted.
- **Processor:** at most 2 virtual CPUs per physical core.
- **Disk:** four 960 GB drives in RAID 10 give 1,920 GB. Disk images go to a separate backup disk, so that one failure does not take both.
- **Instruction set:** the processor must support x86-64-v3 (AVX2). AlmaLinux 10 also has a build for older processors, but many third-party packages do not. Check this before buying a used server or a low-cost firewall box. Intel N100 and N150 processors have AVX2; the Celeron N5105 found in some boxes does not.

A complete small site fits a 64 GB host. Check the margin again before adding Windows virtual machines. A compact PC can run the bench or the first release if it has three network ports. For production, a small server with mirrored drives and error-correcting memory is preferable.

**Recordings** are the main unknown. Disk need is hours per month × MB per hour × months kept. For example, 40 hours per month at an assumed 500 MB per hour, kept 3 months, need 60 GB. The bench must measure the real rate.

### 2.6 Indicative hardware budget

{{budget}}

U.S. prices, before tax and labor. Memory and storage prices rose sharply in 2026, so ask for a current quote. "Allowance" is the author's assumption, not a quote.

- **Why refurbished?** On October 30, 2026, the same reseller listed a 64 GB refurbished server near $1,750 and a new entry-level tower with 32 GB at $4,948 [19]. Firewall boxes are priced from [20]. A refurbished server needs a firmware update, a disk wipe, a hardware check and a spare-parts plan. A site whose policy requires new equipment should budget for it.
- **Start smaller.** The first release fits on a 32 GB machine that the site may already own.
- **Spend more where risk requires it.** A high-security site uses separate machines for the DMZ and the OT services.

### 2.7 Automated deployment from GitHub

The **OTCG Deployer**, to be developed, installs the gateway from the public repository. It is planned on Ansible, which is open source and needs no agent on the servers.

| Step | Action | Control |
|---|---|---|
| 1. Download | Get a signed release from GitHub on a preparation computer | Signature and hash checked |
| 2. Describe | Fill one site file: addresses, zones, options | Rejected if a zone, port or size is inconsistent |
| 3. Plan | Show every change without applying it | Read and approved by a person |
| 4. Build | Create the host networks, virtual machines and services | Same result on each run |
| 5. Protect | Generate the rules of both firewalls from the conduit list | Observation mode first |
| 6. Test | Run the tests of section 8 | Evidence saved with the release number |

Rules of the tool:

- **GitHub is used only to prepare.** The site never pulls code from GitHub while in operation. The release is carried in as an offline bundle through the file gate, or on a checked medium for the first installation.
- **No secret in the repository.** Passwords and keys are created on site and stored encrypted.
- **It never configures equipment in the existing OT network.**
- **Rollback:** a snapshot precedes each change, and the previous release is kept.
- **Known gap:** the Ansible collection for OPNsense lists its certificate modules as unstable [21]. Certificates are therefore created in the OPNsense web interface in the first release.

## 3. Problem and scope

### 3.1 Why this gap matters

Three recent facts shaped the design.

- **Exposed controllers are attacked.** In July 2026, CISA reported attackers locking operators out of water-sector controllers, which led to boil water notices and sustained manual operation [1].
- **AI lowers the skill needed.** In a 2026 case at a Mexican water utility, commercial AI models helped an attacker with no stated OT objective find an industrial gateway. The attempt to enter OT failed, and Dragos saw no new ICS-specific capability [2].
- **Public-key cryptography has an end date.** NIST will deprecate RSA and elliptic-curve algorithms after 2030 and disallow them in its standards after 2035 [3]. OT equipment bought today may still be running then.

Joint guidance published in 2026 on zero trust for OT [4] and on secure OT connectivity [5] describes the target state. Small operators still need a buildable, testable design that applies it.

### 3.2 In scope

- Remote access and remote maintenance
- File transfer, including USB media
- Data exchange between OT and IT
- Identity, certificates, inventory and backup of OT machines
- Passive monitoring and evidence

### 3.3 Out of scope

- Safety instrumented systems, and any change to medical devices
- Office IT, such as email, payroll and patient records
- Nuclear facilities and classified networks
- Replacement of a site risk assessment

## 4. Design principles

1. **Safety and continuity come first.** A gateway failure must never stop the process.
2. **Observe before blocking.** Installation starts in monitoring mode, then moves to enforcement in a maintenance window.
3. **No direct path.** Every exchange stops in an intermediate zone.
4. **OT opens the connection** wherever the use case allows it. The brokered remote session is the main exception, and it is approved each time.
5. **Named, limited and recorded access** for people, applications and vendors.
6. **Read only by default.** IT applications can never write to OT.
7. **Evidence is a product function**, not a document written afterwards.
8. **Limits are published** with the design.

## 5. Architecture

The zones follow the Purdue model, which most OT teams already use [23]. The gateway adds two firewalls, a DMZ divided into five segments at Level 3.5, and two service zones at Level 3. The existing equipment of Levels 0 to 3 stays in place.

![Figure 2. Zones and firewalls](../figures/architecture.svg)

### 5.1 Zones on the Purdue levels

{{zones}}

Four rules connect the levels to the conduits:

1. **Level 5 never reaches the DMZ directly.** It goes through Level 4.
2. **Every exchange between Level 4 and Level 3 stops in the DMZ.**
3. **Remote sessions end at Level 3 or Level 2.** A controller is programmed from an engineering workstation of the site, never from the bastion.
4. **Safety systems and Level 0 have no conduit to the gateway.**

**Levels are not security zones by themselves.** The Purdue model describes functions. ISA/IEC 62443 groups assets by risk. This is why Level 3 and the DMZ are divided here, and why safety systems are kept apart.

**Separation between Levels 1, 2 and 3 remains the site's responsibility.** On many small sites, these levels share one flat network. The gateway protects its entrance but does not divide it. Conduits marked "Site" record what exists. Dividing that network is recommended, as a separate project with its own safety review.

### 5.2 Conduits

Any flow that reaches a firewall of the gateway and is not in this list is denied and logged. Conduits marked "Site" do not cross these firewalls.

{{conduits}}

### 5.3 Two firewalls

The front firewall uses OPNsense and the back firewall uses Linux nftables. Using two technologies means that one product flaw does not open both barriers. The back firewall routes the Level 3 zones of the gateway and translates addresses toward the existing OT network, so existing machines need no change (section 2.2). Both run on their own physical box, even on a small site.

The rules of the back firewall are changed only from its dedicated administration port. The gateway portal can open or close a session rule that is already declared, and nothing else.

### 5.4 Deployment sizes

| Item | Small site | Medium site | Several sites |
|---|---|---|---|
| Hosts | One | Two | One or two per site |
| Firewalls | Two physical boxes | Two physical boxes | Two per site |
| Identity | Named accounts in the bastion, one-time codes | FIDO2 keys, OT directory if needed | Central directory, local emergency accounts |
| Certificates | Internal authority of the front firewall, for the VPN only | Offline root and one issuing authority | One issuing authority per site |
| Monitoring | Agents on gateway servers, alerts to a service provider | Local SIEM | Central SIEM, local collection |
| Backup | Local copy and offline copy | Dedicated server | Copies crossed between sites |

On a small site, all services share one host. If that host fails, remote and IT access stop. If its hypervisor is compromised, the DMZ and the OT services on it are compromised together, and the attacker no longer needs to cross the firewalls between them. The back firewall still filters the way to the existing OT network, and its rules cannot be changed from the host. This is a declared limit, not a detail. On several sites, each site must keep running alone when the central link is lost.

### 5.5 Two security profiles

- **Standard profile.** All conduits are available except C15 (diode) and C40 (direct reading of controllers), which stay closed unless the site needs them. The design target is security level 2 under ISA/IEC 62443-3-3.
- **High-security profile.** Zones run on separate machines. MQTT to IT is disabled, so conduits C11 to C14 are closed. History leaves as files through an optical diode (C15) and is stored on the IT side. Permanent remote access is also disabled: C01 to C03 and C34 are connected physically and only for a maintenance window. The update relay is removed (C04 and C27 to C33). Updates and threat indicators enter through the file gate.

A diode protects only if no other permanent path bypasses it. The level a site needs comes from its own risk assessment under ISA/IEC 62443-3-2, not from this product.

## 6. Modules

{{components}}

All components are open source. "Option" means that a small site can work without it. Licenses must be confirmed and exact versions pinned before each software release. Components under copyleft licenses run as separate programs.

### 6.1 Remote access

This module replaces unmanaged remote desktop tools.

1. The maintainer opens the IPsec VPN with a personal certificate. The VPN leads to the bastion and nowhere else.
2. The maintainer signs in to the bastion, Warpgate [22], with a named account and a one-time code.
3. An operator approves the session. Only the machines assigned to that person are visible: engineering workstations at Level 3, SCADA servers and HMI at Level 2. Controllers are never listed.
4. RDP, VNC or SSH opens in the browser. The session is recorded, and the site can cut it at any moment.

The bastion must pass the bench tests before it is final, because its RDP and VNC support dates from 2026. Apache Guacamole is the fallback. Two rules follow from its known behavior: a session can continue when its recording fails to start, so the **gateway portal** raises an alert (test T-28), and keystrokes are not recorded, because they would contain passwords.

The **gateway portal**, to be developed, covers what the tools do not: issuing the VPN certificate, opening and closing the declared session rule on the back firewall, and reporting a missing recording.

The VPN uses a hybrid key exchange with ML-KEM between sites and with clients that support it. The built-in Windows client does not, so it uses a classical profile with an end date.

### 6.2 Identity and certificates

On a small site, accounts, groups and roles are managed in the bastion's web interface, and the front firewall issues the VPN certificates. That authority sits on an exposed machine, so it signs nothing else. Medium sites add an offline root, an issuing authority and FIDO2 security keys.

Certificate expiry raises an alert 60 days ahead and never blocks local control. An OT directory, when used, is a separate forest without trust toward IT. Controllers do not depend on it. Each HMI keeps a sealed local account for emergencies.

### 6.3 File gate

USB storage is blocked on OT stations and replaced by a kiosk, the only place where a USB key can be read.

| File type | Treatment |
|---|---|
| Documents | Scanned, then rebuilt in a safe format |
| Firmware, controller projects | Never altered. Scanned, hash or signature checked, released by two people |
| Unknown executables | Refused and quarantined |

Antivirus cannot recognize a malicious controller program. The hash check and the two-person release are the main controls for that case.

### 6.4 OT data and MQTT

![Figure 3. OT data path](../figures/data-path.svg)

The main broker is never visible from IT. The **control relay**, to be developed, reads a measurement, checks its format and range, removes internal names, signs it and publishes it to a cache broker. IT applications subscribe to the cache with their own certificate.

Two alternatives were considered and rejected:

- **Direct link between an OT broker and an IT broker.** It creates a direct OT-to-IT conduit.
- **Cache broker fed by a plain MQTT bridge.** It hides the main broker but checks no content, and TLS protects data only up to each broker.

Storage sits in its own zone, so a compromised cache does not expose years of history. The client may use its own broker or historian instead.

### 6.5 Inventory and backup

Backups of controllers are **manual by design**: they work with every brand and never touch a running controller.

1. NetBox holds the list of machines, their owner and their backup frequency.
2. The technician exports the project with the vendor's tool and deposits the file.
3. The tool computes the hash and records the reason for the change.
4. A second person approves. Only then is the backup counted.
5. Reminders are sent 3 days before the due date and on the day. The site owner is notified after 3 days late, and the SIEM after 7 days.

| Machine | Suggested frequency |
|---|---|
| Controllers | Monthly or quarterly, and after each change |
| HMI | Monthly |
| SCADA servers and databases | Daily or weekly, automated where possible |
| Switches and firewalls | Monthly and after each change |

The **OT Backup Tracker**, to be developed as a NetBox plugin, manages frequency, status, reminders and reports. Passwords must never be stored in the repository, because Git keeps its full history.

### 6.6 Updates and vulnerabilities

Gateway servers reach the Internet only through the **update relay**, a web proxy with a domain allow list. It does not decrypt traffic.

| Target | Method |
|---|---|
| Linux servers | Updates through the relay, started by the technician in Cockpit |
| The few Windows virtual machines | Windows Update through the relay, started by hand after a snapshot |
| Malware signatures | Daily, automatic |
| Container images | Checked with Grype before use, with a software bill of materials from Syft |
| Front firewall | Direct access, limited to its mirror and rule sources |
| Controllers, HMI and SCADA | Never through the relay. Vendor-approved updates enter through the file gate |

From v0.2, agents report known vulnerabilities on gateway servers. No scan is sent to controllers, HMI or safety systems.

### 6.7 Detection and threat information

OT monitoring is planned for medium sites, because it needs 24 GB of memory at minimum [18]. Sensors receive a copy of the traffic and never transmit on that port. Behavior matters more than addresses: MITRE ATT&CK for ICS describes techniques, not addresses to block. Priority alerts are:

- a new device or a new communication path;
- a controller program change outside maintenance;
- a write command from an unusual station;
- a vendor session at an unusual time;
- an unusual outgoing volume.

Threat indicators are scored, expire, and are blocked only at the front firewall. Inside OT they raise an alert and cut nothing.

### 6.8 Evidence

Each requirement in section 7 links to a test. The evidence pack gathers test results, access approvals, recordings, backup status, configuration baseline and software bill of materials. It can be sorted by sector reference.

## 7. Requirements

The right-hand columns are the author's **informative mapping**. They have not been validated by ISA, NERC or an assessor. Reviewers with access to the official texts are asked to correct them.

{{requirements}}

## 8. Verification

The test bench uses simulated controllers, so a reviewer can run it without industrial hardware. The bench is planned with each software release.

{{tests}}

## 9. Sector use

The same controls apply everywhere. Only the references and the default settings change.

{{sectors}}

For small factories, the evidence pack can also be given to a large customer as proof of good practice. Those sites often hold customer drawings, recipes and machine programs, so espionage matters as much as downtime.

## 10. AI and post-quantum cryptography

**Attackers using AI.** The response is to remove exposure, limit credential guessing and shorten detection time. AI-assisted testing is allowed on the bench only, never on a live site.

**AI used by the operator.** AI may read, summarize and suggest. It holds no write access to OT. Content it reads is treated as untrusted, because it can contain hidden instructions. These rules follow the joint guidance on AI in OT [6].

**Post-quantum migration.**

1. List where public-key cryptography is used: VPN, certificates, firmware signatures and partner links.
2. Protect external links first, with a hybrid exchange that includes ML-KEM.
3. Sign gateway images and configurations with ML-DSA or SLH-DSA when tools support it.
4. Let the gateway carry modern cryptography for equipment that cannot.
5. Ask suppliers for a cryptographic inventory and updatable algorithms.

Real-time protection messages in substations are excluded. An ML-DSA-65 signature is 3,309 bytes, which exceeds a standard 1,500-byte Ethernet payload. Isolation remains the appropriate control there.

## 11. Known limits

| Limit | Consequence | Response |
|---|---|---|
| No production deployment yet | Performance and usability are unproven | Bench first, then pilot sites |
| Many integrated tools | Patching effort can exceed a small team's capacity | Install modules one by one; a service provider maintains them |
| Administration network | Whoever controls it controls the host and the firewalls | Separate switch with port isolation, one station, no permanent route |
| Address translation toward the existing OT network | OT equipment sees one address for all sessions | Names and recordings kept in the bastion, common time |
| One host on small sites | The DMZ and the OT services can fail or be compromised together | Two physical firewalls, separate administration port; separate hosts when risk requires it |
| Levels 1 to 3 often share one network | An attacker who enters it can reach the controllers | Recommended division by the site; not done by the gateway |
| Direct reading of controllers (C40) | It removes one step for an attacker who holds the OT data zone | Closed by default; read through SCADA when it exists |
| Refurbished hardware | Unknown history, shorter life | Firmware update, disk wipe, spare parts, or new equipment |
| Bastion chosen before bench tests | Its RDP and VNC support is recent | Tests T-06 to T-09 and T-28, with a documented fallback |
| One-time codes on small sites | A code can be phished, unlike a security key | Personal VPN certificate required first; FIDO2 on medium sites |
| Sizing partly estimated | A server may be too small or too large | Measure on the bench, publish the values |
| Manual backups | A direct change in a controller can go unseen | Reminders now, network detection in v0.3 |
| Do-it-yourself optical diode | Not certified | Replaceable by a commercial diode |
| Bastion and VPN are exposed by function | They become priority targets | Hardening, fast patching, island mode |
| Logs enter the security services zone | The reachability analysis shows that conduits C16 to C19 give IT a route toward OT services | Isolated log collector proposed for v0.2 |
| Relay signing key | Its theft would allow false measurements | Dedicated key, rotation, hardware storage where possible |
| FIPS-validated cryptography not included by default | Not suitable for controlled unclassified information as is | Validated modules to be selected before such use |
| Gateway in regulated power sites | It may itself become an in-scope system, such as an EACMS | Responsibility matrix and baseline delivered with it |

This product does not make a site compliant. It helps meet requirements and produces evidence. It is designed according to ISA/IEC 62443 concepts and claims no certification.

## 12. Roadmap

| Release | Content | Exit criterion |
|---|---|---|
| v0.1 design | This document, data files and checks | Expert comments received and answered |
| v0.1 software | Two firewalls, VPN, bastion, gateway portal, update relay, deployer, bench | Tests T-01 to T-11, T-27 to T-30 and T-32 pass |
| v0.2 | Isolated log collector, file gate, backup tracker, vulnerability agents; MQTT relay, cache and historian as an option | Tests T-13 to T-19, T-21 to T-23 and T-31 pass |
| v0.3 | OT monitoring, threat indicators, security keys, OT directory, optical diode, several sites | Tests T-12, T-20 and T-24 to T-26 pass |
| v1.0 | Corrections from pilots | Two pilot sites measured, one installation done without the author |

No date is announced for a release until its tests exist.

## 13. How to review

An expert does not need to read everything. Choose one module, read sections 1, 2 and 5 and that module, then answer five questions. The [review guide](../review/REVIEW_GUIDE.md) lists them. Critical comments are published and answered like the others.

## 14. References

1. CISA, *CISA Urges Water and Wastewater Systems Sector to Protect OT Against Activity Targeting PLCs*, July 30, 2026. <https://www.cisa.gov/news-events/alerts/2026/07/30/cisa-urges-water-and-wastewater-systems-sector-protect-ot-against-activity-targeting-plcs>
2. Dragos, *AI in the Breach: How an Adversary Leveraged AI to Target a Water Utility's OT*, May 2026. <https://www.dragos.com/blog/ai-assisted-ics-attack-water-utility>
3. NIST IR 8547, *Transition to Post-Quantum Cryptography Standards*, October 2026. <https://csrc.nist.gov/pubs/ir/8547/final>
4. CISA and partners, *Adapting Zero Trust Principles to Operational Technology*, April 29, 2026. <https://www.ic3.gov/CSA/2026/260429.pdf>
5. NCSC-UK, CISA and partners, *Secure Connectivity Principles for Operational Technology*, January 2026. <https://www.ncsc.gov.uk/collection/operational-technology/secure-connectivity>
6. CISA, ASD's ACSC and partners, *Principles for the Secure Integration of Artificial Intelligence in Operational Technology*, December 3, 2025. <https://www.cyber.gov.au/publication/principles-for-the-secure-integration-of-artificial-intelligence-in-operational-technology>
7. NIST SP 1334, *Reducing the Cybersecurity Risks of Portable Storage Media in OT Environments*, September 2025. <https://csrc.nist.gov/pubs/sp/1334/final>
8. CISA, *Cross-Sector Cybersecurity Performance Goals 2.0*. <https://www.cisa.gov/cybersecurity-performance-goals-cpgs>
9. ISA/IEC 62443 series, in particular parts 3-2 and 3-3. Referenced by number only; no text is reproduced.
10. NERC Critical Infrastructure Protection standards CIP-003, 005, 007, 009, 010 and 015. <https://www.nerc.com>
11. MITRE ATT&CK for ICS. <https://attack.mitre.org/matrices/ics/>
12. ANSSI, lidi and Eurydice. <https://github.com/ANSSI-FR/lidi>, <https://github.com/ANSSI-FR/eurydice>
13. CISA and Idaho National Laboratory, Malcolm. <https://github.com/cisagov/Malcolm>; ACID. <https://github.com/cisagov/ACID>
14. U.S. EPA, *Cybersecurity Assessments* (SDWA section 1433). <https://www.epa.gov/cyberwater/cybersecurity-assessments>
15. OPNsense, *Hardware sizing and setup*. <https://docs.opnsense.org/manual/hardware.html>
16. Wazuh, *Quickstart*. <https://documentation.wazuh.com/current/quickstart.html>
17. ClamAV, *Recommended system requirements*. <https://docs.clamav.net>
18. Malcolm, *System requirements*. <https://cisagov.github.io/Malcolm/docs/system-requirements.html>
19. PCSP (reseller of used servers), *Small Business Server 2026*, prices of October 30, 2026. <https://pcserverandparts.com/news/small-business-server-2026/>
20. Computing for Geeks, comparison of firewall boxes, prices of December 2026. <https://computingforgeeks.com/install-pfsense-opnsense-on-protectli-vault/>
21. O-X-L, *Ansible collection for OPNsense*. <https://github.com/O-X-L/ansible-opnsense>
22. Warpgate. <https://github.com/warp-tech/warpgate>
23. T. J. Williams, "The Purdue enterprise reference architecture", *Computers in Industry*, vol. 24, no. 2-3, pp. 141-158, 1994. <https://doi.org/10.1016/0166-3615(94)90017-5>
24. Proxmox, *Network Configuration*. <https://pve.proxmox.com/wiki/Network_Configuration>
25. Proxmox, *Package Repositories*. <https://pve.proxmox.com/wiki/Package_Repositories>
26. Proxmox, *Proxmox VE subscription pricing*, checked in December 2026. <https://proxmox.com/en/products/proxmox-virtual-environment/pricing>
27. Ansible, *Community.Proxmox collection*. <https://docs.ansible.com/projects/ansible/latest/collections/community/proxmox/index.html>
