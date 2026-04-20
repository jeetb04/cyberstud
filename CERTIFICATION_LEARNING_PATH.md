# CyberShishya — Unified Cybersecurity Certification Learning Path

*A progressive, non-redundant curriculum synthesizing the syllabi of 40+ major cybersecurity certifications into one optimal learning pipeline — from zero to senior specialist.*

**Compiled:** 2026-04-20 · **Target:** ~18–36 months full-time, 24–60 months part-time · **Outcome:** exam-ready for any chosen cert at each phase.

---

## Table of Contents

1. [Philosophy & how to read this document](#1-philosophy--how-to-read-this-document)
2. [The certification landscape — 40+ certs mapped](#2-the-certification-landscape--40-certs-mapped)
3. [The unified learning path — 7 phases at a glance](#3-the-unified-learning-path--7-phases-at-a-glance)
4. [Phase 0 — Prerequisites (IT foundations)](#4-phase-0--prerequisites-it-foundations)
5. [Phase 1 — Cybersecurity foundations](#5-phase-1--cybersecurity-foundations)
6. [Phase 2 — Junior operator (the branching point)](#6-phase-2--junior-operator-the-branching-point)
7. [Phase 3A — Offensive / Red Team track](#7-phase-3a--offensive--red-team-track)
8. [Phase 3B — Defensive / Blue Team track](#8-phase-3b--defensive--blue-team-track)
9. [Phase 3C — Governance / Risk / Compliance (GRC) track](#9-phase-3c--governance--risk--compliance-grc-track)
10. [Phase 3D — Cloud Security track](#10-phase-3d--cloud-security-track)
11. [Phase 3E — Digital Forensics / Incident Response (DFIR)](#11-phase-3e--digital-forensics--incident-response-dfir)
12. [Phase 3F — Application / Product Security](#12-phase-3f--application--product-security)
13. [Phase 3G — Specialty tracks (Mobile, IoT/Hardware, ICS/OT, AI/ML)](#13-phase-3g--specialty-tracks-mobile-iothardware-icsot-aiml)
14. [Phase 4 — Senior practitioner](#14-phase-4--senior-practitioner)
15. [Phase 5 — Principal / Architect / Expert](#15-phase-5--principal--architect--expert)
16. [Phase 6 — Leadership / CISO](#16-phase-6--leadership--ciso)
17. [Per-certification exam-prep summaries](#17-per-certification-exam-prep-summaries)
18. [CyberShishya platform alignment](#18-cybershishya-platform-alignment)
19. [Timeline, budget, and study-hour estimates](#19-timeline-budget-and-study-hour-estimates)
20. [Resources — books, platforms, communities](#20-resources--books-platforms-communities)

---

## 1. Philosophy & how to read this document

### The efficiency thesis

Most cybersecurity certifications overlap 30–70% in syllabus. A learner who studies CEH, then Security+, then OSCP separately wastes ~50% of their time re-learning the same fundamentals (OSI model, CIA triad, Kerberos, SQL injection). This document compresses that.

- **Each topic is taught once**, at the earliest phase it appears in any cert's syllabus.
- **Later phases deepen** the topic rather than repeat it.
- **Branching happens once**, after Phase 2, based on the career direction you choose.
- **A single phase unlocks multiple certs** — Phase 1 gets you exam-ready for Security+ *and* most of CCNA Security-adjacent content *and* Phase-1 items of CEH Theory.

### How to use this document

- **Self-learners** — follow phases sequentially. Each phase has a core skill checklist and a suggested capstone.
- **Students** — map phases to semesters. Phase 0 + 1 = year 1, Phase 2 = year 2 first semester, Phase 3 (one track) = year 2 second semester, Phase 4 = year 3.
- **Corporate L&D** — use as a training maturity ladder for new hires.
- **CyberShishya** — learning paths #1–#14 from `memory/ctf_learning_paths.md` map onto Phases 1–3 of this document. Seasonal paths align to Phase 2–3 capstones.

### Conventions used

| Symbol | Meaning |
|---|---|
| **[CERT]** | Cert that covers this topic in its syllabus |
| **L#** | Difficulty (L1 beginner, L2 intermediate, L3 advanced, L4 expert) |
| **~Nh** | Estimated study hours |
| **LAB** | Hands-on lab recommendation |
| **MITRE** | Relevant MITRE ATT&CK technique ID |

---

## 2. The certification landscape — 40+ certs mapped

### 2.1 Entry / foundational tier

| Cert | Body | Domain | Cost (USD) | Exam hours | Hands-on? | Sweet spot |
|---|---|---|---|---|---|---|
| **CompTIA ITF+** | CompTIA | IT literacy | $138 | 1h | No | Pre-IT |
| **CompTIA A+ (220-1102)** | CompTIA | IT fundamentals | $253×2 | 1.5h×2 | No | Helpdesk stepping stone |
| **CompTIA Network+** | CompTIA | Networking | $358 | 1.5h | Partial | Before any security cert |
| **CompTIA Security+ (SY0-701)** | CompTIA | Sec fundamentals | $392 | 1.5h | No (MCQ) | First security cert, DoD 8570 IAT II |
| **CompTIA Linux+** | CompTIA | Linux ops | $358 | 1.5h | No | Linux baseline |
| **CCST Cybersecurity** | Cisco | Networking+sec | ~$125 | 50 min | No | Very entry-level |
| **ISC2 CC (Certified in Cybersecurity)** | ISC2 | Fundamentals | free (first) | 2h | No | Newest broad entry cert |
| **Google Cybersecurity Certificate** | Coursera | Fundamentals | sub | n/a | Labs | Career-switcher pipeline |
| **Microsoft SC-900** | Microsoft | Sec/Compliance fundamentals | $99 | 1h | No | MS ecosystem |

### 2.2 Associate / mid tier

| Cert | Body | Domain | Cost | Exam | Hands-on? |
|---|---|---|---|---|---|
| **CompTIA Network+** | CompTIA | Networking | $358 | 1.5h MCQ | Partial |
| **CCNA 200-301** | Cisco | Network ops | $300 | 2h MCQ+sim | Partial |
| **CompTIA CySA+** | CompTIA | Blue team / SOC | $404 | 2.75h | Partial |
| **CompTIA PenTest+** | CompTIA | Pentesting | $404 | 2.75h | Partial |
| **CEH v13 (Theory)** | EC-Council | Ethical hacking | $1199 | 4h MCQ | No |
| **CEH Master / Practical** | EC-Council | Ethical hacking | +$550 | 6h lab | **Yes** |
| **eJPT v2** | INE | Jr. pentester | $249 | 48h | **Yes, 100%** |
| **PJPT** | TCM Security | Jr. pentester | $249 | 5 days | **Yes** |
| **GIAC GSEC** | SANS | Sec essentials | $999 (cert) + $8k training | 5h | No |
| **GIAC GCIH** | SANS | IR handling | same | 4h | No |
| **HTB CPTS** | Hack The Box | Pentester | $210 | 7 days hands-on + 4 days report | **Yes** |
| **HTB CBBH** | Hack The Box | Bug bounty | $210 | same | **Yes** |
| **AZ-500 / SC-200 / SC-300** | Microsoft | Azure sec | $165 | 2h | Labs |
| **AWS Cloud Practitioner → SAA → Security Specialty** | AWS | AWS | $100–300 | 1.5h | No |

### 2.3 Professional tier

| Cert | Body | Domain | Cost | Format | Prereqs |
|---|---|---|---|---|---|
| **OSCP (OffSec Certified Pro)** | OffSec | Offensive | $1649 (incl. 90 days lab) | 24h+24h exam | None formal |
| **OSWP** | OffSec | Wireless | $450 | 4h lab | None |
| **OSWA (OSWA-100)** | OffSec | Web app pentest | $1499 | 24h | None |
| **OSEP** | OffSec | Advanced evasion / AD | $2499 | 48h | OSCP recommended |
| **OSWE** | OffSec | White-box web | $2499 | 48h | Code audit skills |
| **OSED** | OffSec | Exploit dev (Windows) | $2499 | 48h | Asm knowledge |
| **OSMR** | OffSec | macOS RE | $2499 | 48h | RE knowledge |
| **OSDA** | OffSec | Defense analyst | $2499 | 24h | Blue-team baseline |
| **eCPPTv3** | INE | Prof pentester | $400 | 7-day lab + report | eJPT |
| **eWPTX** | INE | Advanced web | $400 | 7 days | eWPT |
| **eCPTXv2** | INE | Advanced pentest | $400 | 7 days | eCPPT |
| **eCDFPv2** | INE | DFIR pro | $400 | 7 days | |
| **eMAPT** | INE | Mobile pentest | $400 | | |
| **eCTHPv2** | INE | Threat hunter | $400 | | |
| **PNPT** | TCM | Prof pentester | $399 | 5 days + report | |
| **GPEN** | SANS/GIAC | Pentester | $999+ | 3h | |
| **GWAPT** | SANS | Web app pen | $999+ | 3h | |
| **GCIH** | SANS | IR | $999+ | 4h | |
| **GCFA** | SANS | Forensics analyst | $999+ | 3h | |
| **GREM** | SANS | Reverse malware | $999+ | 3h | |
| **GNFA** | SANS | Network forensics | $999+ | 3h | |
| **GCFE** | SANS | Forensic examiner | $999+ | 3h | |
| **CREST CRT** | CREST | UK pentester | ~£500 | | |
| **CREST CCT** | CREST | Team leader | | | |
| **CHFI v11** | EC-Council | Forensics | $600–1200 | 4h | |
| **CASP+ / SecurityX** | CompTIA | Advanced practitioner | $494 | 2.75h | |

### 2.4 Expert tier

| Cert | Body | Focus |
|---|---|---|
| **OSEE** | OffSec | Windows exploit dev (hardest OffSec) |
| **GXPN** | SANS | Exploit writer |
| **GSE** | SANS | Security expert (pinnacle GIAC) |
| **CCIE Security** | Cisco | Network sec architect |
| **CISSP-ISSAP/ISSEP/ISSMP** | ISC2 | CISSP concentrations |
| **HTB CWEE** | HTB | Web exploit expert |
| **HTB CAPE** | HTB | Active Directory pentest |

### 2.5 Management / governance tier

| Cert | Body | Focus |
|---|---|---|
| **CISSP** | ISC2 | All-domain security management (8 domains) |
| **CISM** | ISACA | Sec management |
| **CISA** | ISACA | IT audit |
| **CRISC** | ISACA | Risk mgmt |
| **CGEIT** | ISACA | IT governance |
| **CCSP** | ISC2 | Cloud security pro |
| **CCISO** | EC-Council | CISO |
| **ISC2 ISSMP** | ISC2 | Mgmt concentration |
| **ISACA CDPSE** | ISACA | Data privacy |
| **IAPP CIPP/CIPM/CIPT** | IAPP | Privacy |
| **ISO/IEC 27001 Lead Auditor/Implementer** | Various RBs | ISMS |
| **CSSLP** | ISC2 | Secure software lifecycle |
| **PMP** (not security but oft-paired) | PMI | Program mgmt |

### 2.6 Specialty tier

| Cert | Body | Niche |
|---|---|---|
| **OSWP** | OffSec | Wireless |
| **GICSP / GRID / GCIP** | SANS | ICS/OT |
| **eMAPT / GMOB / HTB CWEE** | | Mobile / Web |
| **CCSK** | CSA | Cloud knowledge |
| **AWS/Azure/GCP security specialties** | cloud providers | Cloud |
| **Certified Kubernetes Security Specialist (CKS)** | CNCF | K8s security |
| **Certified DevSecOps Professional (CDP)** | Practical DevSecOps / ECCouncil | DevSecOps |
| **GCTI** | SANS | Cyber threat intel |
| **GOSI** | SANS | OSINT |
| **GAICD / ML security** | emerging | AI/ML |
| **HTB CAI (emerging)** / **OffSec OSAI** (emerging) | | AI red team |
| **CEH (AI+)** | EC-Council | AI-augmented ethical hacking |

### 2.7 Which ones are actually worth it? (strong opinion)

- **Entry tier**: Security+ is non-negotiable for DoD/US gov jobs. ISC2 CC is free and easy. Network+ if you lack networking background.
- **Associate hands-on**: eJPT and PJPT are 5× better value than CEH Theory. HTB CPTS is rapidly gaining industry respect.
- **Professional offensive**: OSCP is the gold standard. PNPT and CPTS are increasingly respected alternatives.
- **Professional defensive**: GCIH, GCFA, BTL2 are premium; CySA+ is the paper option.
- **Management**: CISSP is table-stakes after 5 years experience. CISM for managers specifically.
- **Skip unless specific reason**: CEH Theory alone (without Practical), CASP+ (murky positioning), many vendor-only certs.

---

## 3. The unified learning path — 7 phases at a glance

```
┌──────────────────────────────────────────────────────────────────────┐
│  PHASE 0 — IT Prerequisites                          (2–4 months)   │
│  OS internals · Networking · Programming · Linux · Cloud-lite       │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│  PHASE 1 — Cybersecurity Foundations                 (3–4 months)   │
│  → CERTS: Security+, ISC2 CC, SC-900, CCNA Sec topics, CCST Cyber  │
│  CIA triad · Controls · Crypto · Attacks · Risk · Policies          │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│  PHASE 2 — Junior Operator (Hands-On Baseline)        (3–4 months)  │
│  → CERTS: eJPT, PJPT, CySA+ (partial), CCNA 200-301 complete        │
│  Pentesting methodology · Blue basics · Tools · Linux privesc       │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
              ╔══════════════════╦══════════════════╦══════════════════╗
              ▼                  ▼                  ▼                  ▼
       ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
       │ 3A OFFENSIVE│    │ 3B DEFENSIVE│    │ 3C GRC       │   │ 3D CLOUD    │
       │ OSCP PNPT   │    │ GCIH CySA+  │    │ CISA CRISC   │   │ AWS/AZ/GCP  │
       │ CPTS CEH    │    │ BTL1/2 GCFA │    │ ISO 27001    │   │ CCSP CKS    │
       │ eCPPT PenT+ │    │ OSDA CHFI   │    │ CIPP/CIPM    │   │ CCSK        │
       └─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
              ▼                  ▼                  ▼                  ▼
       ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
       │ 3E DFIR     │    │ 3F AppSec   │    │ 3G SPECIALTY│   │             │
       │ GCFA GREM   │    │ OSWE CSSLP  │    │ Mobile/IoT  │   │             │
       │ CHFI GNFA   │    │ eWPTX OSWA  │    │ ICS/OT AI   │   │             │
       └─────────────┘    └─────────────┘    └─────────────┘                  
              ↓                  ↓                  ↓                  ↓
┌──────────────────────────────────────────────────────────────────────┐
│  PHASE 4 — Senior Practitioner                     (12–18 months)   │
│  → CERTS: OSEP, OSWE, OSED, GXPN, CCSP, CISSP (if 5yr exp), GCFA   │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│  PHASE 5 — Principal / Architect / Expert          (12–24 months)   │
│  → CERTS: OSEE, GSE, CCIE Security, CISSP-ISSAP, CAPE               │
└──────────────────────────────────────────────────────────────────────┘
                                 ↓
┌──────────────────────────────────────────────────────────────────────┐
│  PHASE 6 — Leadership                               (ongoing)       │
│  → CERTS: CISM, CCISO, CISSP-ISSMP, board-level fluency             │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 4. Phase 0 — Prerequisites (IT foundations)

**Target duration:** 2–4 months at 15–20 h/week (~150–250 h).
**Certs fully covered:** CompTIA ITF+ · A+ (partial) · Google IT Support Certificate · ISC2 CC (partial).
**Goal:** You should be able to build, connect, administer, and program on both Linux and Windows before touching security content.

### 4.1 Computer & OS internals (~40 h) [A+] [Net+] [SY0-701 §1]

- Von Neumann architecture · CPU / RAM / Storage / Bus · Instruction cycle.
- Boot process (BIOS/UEFI, POST, bootloader, kernel, initramfs/initrd).
- Process & thread model · Scheduling · Context switching.
- Virtual memory · Paging · TLB · Address spaces.
- Filesystems: ext2/3/4, XFS, Btrfs, NTFS, FAT32/exFAT, APFS, HFS+.
- Kernel vs userland · Syscalls · Interrupts · Drivers.
- Windows internals: Registry, services, WMI, SCM, PE format, DLLs.
- Linux internals: init (systemd/upstart/sysvinit), cgroups, namespaces, /proc, /sys, ELF format, shared libraries.
- macOS internals basics: Mach-O, launchd, XPC, TCC.

**LAB:** Install Debian and Windows 11 fresh on VirtualBox/VMware/Hyper-V. Configure dual-boot. Configure snapshots/clones.

### 4.2 Networking fundamentals (~50 h) [Network+] [CCNA] [SY0-701 §2] [eJPT]

- OSI 7-layer model · TCP/IP 4-layer model · encapsulation.
- Ethernet, MAC addresses, ARP, VLANs, trunking (802.1Q).
- IPv4: addressing, subnetting (the *CCNA* killer topic), CIDR, VLSM, NAT, PAT.
- IPv6: addressing, SLAAC, NDP, transition (6to4, Teredo, dual-stack).
- TCP vs UDP · Three-way handshake · Sequence/ACK · Window scaling · TCP state machine · TIME_WAIT.
- Core protocols: DNS (records, recursion, iterative, caching, DNSSEC), DHCP, HTTP/1.1/2/3 (QUIC), HTTPS/TLS basics, SMTP, POP3, IMAP, FTP (active/passive), SFTP, SSH, Telnet, NTP, SNMP, SMB/CIFS, NFS, LDAP, Kerberos, RDP, VNC.
- Routing fundamentals: static, default, RIP, OSPF, EIGRP, BGP (CCNA-lite).
- Network devices: hub, switch, router, firewall, IDS/IPS, proxy, load balancer, WAN optimizer, SD-WAN.
- Wireless: 802.11 a/b/g/n/ac/ax/be, WEP/WPA/WPA2/WPA3, WPS, 802.1X/RADIUS.
- Cloud networking: VPC, subnets, route tables, NACLs, security groups, VPNs, Direct Connect/ExpressRoute.

**LAB:** Build a 3-tier network in GNS3 or Cisco Packet Tracer. Configure VLANs, inter-VLAN routing, DHCP, DNS, NAT. Capture full handshake with Wireshark and annotate every field.

### 4.3 Linux deep dive (~40 h) [Linux+] [eJPT] [LPIC-1 overlap]

- Shell: bash fundamentals, variables, quoting, command substitution, process substitution, arrays, control flow, functions.
- Text processing: grep/egrep, sed, awk, cut, sort, uniq, tr, xargs, find, locate.
- Package management: apt, dnf/yum, rpm, pacman, snap, flatpak, pip, npm.
- User mgmt: /etc/passwd, /etc/shadow, /etc/group, sudo, su, PAM, polkit.
- Permissions: rwx, octal, SUID/SGID/sticky, ACLs, capabilities, umask.
- Process control: ps, top, htop, kill, nice, nohup, &, jobs, fg/bg, strace, ltrace, lsof.
- systemd: units, targets, timers, journalctl, systemctl, drop-ins.
- Networking tools: ip, ss, netstat, tcpdump, nmap, curl/wget, dig, nslookup, host.
- Storage: fdisk, parted, gpt/mbr, LVM, RAID, mount, /etc/fstab, LUKS (encryption).
- Containers: Docker commands, docker-compose, Podman basics.
- Scripting capstone: write 10 shell scripts covering file mgmt, text processing, system monitoring, log rotation, backup.

**LAB:** Complete OverTheWire **Bandit** (levels 0–34). Install Arch Linux manually. Write a systemd service + timer that rotates a log file.

### 4.4 Windows deep dive (~25 h) [A+] [UnderTheWire] [OffSec OSCP]

- PowerShell fundamentals: cmdlets, pipeline, objects vs strings, variables, loops, functions, modules, PSRemoting.
- cmd.exe / batch vs PowerShell trade-offs.
- Windows services (sc, services.msc, PowerShell `Get-Service`).
- Scheduled Tasks (schtasks, Task Scheduler).
- Registry structure and common hives (HKLM, HKCU) · regedit · reg command · Group Policy basics.
- User/group management · net user, net localgroup, Local Users and Groups.
- Event Viewer · event logs (Security, System, Application, PowerShell) · XPath queries.
- WMI / CIM · wmic, `Get-CimInstance`.
- File system: NTFS permissions, ACLs, icacls, takeown.
- Networking: netsh, Get-NetIPConfiguration, Test-NetConnection.

**LAB:** UnderTheWire **Century** (PowerShell wargame). Set up AD home lab with 1 DC + 1 member server + 2 workstations using GOAD (Game of Active Directory) starter config.

### 4.5 Programming fundamentals (~40 h) [PenTest+] [OSCP] [CSSLP]

- Python (mandatory — the lingua franca of security tooling): variables, types, control flow, functions, classes, modules, file I/O, exceptions, pip, venv, requests, sockets, threading/asyncio, argparse.
- Bash scripting (covered above).
- Light C/C++: pointers, structs, malloc/free, compilation (gcc/clang), linker basics — you need enough to read for RE and exploit dev later.
- Git: clone, branch, merge, rebase, stash, remote, PR workflow.
- Regex: anchors, groups, lookarounds, backrefs, quantifiers, flags, ReDoS awareness.
- JSON / YAML / TOML / XML parsing.
- HTTP libraries: requests, httpx, curl.

**LAB:** Build these in Python:
1. Port scanner (socket-based, then socket+threads).
2. Subdomain brute-forcer (with DNS library).
3. HTTP directory brute-forcer.
4. PCAP parser using scapy (count TCP flags).
5. File hash checker + integrity monitor (watchdog).

### 4.6 Cloud-lite (~15 h) [AWS CCP] [AZ-900] [SC-900]

- Shared-responsibility model concept.
- IaaS vs PaaS vs SaaS.
- Deploy a VM in AWS EC2 / Azure VM / GCP Compute Engine.
- IAM basics: users, roles, policies.
- Storage basics: S3, Blob, Cloud Storage.
- Networking basics: VPC, subnets, security groups.
- Billing awareness (free-tier limits, kill switches).

**LAB:** Deploy a Linux VM in AWS free tier, harden it (SSH keys only, UFW), install Docker, run a vulnerable app (Juice Shop) reachable via Elastic IP, then tear it all down with Terraform.

### 4.7 Phase 0 capstone

Build this over 2 weekends:
- Single command `./build.sh` deploys a 3-tier home lab: pfSense router VM → 2 VLANs → Windows Server DC + Debian web server + Kali attacker host.
- Document the network diagram and every command you ran.

---

## 5. Phase 1 — Cybersecurity foundations

**Target duration:** 3–4 months at ~15 h/week (~180–240 h).
**Certs fully covered after this phase:** CompTIA Security+ SY0-701 · ISC2 CC · SC-900 · CCST Cybersecurity · 70% of CEH Theory (info-sec concepts).
**Goal:** Think in security terms. Map attacks to controls, controls to standards.

### 5.1 Core security concepts [SY0-701 D1] [CC D1] [CISSP D1]

- **CIA triad** (Confidentiality, Integrity, Availability) + extended (Parkerian hexad — Possession, Authenticity, Utility).
- **AAA** (Authentication, Authorization, Accounting/Audit).
- Security principles: least privilege, separation of duties, defense in depth, fail-secure, complete mediation, open design, economy of mechanism, psychological acceptability (Saltzer & Schroeder).
- Threat / vulnerability / risk / exploit / asset / control — precise definitions.
- Types of controls: administrative / technical / physical; preventive / detective / corrective / deterrent / compensating / directive.
- Categorization frameworks: NIST 800-53 control families, CIS Controls v8 (18 controls), ISO 27001/27002 Annex A.
- Security models: Bell-LaPadula (confidentiality, MLS), Biba (integrity), Clark-Wilson (commercial integrity), Brewer-Nash (Chinese Wall), Take-Grant, HRU, Graham-Denning.

### 5.2 Attacks and threat actors [SY0-701 D2] [CEH M1] [ISO 27005]

- **Threat actors:** nation-state (APT), organized crime, hacktivists, insiders (malicious/accidental), script kiddies, competitors, vendors/supply chain, terrorist groups.
- **Motivations:** financial, espionage, destruction, chaos, reputation, philosophical.
- **Attack categories covered in depth later** but named here:
  - Malware (virus, worm, trojan, ransomware, rootkit, bootkit, keylogger, RAT, spyware, adware, fileless, logic bomb, crypto-miner, wiper).
  - Social engineering (phishing, spear-phishing, whaling, vishing, smishing, pretexting, baiting, quid-pro-quo, tailgating, dumpster diving, shoulder surfing, BEC, SIM swap).
  - Network attacks (MITM, ARP spoof, DNS poisoning, DDoS/amplification, session hijack, replay, sniffing).
  - Application attacks (injection, XSS, CSRF, IDOR, SSRF, XXE, LFI/RFI, command injection, race condition, deserialization, buffer overflow).
  - Cryptographic attacks (birthday, collision, downgrade, pass-the-hash, golden ticket, chosen-plaintext/ciphertext).
  - Physical attacks (USB drop, lock picking, shoulder surf, HID injection — Rubber Ducky, O.MG cable, BadUSB).
  - Wireless attacks (deauth, evil twin, KRACK, Dragonblood, WPS pixie).
  - Supply chain (dependency confusion, typosquatting, compromised maintainer, SolarWinds-style).
- **Kill chains:** Lockheed Martin Cyber Kill Chain (7 stages) · MITRE ATT&CK (14 tactics) · Diamond Model · Unified Kill Chain.

### 5.3 Cryptography (~30 h) [SY0-701 D1.4] [CEH M20] [CISSP D3]

- History: Caesar, Vigenere, Enigma, one-time pad.
- Symmetric: block (AES, DES/3DES, Twofish, Serpent, ChaCha20), stream (RC4 banned, ChaCha20 preferred). Modes: ECB (never), CBC, CTR, GCM, CCM, XTS (disk). Padding: PKCS#7.
- Asymmetric: RSA (key sizes, e=65537, padding OAEP/PSS), DSA, ECDSA, EdDSA. Elliptic curves: P-256, P-384, secp256k1, Curve25519, Curve448.
- Key exchange: Diffie-Hellman (DH), ECDH, X25519; forward secrecy (PFS).
- Hashing: MD5 (broken), SHA-1 (broken), SHA-2 family, SHA-3 (Keccak), BLAKE2/3, bcrypt, scrypt, Argon2, PBKDF2.
- MACs: HMAC, CMAC, Poly1305, KMAC.
- Digital signatures and certificates: X.509 format, CN/SAN, chains of trust, CA hierarchy, CRL, OCSP, certificate transparency.
- TLS 1.2 vs 1.3: handshake differences, cipher suites, session resumption, 0-RTT.
- PKI operations: issuance, revocation, pinning, stapling, short-lived certs (Let's Encrypt).
- Use cases: encryption at rest (FDE — BitLocker, LUKS, FileVault), in transit (TLS, VPN), email (S/MIME, PGP), code signing, blockchain primitives.
- Attacks named here, deepened later: birthday, collision, rainbow table, brute force, side-channel, downgrade (POODLE, FREAK, Logjam, BEAST, CRIME, BREACH, Heartbleed), padding oracle, length extension, weak PRNG, Bleichenbacher, Wiener, Hastad.
- Quantum threat: Shor's algorithm impact, NIST PQC finalists (Kyber, Dilithium, Falcon, SPHINCS+).

**LAB:** CryptoHack — complete first 3 categories (General, Mathematics, Block Ciphers — ECB section). Cryptopals Set 1 (all 8 problems).

### 5.4 Identity, access, and AuthN/AuthZ [SY0-701 D4] [CISSP D5] [Azure SC-300]

- Identification vs Authentication vs Authorization vs Accounting.
- Factors: knowledge (password, PIN), possession (token, smartcard, phone), inherence (biometric), location, behavior.
- Password policies: NIST SP 800-63B rules (min length, no complexity mandates, breach-check, no periodic rotation unless compromised).
- MFA vs 2FA vs adaptive auth; TOTP (RFC 6238), HOTP, FIDO2/WebAuthn, passkeys.
- SSO protocols: SAML 2.0 flows, OAuth 2.0 (+flows: authorization code, PKCE, client-credentials, device-code), OIDC, Kerberos (KDC, TGT, TGS, AS-REQ/REP, TGS-REQ/REP), LDAP bind types.
- Access control models: DAC, MAC, RBAC, ABAC, RuBAC, PBAC.
- Directory services: Active Directory (forests, domains, trees, OUs, GPOs, schema), Azure AD/Entra ID, FreeIPA, OpenLDAP.
- Privileged Access Management (PAM), Just-In-Time access, Zero Trust principles (never trust, always verify, assume breach).

**LAB:** Configure AD home lab with GOAD. Enable MFA with a YubiKey or Authenticator app. Set up SSO between Keycloak and a test web app.

### 5.5 Network security controls [SY0-701 D3] [CCNA Security] [CND]

- Firewalls: packet filter, stateful, next-gen (NGFW), application-layer, WAF, host-based.
- IDS/IPS: signature-based vs anomaly-based, Snort/Suricata rules, tuning.
- Network segmentation: DMZ, jump/bastion hosts, microsegmentation.
- Proxies: forward vs reverse, SSL inspection, transparent proxies.
- VPN: IPsec (IKEv2, ESP, AH, tunnel vs transport), SSL/TLS VPN, WireGuard; split tunneling.
- SASE, SSE, ZTNA concepts (modern cloud-era).
- NAC (Network Access Control): 802.1X, MAC-auth-bypass.
- Email security: SPF, DKIM, DMARC records (how they work, how to read them).
- DNS security: DNSSEC, DoT, DoH, split-horizon.
- SIEM vs SOAR: ingestion, normalization, correlation, alerting, case management.
- DLP: endpoint, network, cloud variants; pattern-based detection.

### 5.6 Endpoint and system hardening [SY0-701 D4] [CIS Benchmarks] [STIGs]

- Baseline configuration, CIS Benchmarks, DISA STIGs.
- Patch management lifecycle (discover, test, deploy, verify).
- Host-based firewalls (Windows Defender Firewall, iptables/nftables, ufw).
- Anti-malware / EDR / XDR / NDR concepts.
- Application allowlisting (AppLocker, WDAC, SELinux, AppArmor).
- Disk encryption (BitLocker, LUKS, FileVault, dm-crypt).
- Secure boot, measured boot, TPM usage, UEFI config.
- Browser hardening, cookie security, HSTS, CSP.
- Mobile device management (MDM), containerization (work profiles).

### 5.7 Physical and operational security [SY0-701 D5] [CC D1] [CISSP D7]

- Perimeter controls: fencing, bollards, mantraps, CCTV, motion sensors.
- Access control: badges (HID Prox, MIFARE, smartcards), biometrics, multi-person integrity.
- Environmental: HVAC, humidity, fire suppression (wet pipe, dry pipe, pre-action, deluge, gas — FM-200/Novec/inert).
- Power: UPS, generators, dual-feed power, redundancy (N+1, 2N).
- Media destruction: shredding, degaussing, crypto-erase, incineration; NIST SP 800-88.
- Clean-desk policy, printer security, fax (yes, still), visitor logs.

### 5.8 Governance, Risk, and Compliance (foundations) [SY0-701 D5] [CISSP D1] [ISO 27001]

- Policy / Standard / Procedure / Guideline (know the differences).
- Risk: quantitative (ALE = SLE × ARO; SLE = AV × EF), qualitative, hybrid.
- Risk response: avoid / transfer / mitigate / accept.
- Frameworks: NIST CSF (Identify, Protect, Detect, Respond, Recover), NIST RMF, ISO 27001/27002, COBIT, CIS Controls, FAIR (quantitative risk).
- Regulations (named here; deepened in GRC track): HIPAA, PCI-DSS v4.0, SOX, GDPR, CCPA/CPRA, GLBA, FERPA, FISMA, FedRAMP, NIST 800-53/171, DORA (EU), India DPDP Act 2023, IT Act 2000, CERT-In directions, RBI IT Master Directions, NCIIPC guidelines.
- Contracts: NDA, SLA, MSA, BAA, DPA, OLA.
- BIA (Business Impact Analysis), RPO, RTO, MTO, MTD; DRP vs BCP vs IRP.

### 5.9 Incident response basics [SY0-701 D4] [GCIH] [NIST 800-61r2]

- IR lifecycle (NIST SP 800-61r2): **Preparation → Detection & Analysis → Containment, Eradication & Recovery → Post-Incident Activity**.
- SANS version: **Preparation → Identification → Containment → Eradication → Recovery → Lessons Learned**.
- CSIRT roles and runbooks.
- Evidence handling: chain of custody, write-blockers, hashing, imaging.
- Legal: preservation holds, subpoenas, law-enforcement referrals.

### 5.10 Phase 1 capstone

- Pass Security+ practice tests with ≥85% consistency.
- Document 10 attack-control pairs in a spreadsheet (attack → NIST CSF function → CIS Control # → MITRE tactic → compensating control).
- Optional: sit Security+ exam.

---

## 6. Phase 2 — Junior operator (the branching point)

**Target duration:** 3–4 months at ~20 h/week (~240–320 h).
**Certs fully covered:** eJPT v2 · PJPT · CCNA 200-301 (if not yet taken) · most of CEH Practical · significant CySA+ overlap.
**Goal:** You can do a full blackbox methodology against a known-vulnerable machine and write a professional report.

### 6.1 Pentesting methodology [PTES] [OSSTMM] [OWASP WSTG] [NIST 800-115]

1. **Pre-engagement** — scope, RoE (Rules of Engagement), written authorization, out-of-scope list, emergency contacts, conflict resolution.
2. **Intelligence gathering (recon)** — passive (OSINT — no packets to target) → active (packets to target but non-intrusive).
3. **Threat modeling** — STRIDE (Spoofing, Tampering, Repudiation, Information disclosure, DoS, Elevation), DREAD (old but still seen), PASTA, attack trees.
4. **Vulnerability analysis** — automated scanning, manual verification, chaining.
5. **Exploitation** — initial foothold.
6. **Post-exploitation** — situational awareness, credential access, lateral movement, persistence, objective.
7. **Reporting** — executive summary, technical findings, risk ratings (CVSS 3.1/4.0), remediation guidance, retest plan.

### 6.2 Recon / OSINT tools [eJPT] [PEH] [OSCP-90]

- Passive: Google dorking, Shodan, Censys, FOFA, crt.sh, WHOIS, passive DNS, Wayback, BuiltWith, Wappalyzer.
- Active: nmap (all scan types — TCP SYN, connect, UDP, version, default scripts; -A, -p-, -sV, -sC, --script, -oN/-oA), masscan, rustscan, naabu.
- Subdomain enum: amass, subfinder, assetfinder, findomain, github-subdomains, chaos-client.
- Directory/content: ffuf, gobuster, feroxbuster, dirsearch, wfuzz.
- Specific-service enum: enum4linux-ng, smbmap, smbclient, netexec (formerly crackmapexec), rpcclient, ldapsearch, snmpwalk, onesixtyone, dnsenum, dnsrecon.
- Visual recon: aquatone, eyewitness, gowitness (screenshot at scale).

**LAB:** Spend a weekend on HackTheBox Starting Point, then knock out 10 easy machines on THM or HTB focusing on recon-only (no exploitation).

### 6.3 Vulnerability assessment [CEH] [PenTest+] [CySA+]

- Scanners: Nessus / OpenVAS / Qualys / Nexpose (commercial feel, OpenVAS free alternative), nuclei (template-based), nikto (web-specific), wapiti, Arachni.
- CVSS 3.1 → 4.0: base metrics (AV, AC, AT, PR, UI, VC, VI, VA, SC, SI, SA), temporal, environmental.
- EPSS (Exploit Prediction Scoring System) — newer, prioritizes actual exploitation likelihood.
- CWE taxonomy, CPE enumeration, SBOM (SPDX, CycloneDX), VEX.
- False-positive triage discipline.

### 6.4 Web application pentesting — part 1 (L1/L2) [eWPT] [PenTest+] [PortSwigger Web Academy]

Cover all of these at L1/L2 — the full deep L3 treatment is Phase 3A/3F:

- OWASP Top 10 (2021): A01 BAC, A02 Crypto Failures, A03 Injection, A04 Insecure Design, A05 Misconfig, A06 Vulnerable Components, A07 AuthN Failures, A08 Integrity Failures, A09 Logging/Monitoring, A10 SSRF.
- Burp Suite proficiency: Proxy, Repeater, Intruder (all 4 attack types — sniper, battering ram, pitchfork, cluster bomb), Scanner (if Pro), Collaborator, match-and-replace, macros, session handling.
- SQL Injection: UNION, blind boolean, blind time, error-based, out-of-band, second-order; sqlmap mastery.
- XSS: reflected, stored, DOM-based; payload building; CSP bypass basics.
- Command injection — basic + blind.
- Path traversal / LFI / RFI.
- File upload — bypass techniques.
- SSRF — basic, blind, blind to RCE via metadata services (cloud).
- XXE — in-band and OOB.
- IDOR — horizontal and vertical.
- CSRF — token missing, bound-to-session-not-user.
- Authentication flaws — default creds, account enumeration, insecure reset, weak JWT.
- Session flaws — predictable session ID, fixation, hijacking.
- Insecure deserialization introduction.

**LAB:** Complete **all** PortSwigger Web Security Academy labs up to and including Practitioner. Solve OWASP Juice Shop levels 1–3 (⭐–⭐⭐⭐).

### 6.5 Network service exploitation [eJPT] [OSCP] [CEH Practical]

- SMB: null session, EternalBlue (MS17-010), SMBGhost (CVE-2020-0796), relay basics (to cover in AD track).
- SSH: brute force, key enumeration, agent forwarding abuse.
- FTP: anon, vsftpd backdoors (CVE-2011-2523), ProFTPd mod_copy.
- HTTP: discovery then route to web app methodology.
- Telnet: literally just shell.
- SNMP: community string brute, info-disclosure via snmpwalk.
- Redis: unauth RCE via module load / crontab write / authorized_keys.
- Elasticsearch: CVE-2015-1427 (Groovy sandbox escape).
- MySQL / PostgreSQL: default creds, UDF for RCE, `COPY FROM PROGRAM`.
- MSSQL: xp_cmdshell, linked server abuse, impacket-mssqlclient.
- RDP: BlueKeep (CVE-2019-0708), brute force.
- WinRM: evil-winrm after creds obtained.

### 6.6 Exploitation frameworks

- **Metasploit Framework** deep dive: msfconsole, msfvenom, workspaces, search, use, show options, set, run, sessions, handlers, post-modules, auxiliary scanners, evasion modules; SSH pivoting via `autoroute`.
- Empire / Starkiller (less relevant post-maintenance, but historical).
- **Impacket** suite: secretsdump, GetUserSPNs, GetNPUsers, wmiexec, psexec, smbexec, ntlmrelayx, smbclient, mssqlclient, dcomexec, lookupsid.
- **NetExec (CrackMapExec fork)** — the Swiss army knife of AD recon/exploitation.
- **evil-winrm** for WinRM shells.
- **Responder** for LLMNR/NBT-NS poisoning.

### 6.7 Linux privilege escalation (core) [PEH] [TJnull OSCP list]

- Enum scripts: LinPEAS, LinEnum, linux-smart-enumeration (lse), linuxprivchecker, pspy.
- Vectors covered: kernel exploits, SUID/SGID, sudo misconfig (GTFOBins), cron/PATH/wildcards, writable files (/etc/passwd, /etc/shadow, /etc/sudoers), capabilities, NFS no_root_squash, Docker group, LXC escape, Polkit/pkexec (PwnKit), SSH keys, .env secrets, systemd units, systemd-timers, Dirty COW / Dirty Pipe conceptual.

**LAB:** Complete TryHackMe **Linux PrivEsc** path (Sagi Shahar's course) + THM Common Linux Privesc. Do 10 machines focused on Linux privesc.

### 6.8 Windows privilege escalation (core) [PEH] [TJnull OSCP list]

- Enum scripts: WinPEAS, PowerUp.ps1, Seatbelt, JAWS, Sherlock, Watson.
- Vectors: AlwaysInstallElevated, unquoted service path, weak service permissions, DLL hijacking (search order), Token impersonation (RottenPotato/JuicyPotato/PrintSpoofer/GodPotato), kernel exploits (historical), Credentials in Registry/files (Unattend.xml, GPP cpassword), Autologon creds, Scheduled tasks writable, stored credentials (cmdkey), saved Wi-Fi passwords.

**LAB:** THM **Windows PrivEsc** path (also Sagi Shahar). 10 Windows-focused boxes from the TJNull OSCP list.

### 6.9 Blue team baseline (for cross-awareness) [CySA+] [GCIH]

Even on an offensive path, know the defender's view:
- SIEM queries in Splunk SPL and KQL.
- Sysmon config (SwiftOnSecurity / Olaf Hartong templates).
- Windows Event ID atlas: 4624 (logon), 4625 (failed logon), 4672 (privileged), 4688 (process creation), 4697 (service install), 4698 (scheduled task), 4720 (user created), 5140/5145 (file share), 7045 (service install).
- Linux auditd basics.
- Zeek / Suricata primer.
- Detection lab: build with HELK or Security Onion.

### 6.10 Reporting

- Report template structure: Executive Summary → Scope → Methodology → Findings (per-vuln: title, CVSS, description, impact, evidence, remediation, references) → Appendix (tools, raw data) → Retest notes.
- Evidence standards: command + output + screenshot + timestamp.
- Remediation advice quality (not just "patch it").
- Report-writing bootcamp: one practice report per 5 boxes.

### 6.11 Phase 2 capstone

- Complete 30 HTB/THM machines (mix of easy and medium).
- Clear TJnull's OSCP-like machines list for Linux+Windows (50+).
- Pass eJPT or PJPT (either one).
- Produce one 25-page pentest report on a practice engagement with at least 8 findings.

**→ At this point you choose your track. Return to tree in §3.**

---

## 7. Phase 3A — Offensive / Red Team track

**Target duration:** 9–12 months at ~20 h/week.
**Certs:** OSCP → PNPT → HTB CPTS → CEH Practical → eCPPTv3 → (later, as ramp toward Phase 4/5: OSEP/OSWE/OSED, HTB CAPE).

### 7.1 Active Directory mastery [OSCP 2023+] [CPTS] [OSEP] [CRTP]

- AD architecture: forest, domain, tree, site, trust, FSMO roles, GC, SYSVOL, NETLOGON.
- Enumeration: BloodHound/SharpHound, PowerView, ADSearch, adPEAS, `net.exe`, `dsquery`, AD PowerShell module.
- Kerberos deep dive: AS-REQ, AS-REP, TGS-REQ, TGS-REP, delegation (unconstrained / constrained / RBCD), FAST, PAC, S4U2Self, S4U2Proxy.
- Credential attacks — full taxonomy:
  - Kerberoasting (and the RC4-downgrade variant).
  - AS-REP Roasting (DONT_REQ_PREAUTH users).
  - Pass-the-Hash (PtH), Pass-the-Ticket (PtT), Over-Pass-the-Hash.
  - Silver Ticket, Golden Ticket, Diamond Ticket, Sapphire Ticket.
  - DCSync, DCShadow.
  - LSASS dumping (Mimikatz `sekurlsa::logonpasswords`, comsvcs.dll, Task Manager).
  - SAM/SYSTEM/SECURITY hive extraction (`reg save HKLM\SAM sam.save`).
  - DPAPI master key decryption (domain backup key).
  - NTDS.dit extraction (shadow copy / vssadmin / ntdsutil).
- ACL abuse: GenericAll, GenericWrite, WriteDACL, WriteOwner, AllExtendedRights, WriteProperty on `msDS-AllowedToActOnBehalfOfOtherIdentity` (RBCD), AddMember.
- AD CS attacks (ESC1 through ESC14) — Certify/Certipy.
- Trust abuse: cross-forest SID history, child-to-parent via krbtgt, trust-account abuse.
- Group Policy attacks: GPP cpassword, abused GPO link modifications.
- Lateral movement: PsExec, WMI (`Invoke-WmiMethod`, `wmic /node`), DCOM (MMC20.Application, ShellWindows), WinRM, RDP with restricted admin, PAExec.
- Persistence: AdminSDHolder, Skeleton Key, DSRM password sync, Silver/Golden Ticket, SID history injection, GPO-based, scheduled tasks via GPO, SDProp abuse.

**LAB:** Complete **GOAD** (Game of Active Directory) v2 and v3 from Mayfly, then **HTB Dante**, **HTB Offshore**, **HTB RastaLabs**, **HTB Cybernetics**. Then do TryHackMe **Zero-Point Security CRTP** labs (self-study) or actually pay for PEN-300 / CRTP.

### 7.2 Advanced web exploitation [OSWE] [OSWA] [eWPTX] [CWEE]

- White-box code audit methodology (OSWE's signature skill).
- Sinks, sources, and taint tracking.
- Language-specific deserialization gadget chains (Python pickle, Java ysoserial, PHP phpggc, Node.js node-serialize, Ruby Marshal, .NET ysoserial.net).
- JWT attacks: alg=none, weak HS256, key-confusion (RSA pubkey as HMAC secret), JKU/X5U injection, kid injection, embedded JWK attacks.
- OAuth / OIDC: redirect_uri bypass, implicit flow theft, PKCE downgrade, token side channels.
- GraphQL: introspection, batching, depth bombing, authorization flaws per resolver.
- Prototype pollution chained to RCE (Kibana, Lodash, Mongoose, EJS).
- HTTP request smuggling (CL.TE, TE.CL, TE.TE, HTTP/2 downgrade, CRLF).
- Cache poisoning and cache deception.
- Race conditions at scale with Turbo Intruder.
- Advanced SSRF chains (PDF generators, Gopher:// to Redis/Memcached, blind SSRF via DNS).
- Server-side template injection across Jinja2, Twig, Smarty, ERB, Velocity, Freemarker, Pebble, Handlebars.
- Real-world CVE study — review 20 top bug-bounty writeups per month.

**LAB:** Complete **all** PortSwigger Web Academy Expert labs. Clear **HTB CWEE** labs. Set up a bug-bounty account on HackerOne, Bugcrowd, Intigriti; submit 5 reports (they don't need to be paid).

### 7.3 Exploit development (intro) [OSED] [GXPN]

- Memory model: stack, heap, registers (x86-32 + x86-64), calling conventions (cdecl, stdcall, fastcall, System V AMD64, Microsoft x64).
- Assembly reading fluency (x86 and x86-64).
- Buffer overflows: saved return pointer overwrite, SEH-based (Windows), classic ret2win.
- Shellcode authoring: egg hunters, null-free encoding, alphanumeric.
- Exploit mitigations: ASLR, DEP/NX, Stack Canaries, SafeSEH, SEHOP, ASCII-armor, CFG (Control Flow Guard), EMET/Exploit Protection.
- Bypasses: ROP (x86/x64), SEH overwrite (Windows XP/7 legacy), RET2LIBC, RET2TEXT, stack pivot.
- Windows-specific: egghunter shellcode, UNICODE buffer overflow, DEP bypass via VirtualProtect, ASLR bypass via information leak, SafeSEH bypass.
- Linux-specific: ret2libc, ret2plt, ret2csu, ret2dlresolve, format strings.

**LAB:** **pwn.college "Computer Systems Security"** modules (ASU Dojo). Work through Azeria's Arm Assembly series. Complete **Corelan Exploit Writing Tutorials** (the 11-part series) on Windows targets.

### 7.4 Payload development and AV/EDR evasion [OSEP] [CRTO] [Red Team Ops]

- PE file format, sections, imports, relocations, TLS callbacks.
- Shellcode loaders: local process, remote process injection, APC injection, Early Bird, Process Hollowing, Transacted Hollowing, Module Stomping, Ghost Writing.
- Sysmon / EDR hooks: user-mode API hooks in ntdll, kernel callbacks.
- Unhooking ntdll from disk / PEB walking, direct syscalls (Hell's Gate, Halo's Gate, Tartarus' Gate, SysWhispers2/3).
- AMSI bypass techniques (conceptual research — patch AmsiScanBuffer, memory patch, COM hijack).
- Rewrite Mimikatz functions in-memory without the signature.
- Obfuscation: string encryption, control-flow flattening with OLLVM, custom packers.
- Script-based: AMSI bypass (historical PowerShell), Constrained Language Mode bypass.
- BYOVD (Bring Your Own Vulnerable Driver) — dbutil, RTCore, WinRing0.
- C2 frameworks: conceptual overview of Cobalt Strike (commercial), Sliver (OSS), Mythic (OSS, modular), Havoc (OSS), Brute Ratel (commercial).

### 7.5 Pivoting and tunneling [OSEP] [CPTS]

- SSH tunneling (local, remote, dynamic; `-L`, `-R`, `-D`).
- Chisel (HTTP-based) and ligolo-ng (tap interface).
- Metasploit autoroute + socks proxy.
- sshuttle, proxychains, graftcp.
- DNS tunneling (iodine, dnscat2).
- ICMP tunneling (ptunnel).
- HTTP(S) tunneling (reGeorg, pivotnacci).

### 7.6 Reporting and soft skills at professional level

- Customer-facing write-up polish.
- Debrief presentations.
- Negotiating scope creep.
- Safety for engagements (especially for long-term red-team ops — C2 beacon hygiene, avoid bricking production).

### 7.7 Phase 3A capstone

- Clear **OSCP** exam (pass rate is low — budget for possibly two attempts).
- Complete **PNPT** exam (full engagement with OSINT → AD → report).
- Publish 3 technical writeups on a personal blog.

---

## 8. Phase 3B — Defensive / Blue Team track

**Target duration:** 9–12 months at ~20 h/week.
**Certs:** CompTIA CySA+ → BTL1 → GIAC GCIH → GIAC GCFA → BTL2 → (optionally) OSDA.

### 8.1 SOC fundamentals [BTL1] [CySA+] [Blue Team Labs Online]

- SOC tiers (L1 triage / L2 investigation / L3 threat hunt & engineering).
- MITRE ATT&CK fluency at **technique** level (not just tactic).
- Sigma rules — pyramid of pain (hashes at the bottom, TTPs at the top — Bianco's model).
- Detection engineering lifecycle: hypothesize → develop → deploy → tune → deprecate.
- False positive vs true positive taxonomy; noise budgets.
- Case management systems (TheHive, Jira-for-SOC).

### 8.2 SIEM mastery [GCIA] [Splunk Certified] [KCSA]

- **Splunk SPL**: deep syntax — `stats`, `eval`, `where`, `rex`, `lookup`, `transaction`, `tstats`, `eventstats`, `streamstats`, `timechart`, `fields`, subsearches, data models, CIM (Common Information Model).
- **Microsoft Sentinel KQL**: `project`, `extend`, `where`, `summarize`, `join`, `union`, `evaluate`, materialize, rendering.
- **Elastic / Kibana**: Lucene syntax, EQL (Event Query Language), ES|QL (new SQL-like).
- **Google Chronicle** UDM queries.
- **Humio / Falcon LogScale**: LogScale Query Language.

**LAB:** Deploy **HELK**, ingest Atomic Red Team results, write 10 Sigma rules.

### 8.3 Endpoint telemetry and detection [GCFE] [GREM]

- Sysmon: events 1 (process create), 3 (network), 7 (DLL load), 8 (CreateRemoteThread), 10 (ProcessAccess — LSASS), 11 (FileCreate), 12-14 (registry), 22 (DNS query), 25 (process tamper).
- ETW (Event Tracing for Windows) providers.
- EDR concepts: SentinelOne, CrowdStrike Falcon, Defender for Endpoint, Carbon Black, Elastic Defend — they all expose similar telemetry but different query languages.
- Linux telemetry: auditd rules, sysdig, Falco, eBPF-based (Tracee, Tetragon).

### 8.4 Network detection [GNFA] [Zeek]

- Zeek scripting (formerly Bro): `.zeek` policies, write custom protocol analyzers.
- Suricata rules, lua scripts.
- PCAP hunting with RITA (Real Intelligence Threat Analytics) for beaconing, long connections, DNS anomalies.
- JA3/JA3S and JA4 TLS fingerprinting.
- DNS analytics (domain age, entropy, typosquat).
- Beaconing detection (jitter-tolerant).

### 8.5 Digital forensics [GCFA] [GCFE] [GNFA] [CHFI]

- Forensic process: identification → preservation → collection → examination → analysis → reporting → presentation.
- Disk imaging: FTK Imager, dd, dcfldd, Guymager; hashes (MD5 + SHA-256 both).
- Filesystem forensics: $MFT, $LogFile, $UsnJrnl (NTFS); ext4 journal; APFS snapshots.
- Windows artifacts: Prefetch, AmCache, ShimCache, ShellBags, LNK, Jump Lists, RecentDocs, MRU, SRUM (System Resource Usage Monitor), ActivitiesCache.db (Timeline), Windows Search DB, SCCM client logs.
- Event logs, evtx parsing with EvtxECmd / chainsaw / hayabusa (for rule-based triage).
- Registry forensics with RegRipper, RECmd, Registry Explorer.
- Browser forensics: Chrome/Edge/Firefox history/cookies/cache; BrowsingHistoryView, Hindsight.
- Memory forensics with Volatility 3: `pslist`, `pstree`, `cmdline`, `netscan`, `hivelist`, `malfind`, `hollowfind`, `yarascan`, `dumpfiles`, `filescan`.
- Timeline creation: plaso/log2timeline → super-timeline CSV → Timesketch visualization.
- MacOS artifacts: unified log, TCC.db, FSEvents, XProtect, persistence (LaunchAgents, LoginItems).
- Linux artifacts: bash history (and per-session), /var/log/*, auditd, systemd journal, crontabs, .bash_logout, sudoers, motd scripts.
- Anti-forensics detection: timestomping ($SI vs $FN MACB diffs), file wiping patterns, slack space, steganography indicators.

**LAB:** **DFIR Madness** cases, CyberDefenders labs (Ulfberht, Insider, Reveal, etc.), THM DFIR path.

### 8.6 Malware analysis [GREM] [MAD20] [Practical Malware Analysis book]

- Triage: file type, hashes, imports (PEStudio/DIE), strings (FLOSS for stack strings), entropy, packer ID, YARA scan vs VirusBay / MalwareBazaar.
- Dynamic analysis: Cuckoo, CAPE, ANY.RUN, Joe Sandbox, Hatching Triage.
- Static RE: IDA / Ghidra / Cutter / Binary Ninja; decompiler usage.
- Unpacking basics (UPX, common custom packers; OEP finding).
- Shellcode analysis: scdbg, blob extraction, emulation with Unicorn/Qiling.
- Obfuscation recognition: string encryption, control-flow flattening, JUNK code.
- YARA rule authoring: modules (pe, elf, math, hash), conditions, private rules, performance.
- Sigma for detection from malware TTPs.

### 8.7 Threat hunting [GCTI] [eCTHP] [Palantir's "Pyramid of Pain"]

- Hypothesis-driven: form → query → pivot → conclude → document.
- Structured frameworks: Target-Centric, MITRE TTP Pyramid, Diamond Model pivoting.
- Tools: DeTT&CT (detection-coverage mapping), ATT&CK Navigator.
- IOC management: STIX, TAXII, OpenCTI, MISP.
- Attribution caution — stay TTP-level, don't over-attribute to named actors without multi-source corroboration.

### 8.8 Incident response deep [GCIH] [NIST 800-61r2] [PICERL]

- Full IR playbooks for: ransomware, credential theft, BEC, insider, DDoS, data exfiltration, destructive wipe, AD compromise, cloud compromise.
- Kill chain disruption choices (contain at which stage?).
- Ransomware decision tree: pay or not, backup restore timeline, negotiation tactics, dark-site communication.
- Cloud IR: AWS CloudTrail + GuardDuty + Detective + Security Hub; Azure Sentinel + Defender for Cloud; GCP SCC + Chronicle.
- Tabletop exercises.
- Post-mortem: blameless reviews, action items with owners and deadlines.

### 8.9 Purple team

- Atomic Red Team catalog — run tests, validate detections.
- Caldera / Infection Monkey / APTSimulator — simulated adversary emulation.
- MITRE Evaluations (APT3, APT29, Turla, Wizard Spider) — study reports.
- Collaboration: red team exploits → blue team detects → iterate.

### 8.10 Phase 3B capstone

- Pass **GCIH** or **BTL2**.
- Solve 30 CyberDefenders challenges across PCAP/disk/memory/malware categories.
- Write and publish a Sigma rule pack (10+ rules).
- Build a home SOC: Security Onion + Wazuh + MISP + TheHive; ingest logs; detect simulated attacks.

---

## 9. Phase 3C — Governance / Risk / Compliance (GRC) track

**Target duration:** 9–12 months (but heavy on book learning and policy).
**Certs:** CompTIA Security+ → ISO 27001 Lead Implementer/Auditor → CISA → CRISC → CDPSE → CIPP/E or CIPP/US → (aspirational) CISM at year 3+.

### 9.1 Governance & frameworks [CISM] [CISSP D1] [CCISO]

- Security governance vs security management (distinction matters).
- Board reporting, RACI matrices, steering committees.
- **Frameworks** (be able to implement from scratch):
  - ISO 27001:2022 (10 clauses + Annex A 93 controls).
  - NIST CSF 2.0 (Govern, Identify, Protect, Detect, Respond, Recover — note the new GV pillar added in 2.0).
  - NIST SP 800-53 r5 (20 control families, ~1000 controls).
  - NIST SP 800-171 r3 (CUI protection — 110 requirements).
  - CMMC 2.0 (Level 1/2/3).
  - CIS Controls v8 (18 controls).
  - COBIT 2019 (governance & management objectives).
  - ITIL 4 (service management).
  - SOC 1 / SOC 2 (Trust Services Criteria: Security, Availability, Processing Integrity, Confidentiality, Privacy).
  - PCI-DSS v4.0.2 (12 requirements, customized/defined approach).
  - HITRUST CSF.
  - FedRAMP (Low/Moderate/High; FedRAMP 20x emerging).

### 9.2 Risk management [CRISC] [FAIR] [ISO 27005]

- Risk management process (identify → analyze → evaluate → treat → monitor → communicate).
- Quantitative: ALE / SLE / ARO / EF, Monte Carlo simulations.
- Qualitative: risk matrix, heat maps.
- **FAIR (Factor Analysis of Information Risk)** — the serious quantitative method; learn Open-FAIR certification syllabus.
- Bow-tie analysis.
- Third-party risk: TPRM programs, SIG/SIG-Lite, vendor questionnaires.
- Supply chain risk: SBOM, SLSA, SSDF (NIST SP 800-218).
- Business Impact Analysis: criticality tiers, RPO/RTO/MTO/MTD.
- BCP/DRP: strategies (hot/warm/cold sites, cloud DR, multi-region active-active), testing (tabletop, walkthrough, simulation, parallel, full).

### 9.3 Compliance laws (by region)

- **United States**: HIPAA, HITECH, GLBA, SOX (§302, §404, §409), FISMA, FERPA, COPPA, CCPA/CPRA, Virginia VCDPA, Colorado CPA, Connecticut CTDPA.
- **European Union**: GDPR (principles, lawful bases, DSAR rights, DPIAs, DPO role, adequacy, SCCs), NIS2 Directive, DORA (financial sector operational resilience), Cyber Resilience Act, AI Act.
- **United Kingdom**: UK GDPR, DPA 2018, PECR.
- **India**: IT Act 2000 (+2008 amendment), SPDI Rules 2011, DPDP Act 2023 (data principals, consent managers, significant data fiduciaries), CERT-In Directions 28-April-2022, RBI IT Framework for NBFCs/Banks, SEBI Cybersecurity Framework, IRDAI, NCIIPC Rules for Critical Info Infrastructure, Telecom Cyber Security Rules 2024, DGCA rules for aviation.
- **Other Asia-Pacific**: Singapore PDPA + Cybersecurity Act, Japan APPI, Australia Privacy Act + APPs + Security of Critical Infrastructure Act, PIPL (China), PDPA (Thailand/Malaysia).
- **Payment-card**: PCI-DSS, PIN PTS, PA-DSS/Secure SLC.
- **Healthcare-specific**: HIPAA Privacy/Security/Breach rules in the US; India ABDM/NDHM.

### 9.4 Audit [CISA]

- IS audit lifecycle: planning → risk assessment → control testing → reporting → follow-up.
- Audit evidence: sufficient/relevant/reliable.
- Sampling: judgmental vs statistical (attribute/variables sampling).
- Control testing: inquiry, observation, inspection, reperformance.
- IT General Controls (ITGCs): access, change, operations, backup, SDLC.
- Common deficiencies: segregation of duties violations, privileged access sprawl, stale accounts, missing MFA, weak patching cadence, no backup testing.
- ISO 27001 internal audit + external certification audit (stages 1 and 2).
- SOC 2 audit workflow (management assertion, control design vs operating effectiveness, exceptions).

### 9.5 Privacy [CIPP] [CIPM] [CIPT] [CDPSE]

- PII vs PHI vs sensitive personal data definitions (they differ per regulation).
- Data mapping / ROPA (Record of Processing Activities) for GDPR.
- DPIA / PIA methodology.
- Privacy-by-design (Cavoukian's 7 principles).
- Privacy-enhancing technologies: differential privacy, homomorphic encryption, federated learning, synthetic data.
- Data subject rights and breach notification timelines.
- Cross-border transfers: adequacy decisions, SCCs, BCRs, certifications.

### 9.6 Policy authoring

- Information Security Policy structure.
- Standards (technical implementation details).
- Procedures (step-by-step).
- Guidelines (recommendations).
- Exceptions (documented, time-bound, reviewed).
- Policy library must-haves: Acceptable Use, Access Control, Change Management, Incident Response, BCP/DR, Asset Management, Encryption, Vendor Management, Data Classification, Data Retention, Privacy, Remote Work / BYOD, Clean Desk, Secure Development.

### 9.7 Security program building [CCISO] [CISSP D1/D8]

- Maturity models: NIST CSF tiers (1–4), C2M2, CMMI for Services, BSIMM (for AppSec).
- Program charter, budget justification, KPI / KRI dashboards.
- Security staffing models (hire vs MSSP vs hybrid).
- Security awareness program: training cadence, phishing simulation, metrics (click rate, report rate).
- Metrics that matter: MTTD, MTTR, MTTC, coverage %, patch SLA adherence, phishing resistance, exception count, risk register aging.

### 9.8 Phase 3C capstone

- Run a mock ISO 27001 implementation end-to-end for a fictional company (Statement of Applicability, risk register, policies, procedures).
- Sit **CISA** exam.
- Draft a 50-page Information Security Program document.

---

## 10. Phase 3D — Cloud Security track

**Target duration:** 6–12 months.
**Certs:** (pick a primary cloud) AWS Cloud Practitioner → AWS SAA → AWS Security Specialty; AND **CCSP** or **CCSK** as vendor-neutral; AND **CKS** for K8s specialty; AZ-500 or Google PSE if multi-cloud.

### 10.1 Cloud concepts (shared) [CCSP D1] [CCSK] [CSA CCM]

- Shared-responsibility model (IaaS vs PaaS vs SaaS differences).
- Cloud deployment models: public, private, hybrid, community, multi-cloud.
- Cloud Security Alliance (CSA) Cloud Controls Matrix (CCM), STAR registry.
- Enterprise architecture alignment with cloud: landing zones, CAF (Cloud Adoption Framework).

### 10.2 AWS Security (deep) [AWS Security Specialty]

- **IAM**: users, groups, roles, policies, SCPs, permission boundaries, session policies, IAM Access Analyzer, IAM Identity Center (formerly SSO).
- **Privilege escalation vectors**: IAM:PassRole + EC2:RunInstances / Lambda:CreateFunction / Glue:CreateJob / SageMaker; IAM:CreateAccessKey on other users; IAM:AttachUserPolicy; IAM:UpdateAssumeRolePolicy.
- **KMS**: key types (SSE-S3, SSE-KMS, SSE-C, client-side), key policies, grants, envelope encryption, customer-managed vs AWS-managed.
- **VPC**: subnets, route tables, IGW, NGW, TGW, VPC peering, VPC endpoints (Gateway vs Interface), PrivateLink, VPC flow logs.
- **Network**: security groups (stateful) vs NACLs (stateless), WAF, Shield (Standard / Advanced), CloudFront with OAC.
- **Compute security**: EC2 IMDSv2, Systems Manager, Session Manager (agentless shell), Inspector, SSM Patch Manager.
- **Container security**: ECS task roles, ECR scanning, EKS with IRSA.
- **Data security**: S3 bucket policies, block public access, Object Lock, Glacier Vault Lock, Macie (PII discovery), DataZone.
- **Logging & monitoring**: CloudTrail (management + data events, organization trail, log file integrity), CloudWatch Logs, VPC Flow Logs, WAF logs, Config (resource inventory + compliance rules), Security Hub, GuardDuty, Detective.
- **IR in AWS**: IR playbooks, forensic AMIs, isolation via security groups / NACLs, EBS snapshot analysis, AWS IR Runbooks (aws-incident-response-runbooks repo).

**LAB:** Clear **CloudGoat** (by Rhino Security Labs) all scenarios. Do **flaws.cloud** and **flaws2.cloud**. Solve **Wiz Big IAM Challenge**.

### 10.3 Azure Security [AZ-500] [SC-200/300/400]

- Entra ID (formerly Azure AD): tenants, directories, users, groups, roles, custom roles.
- Conditional Access policies, Identity Protection, PIM (Privileged Identity Management).
- Managed identities vs service principals.
- Azure RBAC scopes: management group → subscription → resource group → resource.
- Azure Key Vault (secrets/keys/certs), managed HSM.
- Network: VNets, NSGs, ASGs, Azure Firewall, Application Gateway with WAF, Front Door, DDoS Protection Standard.
- Defender for Cloud (CSPM + CWPP), Defender for Servers / SQL / Storage / Containers / Key Vault / Resource Manager.
- Sentinel: data connectors, analytics rules, workbooks, playbooks (Logic Apps), Hunting, notebooks.
- Log Analytics workspace, diagnostic settings, activity log.
- **Hybrid attacks via Azure AD Connect** — password hash sync, pass-through auth, seamless SSO; learn dirk-jan's toolkit (ROADtools, AADInternals).

**LAB:** **BlobHunter**, **Stormspotter**, **AzureHound**, and **AzureGoat**.

### 10.4 GCP Security [Professional Cloud Security Engineer]

- IAM: primitive, predefined, custom roles; allow policies vs deny policies; conditions.
- Service account impersonation risks (`iam.serviceAccountTokenCreator`).
- VPC Service Controls, Shared VPC.
- Security Command Center (Standard/Premium/Enterprise).
- Chronicle for SIEM.
- GCP Identity-Aware Proxy, Cloud Armor (WAF+DDoS).

**LAB:** **GCPGoat**, Wiz GCP challenges.

### 10.5 Kubernetes security [CKS] [CKA-prereq]

- Cluster architecture: API server, etcd, scheduler, controller manager, kubelet, kube-proxy, CNI.
- Pod Security Admission (privileged / baseline / restricted) — replaced Pod Security Policies.
- RBAC: roles, rolebindings, clusterroles, clusterrolebindings; verbs (get, list, watch, create, update, patch, delete, deletecollection, escalate, bind).
- Network policies (Calico, Cilium, Antrea).
- Secrets management (Sealed Secrets, External Secrets Operator, Vault).
- Admission controllers: OPA Gatekeeper, Kyverno, Pod Security Admission.
- Runtime security: Falco, Tetragon, Tracee.
- Image security: Trivy, Grype, Syft (SBOM), cosign (signing).
- etcd encryption at rest.
- API server audit logging.
- Classic escapes — see `memory/ctf_cloud_container.md` — hostPath, privileged, docker.sock, CAP_SYS_ADMIN.

**LAB:** **Kubernetes Goat** (all scenarios). **K8s LAN Party** (wiz.io). **kube-hunter** and **peirates** on purposely vulnerable clusters. Pass **Killer Shell CKS simulator** before taking exam.

### 10.6 Cloud-native AppSec / DevSecOps

- CI/CD security: signed commits, protected branches, secret scanning (GitGuardian, trufflehog, gitleaks), SAST (Semgrep, CodeQL, SonarQube), SCA (Snyk, Dependabot, Renovate), DAST (OWASP ZAP, Burp Enterprise), container scanning, IaC scanning (tfsec, checkov, kics, terrascan).
- SLSA levels 1–4, Sigstore (cosign + Rekor + Fulcio).
- SBOMs (SPDX, CycloneDX).
- Supply chain attacks: dependency confusion, typosquatting, compromised maintainer account, pwn-request on `pull_request_target` — see SolarWinds, Codecov, XZ-utils (2024).
- Vault by HashiCorp, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager usage patterns.

### 10.7 Serverless security

- Function isolation boundaries, cold-start data leakage risks.
- Over-permissive execution roles.
- Event injection (S3 → Lambda chains).
- Cost-based DoS.
- Third-party layer/dependency poisoning.

### 10.8 Phase 3D capstone

- Pass **AWS Security Specialty** or **AZ-500** (pick primary cloud).
- Pass **CKS** if your role involves K8s.
- Build an end-to-end CI/CD pipeline with shift-left security gates (SAST, SCA, container scan, IaC scan, signed commits, DAST before prod) on GitHub Actions or GitLab CI.

---

## 11. Phase 3E — Digital Forensics / Incident Response (DFIR)

**Target duration:** 9–12 months.
**Certs:** GCFE → GCFA → GNFA → GREM → CHFI (if resume needs it) → GCTI.

### 11.1 File-system forensics (deep)

- NTFS internals: $MFT structure, resident vs non-resident attributes, $FILE_NAME vs $STANDARD_INFORMATION (timestomping detection), $LogFile / USN Journal, Alternate Data Streams.
- ext4 internals: inode, journal, extents, orphan inodes.
- APFS: snapshots, clones, crypto-rollover.
- FAT32 cluster chains, deleted-entry recovery.
- HFS+ catalog file, resource forks.

### 11.2 Registry forensics (Windows)

- Hives: SAM, SECURITY, SOFTWARE, SYSTEM, NTUSER.DAT, UsrClass.dat, Amcache.hve.
- Key evidence sources:
  - Run keys (persistence).
  - UserAssist (program launch history).
  - MRUList / RecentDocs (file access history).
  - Typed URLs (IE/Edge).
  - AppCompatCache (ShimCache) and AmCache (program execution evidence).
  - Wireless networks (SSIDs joined).
  - USB device history (USBSTOR, MountedDevices, SetupAPI).
  - Trust Records / Protected Storage.
  - BAM/DAM.
  - ShellBags (folder access history).
  - Windows Timeline / ActivitiesCache.

### 11.3 Memory forensics (deep)

- Volatility 3 profiles, symbol tables, autodetect.
- Common plugins: pslist, psscan, pstree, cmdline, dlllist, handles, privs, envars, malfind, hollowfind, yarascan, threads, callbacks, driverirp, modscan, modules, netscan, netstat, ssdt, hashdump, lsadump, cachedump, mimikatz (Volatility plugin).
- Extracting secrets from memory: LSASS, DPAPI master keys, browser creds, TLS keys.
- Bigger tools: Rekall (mostly retired), MemProcFS (live-mount).
- Hibernation files, page files, crash dumps.

### 11.4 Network forensics

- Full-packet capture strategy (retention, privacy, cost trade-offs).
- PCAP analysis at scale with Arkime (formerly Moloch).
- Flow data (NetFlow v5/v9, IPFIX, sFlow).
- TLS decryption strategies: key log (SSLKEYLOGFILE), private-key access, HTTPS interception.
- C2 beacon detection: RITA, AC-Hunter, periodicity analysis.
- DNS exfiltration detection, tunnel traffic patterns.
- Encrypted-traffic analysis without decryption (statistics, JA3/JA4, TLS handshake metadata).

### 11.5 Cloud forensics

- AWS: CloudTrail event analysis, VPC Flow Logs, GuardDuty findings, forensic instance creation from EBS snapshot, memory capture from live instance (LiME).
- Azure: Activity log, diagnostic log, Defender alerts, VM snapshot forensics.
- GCP: Audit logs, VPC flow logs.
- M365: Unified Audit Log (UAL), MailItemsAccessed, role assignment changes.

### 11.6 Malware reverse engineering [GREM]

- Static triage: pe-parse, PEStudio, DIE, FLOSS, capa.
- Dynamic sandbox output reading (Cuckoo, CAPE, ANY.RUN).
- Manual RE methodology with Ghidra/IDA:
  1. ID packer, unpack.
  2. Identify entry point and imports.
  3. Tag crypto primitives (look for T-tables, S-boxes, magic constants).
  4. Identify C2 comms (URLs, IPs, User-Agent).
  5. Identify persistence (Run keys, services, scheduled tasks).
  6. Identify anti-analysis (anti-VM, anti-debug, anti-sandbox).
  7. Extract config blob (many families have encrypted config in resources).
- Family-specific study: Emotet, TrickBot, Qakbot, IcedID, BazarLoader, BumbleBee, Cobalt Strike beacon analysis (common), Mirai variants, Mirai IoT, banking trojans (Zeus lineage), RATs (AgentTesla, AsyncRAT, RemcosRAT, DCRat), ransomware families (LockBit 3.0, BlackCat/ALPHV, Conti, Royal, Play, DragonForce).
- YARA rule authoring for new families.
- Shellcode analysis: SpeakEasy, scdbg, Unicorn.

### 11.7 Threat intelligence [GCTI]

- Levels of CTI: strategic (board), operational (campaigns), tactical (TTPs), technical (IOCs).
- Frameworks: Diamond Model, Kill Chain, MITRE ATT&CK, F3EAD cycle.
- Attribution evidence — multi-source corroboration requirement.
- Threat intel platforms: MISP, OpenCTI, ThreatConnect, Anomali, Recorded Future, Mandiant Advantage, Mandiant/Proofpoint/CrowdStrike reports.
- STIX 2.1 + TAXII 2.1 protocol.
- IOC expiration and decay.
- Adversary emulation planning from TI reports.

### 11.8 Phase 3E capstone

- Pass **GCFA** or **GREM**.
- Solve 50 CyberDefenders cases.
- Reverse a real malware family end-to-end with published write-up.
- Lead a mock IR with a tabletop for your org/school.

---

## 12. Phase 3F — Application / Product Security

**Target duration:** 9–12 months.
**Certs:** CSSLP → OSWE → GWAPT → eWPTX → HTB CWEE → (for AppSec leadership) BSIMM familiarity.

### 12.1 Secure SDLC [CSSLP] [NIST SP 800-218 SSDF] [BSIMM]

- Development lifecycles: waterfall vs agile vs DevOps vs SRE.
- Security activities per phase: training → requirements (misuse cases) → design (threat modeling) → implementation (secure coding, peer review) → verification (SAST, DAST, IAST, pen-testing, manual audit) → release (approval gates) → response (bug bounty, VDP, IR).
- Microsoft SDL, OWASP SAMM, BSIMM.
- Threat modeling methodologies: STRIDE per element, PASTA, LINDDUN (privacy), Trike, VAST.
- Abuse cases / misuse cases.

### 12.2 Secure coding per language

- **Python**: pickle, yaml.safe_load vs yaml.load, eval/exec, subprocess shell=True, f-strings with untrusted input, jinja2 autoescape, Django/Flask ORM usage, bandit scanner.
- **JavaScript / Node.js**: prototype pollution, eval/Function, child_process, yaml.load, deserialization in Express middlewares, express-rate-limit misuse, JWT verify algorithm pitfalls.
- **Java**: deserialization (Java Serial Killer), XXE, SSRF, JNDI injection (Log4Shell!), Spring EL, Expression injection in templating.
- **C/C++**: memory safety — buffer overflows, UAF, double-free, off-by-one; safer alternatives (`strlcpy`, `snprintf`, bounds checking, RAII, smart pointers); use of Rust for new projects.
- **Go**: nil deref, goroutine leaks, path traversal in net/http FileServer, encoding/xml XXE.
- **Rust**: unsafe blocks, logic bugs; memory safety mostly handled by language.
- **PHP**: type juggling (`==` vs `===`), unserialize gadget chains, LFI via wrappers, include() with user input, extract() overwrites.
- **Ruby on Rails**: mass assignment, safe query methods, strong params, `to_yaml` deserialization, reject/accept lists.
- **.NET**: BinaryFormatter (banned), SOAP formatter, ViewState MAC, TypeNameHandling in JSON.NET.
- **Mobile (Kotlin/Swift)**: Keychain/Keystore correctness, URL scheme validation, intent filter exposure.

### 12.3 Application security testing tooling [OSWE] [eWPTX] [GWAPT]

- **SAST**: Semgrep (rules authoring), CodeQL, SonarQube, Checkmarx, Fortify, Veracode.
- **DAST**: Burp Suite Pro, ZAP, Nessus Web App, Tenable Web App Scanning, StackHawk.
- **IAST**: Contrast Security, Invicti (dual-mode).
- **SCA**: Snyk, Dependabot, Renovate, OWASP Dep-Check, Syft.
- **Container**: Trivy, Grype, Clair, Anchore.
- **Secrets**: gitleaks, trufflehog, ggshield.

### 12.4 Deep web topics to master [OSWE exam-focused]

Everything in Phase 2 §6.4 at L3 depth, plus:
- White-box audit workflow — follow user input through the entire codebase.
- Chained vulnerabilities (auth bypass + deserialization → RCE).
- Time-based blind extraction automation scripts.
- WebSocket attacks (hijack, message tampering, CSWSH).
- OAuth deep (PKCE downgrade, chosen-session attacks).
- CORS misconfig exploitation (reflected origin, null origin).
- SameSite cookie bypasses.
- Browser cache attacks (BCA).
- XS-Leaks research (frame-counting, window.length, message events, error-based).
- Content sniffing exploitation (MIME confusion).

### 12.5 API security [OWASP API Top 10] [APISec University]

See `memory/ctf_web_attacks.md` §API Top 10 — drill each OWASP API 2023 risk with 3 hands-on labs.

### 12.6 Bug bounty methodology

- Scoping: in-scope, out-of-scope, valid assets, excluded vulnerabilities.
- Recon scale: asset inventory automation (amass → httpx → nuclei → feedback loop).
- Report quality expectations: clear PoC, impact, remediation suggestion, do not publish before triage.
- Duplicate avoidance: check the program's historical disclosures.
- Program selection: bug-bounty triage reputation, responsiveness, payout reliability.

### 12.7 Phase 3F capstone

- Pass **OSWE** (brutal but career-defining).
- Publish 5 blog posts on specific vulnerability patterns you discovered.
- Submit 10 bug bounty reports (not every one needs to be valid / paid — the practice is the point).

---

## 13. Phase 3G — Specialty tracks (Mobile, IoT/Hardware, ICS/OT, AI/ML)

Shorter profiles — take after main track.

### 13.1 Mobile security [eMAPT] [GMOB] [OffSec OSWP-adjacent for wireless]

Refer to `memory/ctf_mobile_security.md` for the full breakdown. Certs: eMAPT (INE), GMOB (GIAC). Labs: DIVA, InsecureBankv2, iGoat, Pixel/iPhone physical device labs, Corellium (enterprise iOS emulation), Genymotion rooted AVDs with frida-server.

### 13.2 Hardware / IoT security [SANS GICSP] [Offensive IoT Exploitation SEC556]

Refer to `memory/ctf_hardware_iot.md`. Certs: GICSP (ICS), no mainstream hardware cert (learn via Black Hat trainings, Riscure courses, Pentester Academy). Tools: ChipWhisperer-Lite, Bus Pirate, Saleae Logic Analyzer, JTAGulator, HackRF, Proxmark3, Flipper Zero.

### 13.3 ICS/OT security [GICSP] [GRID] [GCIP]

- Unique characteristics: determinism, availability-first (CIA inverted to AIC), decades-long lifecycles, no patching windows.
- Protocols: Modbus, DNP3, IEC 60870-5-104, IEC 61850, S7Comm, EtherNet/IP, BACnet, OPC UA, Profinet, CIP.
- Purdue Model (Level 0–5).
- Dragos, Claroty, Nozomi, Armis — OT monitoring vendors.
- Notable attacks: Stuxnet, Industroyer/CrashOverride, Industroyer 2, Triton/TRISIS, Black Energy, Pipedream/INCONTROLLER.
- Standards: IEC 62443, NERC CIP (electric), NIST SP 800-82 r3 (ICS guide).

### 13.4 AI/ML security — **CyberShishya's signature**

Refer to `memory/ctf_ai_ml_security.md` — the entire memory file. Emerging certs: EC-Council CEH (AI+), HTB COAE (Certified Offensive AI Expert, 7-day practical — fresh 2025), OffSec AI-300 / OSAI+ (2025 announcement), SANS LDR/SEC AI courses (various), ISACA AAISM (AI security management, 2025).

Topics covered comprehensively: Prompt injection (direct, indirect, multimodal), jailbreaking (GCG, DAN, token-smuggling, many-shot), system prompt extraction, insecure output handling, training-data poisoning, supply-chain (pickle models, compromised HF repos), sensitive info disclosure, insecure plugin design, excessive agency, overreliance, model theft, model inversion, membership inference, adversarial examples (FGSM, PGD, Carlini-Wagner, DeepFool), universal adversarial perturbations, backdoor/trojan attacks, RAG poisoning, vector-DB attacks, agent tool abuse, multimodal attacks.

Tools: PyRIT (Microsoft), garak (NVIDIA), promptfoo, Lakera Gandalf for practice.

---

## 14. Phase 4 — Senior practitioner

**Target duration:** 12–18 months.
**Certs:** OSEP → OSWE → GXPN → HTB CAPE → CISSP (once 5-year experience requirement met).

By this phase you're not learning *new* topics as much as *synthesizing* across domains and reaching mastery. Certs here are proof-of-mastery.

### 14.1 CISSP as the synthesis exam [CISSP 8 Domains]

- D1 Security & Risk Management
- D2 Asset Security
- D3 Security Architecture & Engineering (crypto, security models, physical)
- D4 Communication & Network Security
- D5 Identity & Access Management
- D6 Security Assessment & Testing
- D7 Security Operations (IR, BCP/DR, investigations)
- D8 Software Development Security

The CISSP is *managerial* in tone — "think like a manager" heuristic. 5-year experience requirement (or 4 + degree/approved cert). Pass mark is 700/1000 CAT format, 100–150 questions adaptive over up to 3 hours.

### 14.2 OffSec "advanced three" if on offensive track

- **OSEP** — evasion, AD advanced, Windows LPE chains.
- **OSWE** — white-box web exploitation (see Phase 3F).
- **OSED** — Windows exploit dev and shellcoding.

### 14.3 CCSP for cloud seniority

- 6 domains covering cloud architecture, data, platform, application, operations, legal.
- Complementary to CISSP; maps to vendor-neutral cloud governance role.

### 14.4 Senior soft skills

- Leading a pentest team (peer review, mentoring, scoping for teams).
- Leading incident response: commander role, comms, post-mortem facilitation.
- Presenting to executives: single-slide impact storytelling, dollar-figure risk articulation.
- Mentoring juniors.
- Writing compelling bug bounty / pen-test reports at enterprise quality.

### 14.5 Research

- Pick a research focus (memory-safety bugs in a language, cloud API quirks, an AI technique, a specific protocol, a threat actor's evolution). Publish 2 papers / long blog posts / talks per year.

---

## 15. Phase 5 — Principal / Architect / Expert

**Target duration:** 12–24 months.
**Certs:** OSEE (OffSec's hardest, Windows exploit dev), GSE (GIAC Security Expert — 3-prong), CCIE Security, CISSP-ISSAP (architecture concentration), CISSP-ISSEP (engineering concentration).

### 15.1 OSEE [Advanced Windows Exploitation]

- Kernel exploitation (Windows).
- Heap spraying, UAF exploitation, type-confusion exploitation at modern browser / kernel scale.
- Browser exploitation (Chrome/V8 type confusion, IE/Edge DOM).

### 15.2 CCIE Security [Cisco]

- Identity Services Engine (ISE) advanced.
- Firepower Threat Defense policies at scale.
- Multi-site VPN architecture.
- SD-WAN security overlay.
- Cisco security architecture at enterprise scale.

### 15.3 Enterprise security architecture [CISSP-ISSAP]

- Security reference architectures (SABSA, TOGAF adapted).
- Zero Trust architecture (NIST SP 800-207).
- Data-centric security models.
- Identity-first architecture (IGA, IAM, PAM integration).
- Industry-specific architecture patterns (financial services, healthcare, OT).

### 15.4 Original research and publication

- Submit talks to Black Hat, DEF CON, BSides, OWASP AppSec, RSA, USENIX Security, Hack-in-the-Box, c0c0n (India), Nullcon (India), Troopers (EU).
- Publish CVEs, open-source security tools, research papers.
- Build reputation on Twitter/X/Mastodon security community, LinkedIn thought leadership.

---

## 16. Phase 6 — Leadership / CISO

**Target duration:** ongoing.
**Certs:** CISM → CCISO → CISSP-ISSMP → ISO 27001 Lead Auditor → CIPM.

### 16.1 Leadership competencies

- **Program management** — running the security function across budget, people, outcomes.
- **Financial literacy** — TCO, ROI of controls, budget advocacy, vendor negotiation, fraud prevention ROI.
- **Board-level communication** — simplify to 3 numbers, answer "what keeps you up at night" crisply.
- **Regulatory lobbying / engagement** — participate in standards bodies (ISO WG, NIST public comments, national CERTs).
- **Team building and culture** — hiring pipeline, retention, diversity, mentorship programs.
- **Crisis leadership** — war-room chair during incident, external comms, PR coordination, customer outreach, regulator notification, insurance.

### 16.2 Modern CISO-specific topics

- Cyber insurance market (how to buy, how claims work).
- Ransomware negotiation decisions and ethics.
- Software liability (post-CISA 2023 SSD frameworks, EU CRA).
- Nation-state disclosure obligations (US CIRCIA, EU NIS2, India DPDP).
- SEC rules (8-K incident disclosure for public companies in US, 2023+).
- AI governance frameworks (NIST AI RMF, EU AI Act, ISO 42001).

### 16.3 Recommended reading (senior-leadership canon)

- *CISO Desk Reference Guide* (Bill Bonney et al.).
- *Cybersecurity Canon* (annual list curated by Rick Howard).
- *Turn the Ship Around!* (L. David Marquet) — intent-based leadership.
- *The Phoenix Project* and *The Unicorn Project* (Gene Kim et al.) — DevOps-mindset.
- *Measuring and Managing Information Risk: A FAIR Approach* (Jack Freund & Jack Jones).
- *Security Metrics* (Andrew Jaquith).

---

## 17. Per-certification exam-prep summaries

Shortlist of what to know going into each exam **beyond what the unified path teaches**.

### 17.1 CompTIA Security+ SY0-701

- 5 domains: General Security (12%), Threats/Vulnerabilities/Mitigations (22%), Security Architecture (18%), Operations (28%), Program Management & Oversight (20%).
- 90 minutes · ≤90 questions · 750/900 to pass · MCQ + PBQ (Performance-Based Questions).
- Study: Professor Messer videos (free), Jason Dion Udemy practice tests, Darril Gibson Get Certified Get Ahead book.

### 17.2 ISC2 CC

- 5 domains: Security Principles, BC/DR & IR, Access Control, Network Security, Security Ops.
- Free first attempt (ISC2 One Million Certified in Cybersecurity program).
- Very easy if you've done Security+ prep.

### 17.3 CEH v13 (+ AI)

- 20 modules covering full offensive taxonomy.
- 125 MCQ over 4 hours.
- CEH Practical: 20 live challenges over 6 hours (pass = 14+).
- Tends toward memorization of tools + port numbers.

### 17.4 CCNA 200-301

- 6 domains: Fundamentals, Access, IP Connectivity, IP Services, Security Fundamentals, Automation/Programmability.
- 120 minutes, 100+ questions including lab sims.
- Boson ExSim practice is the gold standard.
- Jeremy's IT Lab on YouTube is free and comprehensive.

### 17.5 eJPT v2

- 48-hour exam, 35 questions on a live simulated corporate network.
- Covers: networking, info gathering, footprinting, scanning, enumeration, web attacks, system attacks, wifi attacks (light).
- Unlimited retake.
- Buy the Junior Penetration Tester path on INE.

### 17.6 PNPT (TCM Security)

- 5-day hands-on engagement: OSINT → AD → report → 15-minute debrief.
- AD focus is heavy — Kerberoast/ASREP/PtH/BloodHound core.
- Must deliver professional report.
- Unlimited retakes; strong instructor support culture.

### 17.7 OSCP (PEN-200, 2023+ curriculum)

- 24-hour exam + 24-hour report.
- Network with 3 standalone machines (40 pts combined) + 1 Active Directory set (40 pts) = 100 total, 70 needed.
- AD set must be fully completed for scoring.
- Full report required in 24h post-exam.
- Prep: TJNull's OSCP-like HTB list, proving grounds (OffSec's practice labs), HTB Dante + RastaLabs + Cybernetics.

### 17.8 HTB CPTS

- 7-day hands-on exam + 4-day report.
- More modern than OSCP curriculum (includes modern AD, recent web chains).
- No formal retake penalty beyond exam cost.

### 17.9 OSWE (WEB-300)

- 48-hour exam with 2 web apps requiring RCE.
- White-box code review required.
- Scripting (Python exploit scripts) required.
- Prep: ALL the course exercises, each multiple times.

### 17.10 OSEP (PEN-300)

- 48-hour exam across AD + evasion challenges.
- Custom-coded tooling expected.
- Prep: SpectreOps "Red Team Ops", Zero Point Security CRTO as a bridge.

### 17.11 CISSP

- CAT (computerized adaptive) 100–150 questions, up to 3 hours, 700+/1000.
- Think like a risk manager not an engineer.
- Prep: Official Study Guide (Sybex), Destination Certification MindMap videos, Pete Zerger's cram videos on YouTube, Thor Teaches Udemy, Wiley practice test bank.
- Experience: 5 years full-time in 2+ domains (or 4 years + degree/approved cert).

### 17.12 CCSP

- 6 domains; 3 hours for 125 questions; similar vendor-neutral philosophy to CISSP.
- ISC2 Official Study Guide is essential.

### 17.13 CISA

- 150 MCQ in 4 hours; 450/800 scaled.
- Audit-heavy domain mindset — think like an auditor.
- Study: Hemang Doshi's CISA book + practice Q.

### 17.14 CISM

- 150 MCQ in 4 hours; 450/800 scaled.
- Security management perspective.
- Experience: 5 years in 3+ of 4 job-practice areas.

### 17.15 CRISC

- IT risk focused.
- 150 MCQ in 4 hours.
- Good follow-up to CISA.

### 17.16 GIAC certs (generic)

- 3–4 hours per exam; 3–5 hours reading-heavy study per course day.
- **Open book** (paper indices allowed, laptop-based exam).
- Build a master index: for each 5-day SANS course, you should have a 400-page custom index.

### 17.17 AWS Security Specialty (SCS-C02)

- 65 questions, 170 minutes, 750/1000 pass.
- Heavy on: KMS, IAM, VPC, CloudTrail/Config/GuardDuty, data classification.
- Tutorials Dojo practice tests are essential.
- Stephane Maarek or Adrian Cantrill's courses are excellent.

### 17.18 AZ-500

- 40–60 questions, 120 minutes.
- Heavy on Defender for Cloud, Sentinel, Conditional Access, PIM.
- John Savill's YouTube playlist is the best free resource.

### 17.19 CKS

- 16–20 performance-based tasks in 2 hours, 67% pass.
- Must-read: Kubernetes the Hard Way; Killer Shell simulator × 3 runs before exam day.

---

## 18. CyberShishya platform alignment

How this curriculum maps back to the CyberShishya product:

### 18.1 Learning-path mapping

| This doc phase | CyberShishya learning path (in `memory/ctf_learning_paths.md`) |
|---|---|
| Phase 0 | "Pre-Security 101" + "Complete Beginner CTF" |
| Phase 1 | Continuation of "Complete Beginner CTF" + intro topics |
| Phase 2 | "Junior Pentester" + "SOC L1" (cross-awareness) |
| Phase 3A | "Red Team Operator" + "Active Directory Mastery" |
| Phase 3B | "SOC Analyst L1" + "DFIR Investigator" |
| Phase 3C | New path needed — "GRC Specialist" |
| Phase 3D | "Cloud Security Specialist" |
| Phase 3E | "DFIR Investigator" (deep) |
| Phase 3F | "Bug Bounty Hunter" + "AppSec Engineer" (new) |
| Phase 3G | "Mobile Security" / "Hardware & IoT" / "AI Red Team" |

### 18.2 CTF category coverage

Every cert topic in Phases 0–3 corresponds to existing CTF categories in the taxonomy. Use this document to validate that our challenge library covers the *complete* syllabus — if a syllabus item doesn't map to an existing L1/L2/L3 challenge, the AI Council should generate one.

### 18.3 AI Council prompting

When generating a challenge, the Designer LLM should accept a parameter `target_cert: [OSCP | eJPT | Security+ | ...]` which biases the challenge toward exam-relevant techniques. Architect validates scope fits the cert's style (e.g., OSCP doesn't test exploit dev; Security+ only tests conceptually).

### 18.4 User progress dashboard

The platform's skill radar (see `memory/ctf_formats_scoring.md`) should carry cert-readiness scores: "You're 73% ready for eJPT; 34% ready for OSCP."

### 18.5 Certification-voucher partnerships (business opportunity)

Consider partnerships with CompTIA, EC-Council, ISC2, OffSec, TCM, INE for discounted exam vouchers bundled with CyberShishya Pro subscriptions. Aligns with Indian affordability and retention.

---

## 19. Timeline, budget, and study-hour estimates

### 19.1 Indicative timelines

| Learner profile | Phases 0–1 | Phase 2 | Phase 3 (one track) | Phase 4 | Total to "Senior" |
|---|---|---|---|---|---|
| **Full-time student** (30 h/week study) | 6 months | 3 months | 9 months | 12 months | **30 months** |
| **Working pro** (10–15 h/week) | 9 months | 6 months | 15 months | 18 months | **48 months** |
| **Career switcher boot-camp** (50 h/week) | 3 months | 2 months | 6 months | 9 months | **20 months** |

### 19.2 Cost ranges (USD, rough)

| Phase | Minimum (self-study, free labs) | Mid (certs + paid labs) | Max (formal training) |
|---|---|---|---|
| Phase 0 | $0 (free OS + YouTube) | $0–250 (A+ cost if taken) | $5k+ (boot-camp) |
| Phase 1 | $0 (Professor Messer) | ~$400 (Sec+ exam) | $3k (formal Sec+ class) |
| Phase 2 | ~$20/mo HTB sub | ~$550 (eJPT or PJPT + HTB) | ~$3–5k (PenTest+ prep course) |
| Phase 3A offensive | $400 (labs) | ~$2,400 (OSCP + HTB year) | $5k+ (OSCP bootcamp) |
| Phase 3B defensive | $500 (BTL1/CyberDefenders) | $2k (GCIH bundle) | $8k (SANS FOR508) |
| Phase 3C GRC | $500 (books) | $1,400 (CISA exam) | $3k+ (Hemang / Simplilearn) |
| Phase 3D cloud | $0 (free tiers) | $750 (AWS Sec Specialty) | $2k+ (A Cloud Guru annual) |
| Phase 3E DFIR | $500 | $2k (GCFA) | $8k (SANS FOR500/FOR508) |
| Phase 3F AppSec | $500 (PortSwigger, HTB) | $2,500 (OSWE) | $5k+ |
| Phase 4 | $400 | $3k+ (multi-cert year) | $15k+ |
| Phase 5 | $500+ | $3k+ | $20k (OSEE + CCIE) |
| Phase 6 | $500 (books) | $2k (CISM/CCISO) | $10k (executive ed) |

### 19.3 India-specific adjustments (CyberShishya primary market)

- INR-equivalent cert costs often hurt budgets; prefer subscription-model platforms (HTB ₹1,500/mo, THM ₹1,000/mo, INE ~₹2,400/mo) over single-shot certs for cost efficiency.
- Indian-specific advantages: low cost of compute, strong English skills, huge IT talent pool, government push via CERT-In and MeitY. Indian students can often get INE/TCM student discounts (20–30%).
- Strong Indian cybersec employer ecosystem: TCS, Infosys, Wipro (core), Tech Mahindra; EY/Deloitte/PwC/KPMG (GRC); service providers Rapid7, Mandiant, Kroll; product startups (Lucideus/SecureThings/Kratikal); hyperscalers (AWS Bengaluru, Microsoft Hyderabad). Also pentest boutiques (Cobalt Labs, Appknox, RedHunt Labs, NII Consulting, Payatu, Checkmate Services).

### 19.4 Where to splurge vs save

- **Splurge**: OSCP (career-defining), CISSP (salary bump), CKS (cloud ops premium), SANS if employer pays.
- **Save**: Skip CEH Theory-only (poor ROI). Skip CASP+. Delay CISSP until 5-year experience anyway.
- **Free-tier gold**: Professor Messer, Jeremy's IT Lab, John Savill Azure Playlist, PortSwigger Web Academy, OverTheWire wargames, pwn.college, TryHackMe free rooms (Pre-Security path is fully free).

---

## 20. Resources — books, platforms, communities

### 20.1 Books (canon)

**Foundations**
- *The Web Application Hacker's Handbook 2nd ed.* — Stuttard & Pinto (dated but still the bible for web).
- *Computer Security: Principles and Practice* — Stallings & Brown.
- *Security Engineering (3rd ed.)* — Ross Anderson (free PDF online).

**Pentesting**
- *The Hacker Playbook 3* — Peter Kim.
- *RTFM: Red Team Field Manual v2* — Ben Clark.
- *BTFM: Blue Team Field Manual* — Don Murdoch.
- *Penetration Testing: A Hands-On Introduction to Hacking* — Georgia Weidman.
- *Advanced Penetration Testing* — Wil Allsopp.

**Web / AppSec**
- *Real-World Bug Hunting* — Peter Yaworski.
- *Bug Bounty Bootcamp* — Vickie Li.

**Reverse Engineering / Exploit Dev**
- *Practical Malware Analysis* — Sikorski & Honig.
- *The Shellcoder's Handbook 2nd ed.* — Anley et al.
- *Hacking: The Art of Exploitation 2nd ed.* — Erickson.
- *Practical Reverse Engineering* — Dang et al.
- *Rootkits and Bootkits* — Matrosov et al.

**DFIR**
- *Incident Response & Computer Forensics 3rd ed.* — Luttgens/Pepe/Mandia.
- *The Art of Memory Forensics* — Ligh et al.
- *Applied Incident Response* — Steve Anson.
- *Investigating Windows Systems* — Harlan Carvey.

**Crypto**
- *Cryptography Engineering* — Ferguson, Schneier, Kohno.
- *Serious Cryptography* — Jean-Philippe Aumasson.

**AD / Windows**
- *Active Directory Security* — dedicated paths from Sean Metcalf's adsecurity.org.
- *Pentesting Active Directory Environments* various guides.

**Cloud**
- *AWS Security* — Dylan Shields.
- *Hands-On Security in DevOps* — Tony Hsu.

**Management / CISO**
- *CISO Desk Reference Guide v2* — Bonney, Hayslip, Stamper.
- *The CISO Handbook* — Gentile et al.
- *Measuring and Managing Information Risk (FAIR)* — Freund & Jones.

### 20.2 Platforms

- **HackTheBox** (HTB Labs + Academy + Pro Labs + CPTS/CBBH certs).
- **TryHackMe** (guided rooms, paths, SEC1/PT1/SAL1 certs).
- **pwn.college** (ASU, free, covers fundamentals → advanced).
- **picoCTF + picoGym** (free, beginner-friendly, CMU).
- **PortSwigger Web Security Academy** (free, authoritative for web).
- **CryptoHack + Cryptopals** (crypto ladders).
- **CyberDefenders** (blue team labs).
- **Blue Team Labs Online** (SOC/IR focused).
- **Cybrary** (video courses, mostly free tier).
- **INE / eLearnSecurity** (eJPT/eCPPT/eWPTX paths).
- **TCM Security Academy** (PEH, PNPT, PJPT courses — affordable).
- **Offensive Security Learn One / Learn Fundamentals / Learn Enterprise** (subscription now, access to all OffSec courses).
- **Zero Point Security** (CRTO — great OSEP-adjacent).
- **SpecterOps** (Red Team Ops courses).
- **SANS Cyber Academy** / **SANS Work-Study Program** (free-to-discounted if you TA).
- **OverTheWire** / **UnderTheWire** (free wargames).

### 20.3 Communities

- **r/cybersecurity, r/netsec, r/asknetsec** (Reddit).
- **Infosec Twitter/X** (still active despite platform drama — follow Sean Metcalf, The Hacker News, Hakluke, STÖK, InsiderPhD, Gynvael, Ippsec, TCM, Heath Adams, Tinker Secor).
- **Mastodon infosec.exchange**.
- **Discord servers**: HTB, THM, Cybermentors, DFIR, OffSec community.
- **LinkedIn communities**: ISC2, ISACA, ISSA local chapters.
- **OWASP local chapters** (join, meet monthly, present eventually).
- **Indian communities**: **nullcon**, **c0c0n**, **OWASP India chapters** (Delhi, Bangalore, Hyderabad, Mumbai, Pune), **DEF CON India / DC91X** regional chapters, **BSides Delhi / Ahmedabad / Bengaluru**.

### 20.4 Conferences to target (annual)

| Tier | Conferences |
|---|---|
| Global flagship | DEF CON (Las Vegas), Black Hat USA, RSA Conference, Hack-in-the-Box, Troopers (Heidelberg), OffensiveCon, BSidesSF, USENIX Security, IEEE S&P, NDSS, CCS |
| Regional — Americas | ShmooCon, LayerOne, BSides city editions (NYC, LV, LA, Boston), Grr-Con, ThotCon, DerbyCon (RIP but successor NolaCon) |
| Regional — EU | FIRST conference, CCC (Chaos Communication Congress, Hamburg), Area41 Zurich, NorthSec Montreal (actually Canada, sorry), 44CON London, BruCON Brussels, InsomniHack Geneva |
| Regional — APAC/India | **Nullcon Goa** (9 editions+), **c0c0n Kerala** (17 editions+), **BSides Delhi / Bangalore / Ahmedabad**, **DEFCON India DC91X chapters**, **OWASP AppSec Asia-Pacific**, **nullcon Berlin** (offshoot), **Seasides Goa** (free community edition), **HITB Singapore**, **SyScan** |

### 20.5 Podcasts (passive-learning supplements)

- **Darknet Diaries** (Jack Rhysider) — storytelling.
- **Risky Biz** (Patrick Gray) — weekly industry news.
- **Security Now** (Steve Gibson) — deep-dive explainers.
- **SANS Internet Storm Center** daily Stormcast.
- **CyberWire Daily**.
- **Smashing Security**.
- **Paul's Security Weekly** suite.
- **The Hacker Mind** (Robert Vamosi).
- **Hacking Humans** (social engineering focus).

### 20.6 Newsletters

- **TL;DR Sec** (Clint Gibler, Friday weekly) — the single highest-signal AppSec newsletter.
- **The Hacker News** (daily).
- **Krebs on Security** — long-form investigative.
- **Risky Business newsletter** (paid version bundled with the podcast).
- **CISO Series** podcasts + newsletter.
- **tl;dr digital privacy** (for GRC/privacy angle).
- **Simon Willison's Weblog** — for AI security angle.

---

## Closing note

This document is a **curriculum map**, not a syllabus to be executed verbatim. Each learner's path will detour based on job opportunities, employer training vouchers, personal curiosity, and regional market demand. The *efficiency* of this path lies in **doing each topic only once** (at the earliest phase it appears), **going deeper only when a later phase or cert actually demands it**, and **choosing your track once** after Phase 2 rather than dabbling broadly forever.

The single biggest piece of advice from the combined syllabi: **ship writeups**. Every lab, every machine, every bug bounty — write it down publicly. Your blog is worth more than your LinkedIn profile.

---

*Companion files:*
- [CTF_RESEARCH_INSPIRATION.md](CTF_RESEARCH_INSPIRATION.md) — the CTF challenge universe this curriculum practices in.
- [MARKET_RESEARCH_2026.md](MARKET_RESEARCH_2026.md) — competitive landscape of training platforms.
- [PROJECT_SKILLS_DOCUMENT.md](PROJECT_SKILLS_DOCUMENT.md) — CyberShishya technical architecture.
- `memory/ctf_learning_paths.md` — 14 CyberShishya learning path archetypes.
- `memory/attack_frameworks_mapping.md` — MITRE / OWASP / NICE / CERT-In tagging.
