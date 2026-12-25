#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Draw the framework figures as SVG."""
import pathlib
OUT = pathlib.Path(__file__).resolve().parent
INK, SUB, LINE = "#1d2733", "#4d5b6a", "#8a97a5"
FILL = {"new": ("#e3f1ec", "#2f7d64"), "fw": ("#e7e9f7", "#4a53a0"), "old": ("#eef0f2", "#7b8794")}
class Fig:
    def __init__(s, w, h, title):
        s.w, s.h = w, h
        s.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}" font-family="Inter, Arial, sans-serif">',
               f'<title>{title}</title><rect width="{w}" height="{h}" fill="#fff"/>',
               f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{SUB}"/></marker></defs>']
    def zone(s, x, y, w, h, t):
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{LINE}" stroke-dasharray="5 4"/><text x="{x+12}" y="{y+19}" font-size="12.5" font-weight="600" fill="{SUB}">{t}</text>')
    def box(s, x, y, w, h, t, sub="", k="new"):
        f, e = FILL[k]
        cy = y + h/2
        s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{f}" stroke="{e}"/><text x="{x+w/2}" y="{cy-3 if sub else cy+5}" font-size="13.5" font-weight="600" text-anchor="middle" fill="{INK}">{t}</text>')
        if sub: s.o.append(f'<text x="{x+w/2}" y="{cy+14}" font-size="11.5" text-anchor="middle" fill="{SUB}">{sub}</text>')
    def line(s, d, dash=False, both=False):
        s.o.append(f'<path d="{d}" fill="none" stroke="{SUB}" stroke-width="1.3" marker-end="url(#a)"{" marker-start=%s" % chr(34)+"url(#a)"+chr(34) if both else ""}{" stroke-dasharray=%s" % chr(34)+"3 3"+chr(34) if dash else ""}/>')
    def text(s, x, y, t, anchor="start"):
        s.o.append(f'<text x="{x}" y="{y}" font-size="11.5" fill="{SUB}" text-anchor="{anchor}">{t}</text>')
    def save(s, n):
        (OUT / n).write_text("\n".join(s.o + ["</svg>"]) + "\n", encoding="utf-8")
def architecture():
    f = Fig(900, 860, "OT Cyber Gateway zones on the Purdue levels")
    def level(y, h, n, name, k="old"):
        """One row, with the level number on the left."""
        f.o.append(f'<rect x="12" y="{y}" width="876" height="{h}" rx="8" fill="none" stroke="{LINE}" stroke-dasharray="5 4"/>')
        f.o.append(f'<text x="24" y="{y+h/2-2}" font-size="14" font-weight="700" fill="{INK}">{n}</text><text x="24" y="{y+h/2+15}" font-size="11" fill="{SUB}">{name}</text>')
    X, W = 158, 722
    level(12, 60, "Level 5", "Enterprise IT"); f.box(X, 20, 440, 44, "L5 Enterprise IT", "Directory, ERP, corporate applications", "old")
    level(84, 60, "Level 4", "Enterprise network"); f.box(X, 92, 440, 44, "L4 Enterprise network", "Web, e-mail, DNS, client MQTT broker", "old")
    f.box(X+460, 20, 254, 116, "EXT External", "Vendors, maintainers, update sources", "old")
    f.line("M378 64V90", both=True); f.line("M378 136V160"); f.line("M745 136V160")
    f.box(12, 162, 876, 40, "Front firewall: physical box, VPN, intrusion prevention", "", "fw")
    level(226, 92, "Level 3.5", "DMZ")
    b = [("DMZ-R", "Jump server"), ("DMZ-F", "File gate"), ("DMZ-D", "MQTT cache"), ("DMZ-H", "Historian mirror"), ("DMZ-U", "Update relay")]
    for n, (t, u) in enumerate(b):
        x = X + n*146; f.box(x, 242, 138, 60, t, u)
        up, down = (n == 4), (n == 0)
        f.line(f"M{x+69} 242V204" if up else f"M{x+69} 202V240")
        f.line(f"M{x+69} 302V340" if down else f"M{x+69} 342V304")
    f.box(12, 342, 876, 40, "Back firewall: physical box, different technology, declared flows only", "", "fw")
    level(406, 92, "Level 3", "Operations")
    f.box(X, 422, 232, 60, "L3-S OT security services", "Administration, inventory, backup")
    f.box(X+245, 422, 232, 60, "L3-D OT data services", "Main broker, control relay")
    f.box(X+490, 422, 232, 60, "L3-O Operations", "MES, historian, engineering", "old")
    f.line("M274 422V384"); f.line("M519 422V384"); f.line("M764 384V420")
    level(522, 76, "Level 2", "Supervisory control"); f.box(X, 532, W, 56, "L2 SCADA servers and HMI", "", "old")
    f.line("M274 530V484"); f.line("M519 530V484", both=True); f.line("M764 482V530")
    level(622, 76, "Level 1", "Basic control"); f.box(X, 632, 540, 56, "L1 Controllers", "PLC, RTU, DCS", "old")
    f.line("M428 588V630", both=True)
    level(708, 76, "Level 0", "Physical process"); f.box(X, 718, 540, 56, "L0 Sensors and actuators", "", "old"); f.line("M428 688V716", both=True); f.box(X+560, 632, 162, 142, "SIS", "Safety, kept separate", "old")
    f.text(14, 812, "Green: added by the gateway.  Violet: firewalls.  Gray: existing site.  Arrows show who opens the connection.")
    f.text(14, 832, "The gateway changes no address at Levels 0 to 3. No remote session reaches Level 1, and no conduit reaches the SIS.")
    f.save("architecture.svg")
