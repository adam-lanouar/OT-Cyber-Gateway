# Guide for expert reviewers

**Time needed:** about one hour for one module.

## Steps

1. Read sections 1, 2 and 5 of the [framework](../docs/FRAMEWORK.md).
2. Choose **one** module below and read its section, requirements and tests.
3. Answer the five questions in an issue, using the **Expert review** form.

A negative answer is as useful as a positive one. Reviews are answered in public and accepted changes are listed in the changelog.

## Five questions

1. **Problem:** is it real for the sites you know? Which cases are missing?
2. **Design:** which weakness would an attacker or a failure exploit first?
3. **Operation:** could a small team or a service provider install and maintain it? What would stop them?
4. **Standards:** which reference is wrong, missing or misused?
5. **Decision:** would you test it on a bench? Under which condition?

## Points to check, by module

| Module | Section | Suited to | Points to check |
|---|---|---|---|
| Infrastructure and deployment | 2 | System administrators, integrators | Network plan, VLANs, administration network, machine sizes, budget, deployment steps |
| Architecture | 5 | ISA/IEC 62443 architects | Purdue levels, DMZ segments, conduit list, shared host on small sites |
| Remote access | 6.1 | Remote access and utility specialists | Vendor cut-off, recording, exposure of the VPN |
| Identity and PKI | 6.2 | Directory and PKI specialists | Behavior when a certificate expires or the directory is down |
| File gate | 6.3 | Automation engineers, malware analysts | Treatment of controller projects, limits of scanning |
| OT data | 6.4 | MQTT and historian specialists | Relay design, signature, stale values, high-security profile |
| Backup | 6.5 | Maintenance and automation engineers | Realistic frequencies, manual process, restore tests |
| Updates | 6.6 | System administrators | Allow list, manual Windows updates, vulnerability agents |
| Detection | 6.7 | SOC and ICS threat analysts | Alert priorities, protocol coverage, false alarms |
| Sector mapping | 7 and 9 | Compliance specialists | SR numbers, NERC CIP parts, sector scope |

## Independence and credit

- Please state any professional or personal link with the author.
- You choose whether your name may be shown, and you may change your mind for future versions.
- No payment is offered for a review, and no positive opinion is expected.
- Do not share confidential information from an employer or a client.