def data_path():
    f = Fig(860, 300, "OT data path from equipment to business applications")
    names = [("L2 Supervisory", "SCADA", "Publishes or is read", "old"), ("L3-D OT data", "Main broker", "Real-time data", "new"), ("L3-D OT data", "Control relay", "Validates and signs", "new"),
             ("DMZ-D Exchange", "Cache broker", "Filtered copy", "new"), ("L4 Enterprise", "Applications", "Read only", "old")]
    for i, (z, t, s, k) in enumerate(names):
        x = 14 + i*170; f.zone(x, 20, 152, 100, z); f.box(x+8, 52, 136, 56, t, s, k)
    for i in range(3): f.line(f"M{14+i*170+146} 80H{14+(i+1)*170+6}")
    f.line("M690 80H662")
    f.zone(524, 170, 152, 100, "DMZ-H Historian"); f.box(532, 202, 136, 56, "History mirror", "Read-only API")
    f.line("M650 200V110"); f.line("M770 122V230H670")
    f.text(14, 190, "Commands never use this path.")
    f.text(14, 210, "Each message carries time, quality and a signature.")
    f.text(14, 230, "High-security profile: the cache is removed and files leave")
    f.text(14, 246, "through an optical diode.")
    f.save("data-path.svg")
def network():
    f = Fig(900, 800, "Physical and virtual network of a small site")
    f.box(14, 24, 140, 50, "Internet", "", "old"); f.box(14, 104, 140, 50, "Level 4", "Enterprise network", "old")
    f.box(230, 24, 180, 130, "Front firewall", "Routes the DMZ", "fw"); f.box(500, 24, 180, 130, "Back firewall", "Routes Level 3", "fw")
    f.box(746, 24, 140, 130, "Existing OT", "Addresses unchanged", "old")
    f.line("M154 49H228", both=True); f.line("M154 129H228", both=True); f.line("M410 89H498", both=True); f.line("M680 89H744", both=True)
    for x, y, t in ((222, 42, "1"), (222, 122, "2"), (418, 82, "4"), (492, 82, "1"), (688, 82, "3"), (308, 172, "3"), (578, 172, "2")): f.text(x, y, t, "middle")
    f.zone(110, 214, 680, 420, "Host: Proxmox VE")
    f.line("M320 154V246", both=True); f.line("M590 154V246", both=True)
    f.text(332, 208, "VLAN 110 to 150"); f.text(602, 208, "VLAN 310 to 330")
    f.box(126, 248, 316, 44, "Bridge vmbr1", "Host port 1", "fw"); f.box(458, 248, 316, 44, "Bridge vmbr2", "Host port 2", "fw")
    left = [("110", "DMZ-R", "Bastion"), ("120", "DMZ-F", "File gate"), ("130", "DMZ-D", "MQTT cache (option)"), ("140", "DMZ-H", "Historian (option)"), ("150", "DMZ-U", "Update relay")]
    right = [("310", "L3-S", "Administration, inventory, images, vulnerabilities"), ("320", "L3-D", "OT broker and relay (option)"), ("330", "Logs", "Log collector (v0.2)")]
    for n, (v, z, m) in enumerate(left):
        f.box(146, 306+n*50, 296, 42, f"VLAN {v}  {z}", m); f.o.append(f'<path d="M134 292V{327+n*50}H146" fill="none" stroke="{SUB}" stroke-width="1.3"/>')
    for n, (v, z, m) in enumerate(right):
        f.box(478, 306+n*50, 296, 42, f"VLAN {v}  {z}", m); f.o.append(f'<path d="M466 292V{327+n*50}H478" fill="none" stroke="{SUB}" stroke-width="1.3"/>')
    f.box(126, 572, 648, 44, "Bridge vmbr0: host management only, no virtual machine", "Host port 3", "fw")
    f.box(60, 670, 700, 44, "ADM: separate administration switch", "", "old"); f.box(776, 670, 110, 44, "Admin station", "", "old")
    f.line("M450 616V668", both=True); f.line("M774 692H762")
    f.line("M250 154V188H80V668", dash=True, both=True); f.line("M660 154V188H826V640H740V668", dash=True, both=True)
    f.text(240, 172, "5", "middle"); f.text(670, 172, "4", "middle")
    f.text(14, 742, "Numbers are firewall ports. Each VLAN is one zone. The host has no address on vmbr1 or vmbr2 and never routes.")
    f.text(14, 762, "A machine of VLAN 110 reaches VLAN 310 only through the front firewall, then the back firewall.")
    f.text(14, 782, "Dashed lines: administration ports of the two firewalls.")
    f.save("network.svg")
def gray():
    """Black and white copies for the article."""
    for name in ("architecture", "network"):
        s = (OUT / f"{name}.svg").read_text(encoding="utf-8")
        for a, b in ((FILL["new"][0], "#fff"), (FILL["new"][1], "#444"), (FILL["fw"][0], "#e6e6e6"), (FILL["fw"][1], "#444"), (FILL["old"][0], "#fff"), (FILL["old"][1], "#444"),
                     (INK, "#000"), (SUB, "#333"), (LINE, "#888"), ("Green: added by the gateway.  Violet: firewalls.  Gray: existing site.  Arrows", "Dark gray: firewalls.  Arrows")):
            s = s.replace(a, b)
        (OUT / f"{name}-gray.svg").write_text(s, encoding="utf-8")
architecture(); data_path(); network(); gray()
