# CTF Research & Inspiration Document for CyberShishya

## Complete Survey of CTF Platforms, Challenges & Ideas for Building Our Own CTFs

---

## Table of Contents

1. [Major CTF Platforms & What They Offer](#1-major-ctf-platforms--what-they-offer)
2. [Vulnerable Web Applications](#2-vulnerable-web-applications)
3. [Wargames & Progressive Learning](#3-wargames--progressive-learning)
4. [CTF Challenge Categories Deep Dive](#4-ctf-challenge-categories-deep-dive)
5. [Cloud & Container Security CTFs](#5-cloud--container-security-ctfs)
6. [Blockchain & Smart Contract CTFs](#6-blockchain--smart-contract-ctfs)
7. [AI/ML Security CTFs](#7-aiml-security-ctfs)
8. [Mobile Security CTFs](#8-mobile-security-ctfs)
9. [Hardware & IoT CTFs](#9-hardware--iot-ctfs)
10. [Blue Team & DFIR CTFs](#10-blue-team--dfir-ctfs)
11. [CTF Formats & Competition Styles](#11-ctf-formats--competition-styles)
12. [Scoring Systems & Gamification](#12-scoring-systems--gamification)
13. [Challenge Design Best Practices](#13-challenge-design-best-practices)
14. [Open Source CTF Frameworks](#14-open-source-ctf-frameworks)
15. [Challenge Ideas for CyberShishya](#15-challenge-ideas-for-cybershishya)
16. [Implementation Roadmap](#16-implementation-roadmap)

---

## 1. Major CTF Platforms & What They Offer

### 1.1 Hack The Box (HTB)
- **URL:** https://www.hackthebox.com
- **Type:** Machines + Standalone Challenges
- **Categories:** Web, Crypto, Forensics, Reversing, Pwn, OSINT, Hardware, Mobile, Misc, Stego
- **What to Learn:**
  - Realistic vulnerable machines that mirror real-world scenarios
  - Difficulty rating: Easy, Medium, Hard, Insane
  - Retired machines with community writeups
  - Seasonal/themed challenge releases
  - "Starting Point" guided track for beginners
  - Pro Labs: multi-machine enterprise environments
- **Inspiration for CyberShishya:**
  - Machine-based challenges with full attack chains (recon -> exploit -> privesc -> root)
  - Challenge retirement system with writeup release
  - Difficulty-based filtering and user skill tracking

### 1.2 TryHackMe (THM)
- **URL:** https://tryhackme.com
- **Type:** Guided Rooms + Learning Paths
- **Categories:** Web, Network, Crypto, Linux, Windows, Forensics, Malware Analysis
- **What to Learn:**
  - Step-by-step guided rooms with questions at each step
  - Learning paths: "Complete Beginner," "Offensive Pentesting," "Cyber Defense," "Red Teaming"
  - Browser-based AttackBox (no local setup needed)
  - Task-based progression within each room
  - Streak system & badges
- **Inspiration for CyberShishya:**
  - Question-answer format within challenges (not just flag submission)
  - Pre-built learning paths with sequential room ordering
  - Guided walkthrough mode for beginners
  - Browser-based lab access

### 1.3 picoCTF
- **URL:** https://picoctf.org
- **Type:** Jeopardy-style CTF (education-focused)
- **Categories:** General Skills, Cryptography, Web Exploitation, Forensics, Reverse Engineering, Binary Exploitation
- **Created by:** Carnegie Mellon University
- **What to Learn:**
  - Progressive difficulty within each category
  - Yearly competitions with archived challenges
  - picoGym: permanent practice environment
  - Storyline-based challenges
  - Hints available (with point deduction)
  - Excellent for absolute beginners
- **Inspiration for CyberShishya:**
  - "General Skills" category for teaching basics (Linux, encoding, scripting)
  - Storyline integration into challenges
  - Permanent practice gym alongside seasonal competitions
  - Age/skill-appropriate difficulty progression

### 1.4 RingZer0 CTF
- **URL:** https://ringzer0ctf.com
- **Type:** Jeopardy-style (400+ challenges)
- **Categories:** Cryptography, Jail Escaping, Malware Analysis, SQL Injection, Shellcoding, Steganography, JavaScript, SysAdmin Linux, ELF Crackmes, Forensics, Exotic Data Storage, Coding, Networking
- **Inspiration for CyberShishya:**
  - "Jail Escaping" category (sandbox breakouts)
  - "SysAdmin Linux" challenges (real-world ops skills)
  - "Coding" challenges (write scripts to solve problems)
  - 400+ challenges show scale is achievable

### 1.5 Root-Me
- **URL:** https://www.root-me.org
- **Type:** Jeopardy-style (500+ challenges)
- **Categories:** Web Server, Web Client, App System, App Script, Cracking, Cryptanalysis, Forensic, Network, Programming, Realist, Steganography
- **Inspiration for CyberShishya:**
  - Split of "Web Server" vs "Web Client" attacks
  - "Realist" category (full realistic scenarios)
  - "Programming" challenges (automate to solve)
  - "App Script" (Python, Bash, PowerShell exploitation)

### 1.6 CyberTalents
- **URL:** https://cybertalents.com
- **Type:** Jeopardy + Machines
- **Categories:** Web Security, Network Security, Digital Forensics, Malware Reverse Engineering, Cryptography, General Information
- **Inspiration for CyberShishya:**
  - National-level CTF competitions
  - Talent assessment and ranking
  - Corporate training integration

### 1.7 MetaCTF
- **URL:** https://metactf.com
- **Type:** Training Platform + CTF Events
- **Features:** 400+ labs, mock networks, team-based simulations
- **Inspiration for CyberShishya:**
  - Entry-level to experienced progression
  - Team-based simulation environments
  - Corporate security training model

---

## 2. Vulnerable Web Applications

### 2.1 OWASP Juice Shop
- **URL:** https://owasp.org/www-project-juice-shop/
- **GitHub:** https://github.com/juice-shop/juice-shop
- **Type:** Intentionally vulnerable modern web app (Node.js/Angular)
- **Difficulty Levels:** 1-star to 6-star
- **Challenge Categories:**
  - Injection (SQL, NoSQL, XSS, XXE)
  - Broken Authentication
  - Sensitive Data Exposure
  - Broken Access Control (IDOR, privilege escalation)
  - Security Misconfiguration
  - Cross-Site Scripting (Reflected, Stored, DOM-based)
  - Insecure Deserialization
  - Vulnerable Components
  - Security through Obscurity
  - Race Conditions
  - Improper Input Validation
  - Broken Anti-Automation
  - Cryptographic Issues
  - Unvalidated Redirects
- **Key Feature:** Built-in CTF mode with flag codes
- **Inspiration for CyberShishya:**
  - Maps challenges directly to OWASP Top 10
  - 100+ challenges in a single app
  - Score Board auto-discovery challenge
  - Multi-language support
  - Companion guide with hints at multiple levels

### 2.2 DVWA (Damn Vulnerable Web Application)
- **URL:** https://github.com/digininja/DVWA
- **Type:** PHP/MariaDB vulnerable web app
- **Challenge Categories:**
  - Brute Force
  - Command Injection
  - CSRF (Cross-Site Request Forgery)
  - File Inclusion (LFI/RFI)
  - File Upload
  - Insecure Captcha
  - SQL Injection (Regular + Blind)
  - Weak Session IDs
  - XSS (Reflected, Stored, DOM-based)
  - CSP Bypass
  - JavaScript Attacks
- **Difficulty Levels:** Low, Medium, High, Impossible
- **Inspiration for CyberShishya:**
  - 4-tier difficulty per vulnerability (same vuln, increasing defenses)
  - "Impossible" level shows secure implementation
  - Source code visible at each difficulty level
  - Perfect teaching model: "here's vulnerable, here's patched"

### 2.3 WebGoat (OWASP)
- **URL:** https://owasp.org/www-project-webgoat/
- **Type:** Deliberately insecure Java web application
- **Categories:** Injection, Authentication Flaws, Cross-Site Scripting, Access Control, Crypto, Request Forgeries, Client Side, Server Side
- **Inspiration for CyberShishya:**
  - Lesson-based format (each vulnerability is a lesson)
  - Interactive tutorials with embedded challenges

### 2.4 HackTheBox Web Challenges
- **Categories of web challenges on HTB:**
  - SQL Injection (Union, Blind, Time-based, Error-based)
  - Server-Side Template Injection (SSTI)
  - Server-Side Request Forgery (SSRF)
  - XML External Entity (XXE)
  - Local/Remote File Inclusion (LFI/RFI)
  - Insecure Direct Object Reference (IDOR)
  - JWT Token Manipulation
  - GraphQL Exploitation
  - WebSocket Attacks
  - OAuth Misconfigurations
  - Prototype Pollution
  - Path Traversal
  - Deserialization Attacks

---

## 3. Wargames & Progressive Learning

### 3.1 OverTheWire
- **URL:** https://overthewire.org/wargames/
- **Format:** SSH-based progressive levels

#### Bandit (34 levels) - Linux Basics
- Reading files, hidden files, spaces in filenames
- File types, find command, grep
- SSH keys, networking basics
- Cron jobs, git, shell escaping
- **Inspiration:** Perfect model for "Linux Fundamentals" learning path

#### Natas (34 levels) - Web Security
- View source code, HTTP headers
- Directory traversal, authentication bypass
- PHP type juggling, command injection
- SQL injection, session manipulation
- File upload bypass, race conditions
- **Inspiration:** Progressive web security curriculum

#### Leviathan - Unix Security
- SUID exploitation, ltrace, reverse engineering
- **Inspiration:** Unix privilege escalation training

#### Krypton - Cryptography
- Caesar cipher, frequency analysis, Vigenere
- **Inspiration:** Progressive crypto challenges

#### Narnia - Binary Exploitation
- Buffer overflows, format strings, shellcode
- **Inspiration:** Beginner binary exploitation path

### 3.2 UnderTheWire
- **URL:** https://underthewire.tech
- **Format:** PowerShell-based wargames
- **Games:** Century, Cyborg, Groot, Oracle, Trebek
- **Inspiration:** Windows/PowerShell equivalent of OverTheWire

### 3.3 Microcorruption
- **URL:** https://microcorruption.com
- **Type:** Embedded security CTF
- **Concept:** Debug a lock's firmware to bypass it
- **Inspiration:** Unique embedded systems challenge format

---

## 4. CTF Challenge Categories Deep Dive

### 4.1 Web Exploitation

#### Beginner Challenges
| Challenge Idea | Vulnerability | Difficulty |
|---------------|---------------|-----------|
| Login Bypass | SQL Injection (basic `' OR 1=1--`) | L1 |
| Cookie Monster | Cookie manipulation | L1 |
| Hidden Pages | robots.txt / directory enumeration | L1 |
| Comment Spy | HTML source code inspection | L1 |
| Header Hunter | HTTP header analysis | L1 |
| Encoding Mystery | Base64/URL encoded data | L1 |

#### Intermediate Challenges
| Challenge Idea | Vulnerability | Difficulty |
|---------------|---------------|-----------|
| Blind SQL | Blind SQL Injection (boolean-based) | L2 |
| Template Trap | Server-Side Template Injection (SSTI) | L2 |
| SSRF Surfer | Server-Side Request Forgery | L2 |
| JWT Juggler | JWT token manipulation/forgery | L2 |
| Upload Warrior | File upload with filter bypass | L2 |
| XSS Injector | Stored/Reflected XSS with filter evasion | L2 |
| IDOR Explorer | Insecure Direct Object Reference | L2 |
| CSRF Rider | Cross-Site Request Forgery | L2 |
| Path Walker | Directory/Path Traversal | L2 |
| Session Hijack | Weak session management | L2 |

#### Advanced Challenges
| Challenge Idea | Vulnerability | Difficulty |
|---------------|---------------|-----------|
| Deserialization | Insecure deserialization (PHP/Java/Python) | L3 |
| Race Condition | Time-of-check to time-of-use (TOCTOU) | L3 |
| XXE Master | XML External Entity with OOB exfil | L3 |
| Prototype Pollution | JavaScript prototype chain attack | L3 |
| OAuth Breaker | OAuth flow manipulation | L3 |
| WebSocket Hacker | WebSocket message tampering | L3 |
| GraphQL Spy | GraphQL introspection & injection | L3 |
| Cache Poison | Web cache poisoning | L3 |
| HTTP Smuggling | Request smuggling (CL.TE / TE.CL) | L3 |
| Type Juggling | PHP loose comparison bypass | L3 |

### 4.2 Cryptography

#### Beginner Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Caesar Shift | Caesar cipher decode | L1 |
| Base Jumper | Base64/Base32/Hex decoding chain | L1 |
| ROT13 Roller | ROT13 and variants | L1 |
| XOR Starter | Single-byte XOR | L1 |
| Hash Cracker | MD5/SHA1 hash lookup | L1 |
| Morse Decoder | Morse code translation | L1 |

#### Intermediate Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Vigenere Vault | Vigenere cipher with key analysis | L2 |
| RSA Rookie | RSA with small exponent (e=3) | L2 |
| AES-ECB Penguin | ECB mode pattern detection | L2 |
| XOR Multi | Multi-byte XOR with frequency analysis | L2 |
| Hash Length Ext | Hash length extension attack | L2 |
| Substitution | Substitution cipher frequency analysis | L2 |
| Padding Oracle | CBC padding oracle attack | L2 |

#### Advanced Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| RSA Wiener | Wiener's attack on small d | L3 |
| RSA Hastad | Hastad's broadcast attack | L3 |
| AES-CBC Flip | CBC bit-flipping attack | L3 |
| Diffie-Hellman | Small subgroup attack | L3 |
| Elliptic Curve | ECC with weak parameters | L3 |
| Bleichenbacher | RSA PKCS#1 v1.5 padding attack | L3 |

### 4.3 Forensics

#### Beginner Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Meta Sleuth | Image EXIF metadata extraction | L1 |
| File Carver | Recover files from disk image | L1 |
| Hidden in Plain | Steganography (basic LSB) | L1 |
| String Search | strings command on binary | L1 |
| Hex Editor | Find flag in hex dump | L1 |
| File Magic | Identify file by magic bytes | L1 |

#### Intermediate Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Packet Sniffer | PCAP analysis with Wireshark | L2 |
| Memory Dump | Volatility memory forensics | L2 |
| Registry Dig | Windows registry analysis | L2 |
| Log Analyzer | Web server log analysis | L2 |
| Disk Detective | Filesystem forensics (ext4/NTFS) | L2 |
| Email Forensics | Email header analysis & attachment extraction | L2 |
| Audio Stego | Spectrogram/audio steganography | L2 |
| PDF Secrets | Hidden data in PDF files | L2 |

#### Advanced Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Traffic Decrypt | Decrypt TLS traffic with key | L3 |
| Malware Triage | Basic malware analysis | L3 |
| Timeline Builder | Full incident timeline reconstruction | L3 |
| Anti-Forensics | Detect and recover wiped data | L3 |
| Network Covert | Detect covert channel in network traffic | L3 |
| Steganography Chain | Multi-layer steganography | L3 |

### 4.4 Reverse Engineering

#### Beginner Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| String Finder | Find hardcoded strings in binary | L1 |
| Simple Crackme | Basic password check reversal | L1 |
| Python Decompile | Decompile .pyc file | L1 |
| JavaScript Deobf | Deobfuscate JavaScript | L1 |
| .NET Reversing | Decompile C# application | L1 |

#### Intermediate Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Assembly Puzzle | Read x86 assembly to find flag | L2 |
| Anti-Debug | Bypass anti-debugging checks | L2 |
| Packer Unpacker | Unpack UPX or custom packer | L2 |
| Algorithm Reverse | Reverse custom encryption algorithm | L2 |
| Dynamic Analysis | Use GDB/x64dbg to trace execution | L2 |

#### Advanced Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| VM Crackme | Custom VM bytecode reversal | L3 |
| Obfuscated Binary | Heavily obfuscated binary analysis | L3 |
| Firmware Extract | Extract and analyze firmware image | L3 |
| Kernel Module | Reverse a Linux kernel module | L3 |
| Multi-Stage | Multi-stage loader/dropper analysis | L3 |

### 4.5 Binary Exploitation (Pwn)

#### Beginner Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Buffer 101 | Basic stack buffer overflow | L1 |
| Format String | Format string read | L1 |
| Integer Overflow | Integer overflow/underflow | L1 |
| Gets Danger | Use of gets() vulnerability | L1 |

#### Intermediate Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Ret2Win | Return to specific function | L2 |
| Shellcode Inject | Inject and execute shellcode | L2 |
| ROP Chain | Return-Oriented Programming (basic) | L2 |
| GOT Overwrite | Global Offset Table overwrite | L2 |
| Heap Overflow | Basic heap exploitation | L2 |
| PIE Bypass | Position Independent Executable leak | L2 |

#### Advanced Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Ret2Libc | Return-to-libc with ASLR bypass | L3 |
| Use After Free | Use-after-free exploitation | L3 |
| Tcache Poison | Tcache poisoning attack | L3 |
| Kernel Pwn | Linux kernel exploitation | L3 |
| SROP | Sigreturn-Oriented Programming | L3 |
| House of Force | Heap exploitation technique | L3 |

### 4.6 Network Security

#### Beginner Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Port Scanner | Identify open ports/services | L1 |
| DNS Lookup | DNS enumeration and zone transfer | L1 |
| FTP Anonymous | Anonymous FTP access | L1 |
| Ping Sweep | Network host discovery | L1 |
| Banner Grab | Service version identification | L1 |

#### Intermediate Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| PCAP Detective | Analyze network capture for credentials | L2 |
| ARP Spoof | ARP spoofing detection/exploitation | L2 |
| MITM Attack | Man-in-the-Middle scenario | L2 |
| WiFi Cracker | WPA2 handshake cracking | L2 |
| SNMP Walk | SNMP enumeration attack | L2 |
| SSH Tunnel | SSH tunneling / port forwarding | L2 |

#### Advanced Challenges
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| VPN Exploit | VPN misconfiguration exploitation | L3 |
| Protocol Abuse | Custom protocol reverse engineering | L3 |
| Covert Channel | DNS/ICMP covert data exfiltration | L3 |
| BGP Hijack | BGP hijacking simulation | L3 |
| IDS Evasion | Intrusion detection bypass techniques | L3 |

### 4.7 OSINT (Open Source Intelligence)

#### Challenge Ideas
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Username Hunter | Find accounts across platforms | L1 |
| Email OSINT | Extract info from email address | L1 |
| Geolocation | Identify location from photo | L2 |
| Domain Recon | Whois, DNS, subdomain enum | L2 |
| Social Engineering | Gather intel from social media | L2 |
| Wayback Machine | Find deleted content via archives | L2 |
| Dark Web Intel | Tor hidden service investigation | L3 |
| Cryptocurrency | Blockchain transaction tracing | L3 |

### 4.8 Miscellaneous / Programming

#### Challenge Ideas
| Challenge Idea | Concept | Difficulty |
|---------------|---------|-----------|
| Regex Master | Craft regex to match patterns | L1 |
| Script Kiddie | Write script to solve math challenge | L1 |
| QR Decoder | Decode damaged/modified QR codes | L1 |
| Race Script | Automate rapid requests | L2 |
| Jail Break | Escape restricted shell/sandbox | L2 |
| Blockchain 101 | Read a smart contract to find flag | L2 |
| Custom Protocol | Implement custom protocol client | L3 |
| Side Channel | Timing side-channel attack | L3 |

### 4.9 Privilege Escalation

#### Linux Privesc Challenges
| Challenge Idea | Vector | Difficulty |
|---------------|--------|-----------|
| SUID Explorer | SUID binary exploitation | L1 |
| Sudo Abuse | sudo misconfigurations | L1 |
| Cron Job Hijack | Writable cron scripts | L2 |
| Kernel Exploit | Kernel vulnerability exploitation | L2 |
| Path Injection | PATH environment variable abuse | L2 |
| Capabilities | Linux capabilities exploitation | L2 |
| Docker Escape | Container escape to host | L3 |
| Wildcard Injection | Tar/rsync wildcard exploitation | L3 |

#### Windows Privesc Challenges
| Challenge Idea | Vector | Difficulty |
|---------------|--------|-----------|
| Service Abuse | Writable service binary path | L2 |
| Token Imperson | Token impersonation (Potato attacks) | L2 |
| Registry Perms | Weak registry permissions | L2 |
| AlwaysInstall | AlwaysInstallElevated exploit | L2 |
| PrintSpooler | Print Spooler exploitation | L3 |
| Kerberoasting | Kerberos ticket extraction | L3 |

---

## 5. Cloud & Container Security CTFs

### 5.1 Wiz CTF Challenges
- **URL:** https://www.wiz.io/ctf
- **Challenges:**
  - **The Big IAM Challenge** - 6 steps focusing on AWS IAM misconfigurations
  - **EKS Cluster Games** - 5 scenarios focusing on Amazon EKS vulnerabilities
  - **K8s LAN Party** - 5 scenarios on Kubernetes networking misconfigurations
- **Inspiration for CyberShishya:**
  - Cloud-specific CTF category
  - IAM permission escalation challenges
  - Kubernetes RBAC misconfiguration scenarios
  - Container escape challenges

### 5.2 Cloud Security Challenge Ideas
| Challenge Idea | Platform | Difficulty |
|---------------|----------|-----------|
| S3 Bucket Leak | AWS S3 misconfiguration | L1 |
| IAM Escalation | AWS IAM privilege escalation | L2 |
| Lambda Injection | Serverless function injection | L2 |
| Container Escape | Docker privilege escalation | L2 |
| K8s RBAC Bypass | Kubernetes RBAC exploitation | L3 |
| IMDS Attack | Cloud metadata service abuse | L2 |
| Terraform Secrets | Secrets in IaC templates | L1 |
| ECR Image Poison | Container registry manipulation | L3 |

### 5.3 Resources
- **CloudGoat** (Rhino Security Labs) - AWS exploitation scenarios
- **AWSGoat** - Deliberately vulnerable AWS infrastructure
- **GCPGoat** - GCP misconfiguration practice
- **Kubernetes Goat** - Interactive Kubernetes security learning
- **kCTF** (Google) - Kubernetes-based CTF infrastructure

---

## 6. Blockchain & Smart Contract CTFs

### 6.1 Major Platforms

#### Ethernaut (OpenZeppelin)
- **URL:** https://ethernaut.openzeppelin.com
- **Challenges:** 30+ levels of increasing difficulty
- **Topics:** Fallback functions, ownership hijack, reentrancy, integer overflow, delegation, force-send Ether, vault cracking, token manipulation, privacy, elevator, re-entrancy, Denial of Service
- **Inspiration:** Beginner-friendly blockchain security curriculum

#### Damn Vulnerable DeFi
- **URL:** https://www.damnvulnerabledefi.xyz
- **Challenges:** 13+ DeFi exploit scenarios
- **Topics:** Flash loans, price manipulation, governance attacks, lending pool exploits, reward manipulation, compromised oracles
- **Inspiration:** Advanced DeFi security challenges

#### Capture the Ether
- **URL:** https://capturetheether.com
- **Topics:** Math, accounts, tokens, lotteries, miscellaneous
- **Inspiration:** Beginner blockchain security CTF

### 6.2 Challenge Ideas for CyberShishya
| Challenge Idea | Vulnerability | Difficulty |
|---------------|---------------|-----------|
| Reentrancy 101 | Reentrancy attack | L2 |
| Integer Overflow | SafeMath missing | L1 |
| Self Destruct | selfdestruct() force send | L2 |
| tx.origin Phish | tx.origin authentication | L2 |
| Flash Loan Attack | Price oracle manipulation | L3 |
| Front Running | Transaction ordering exploit | L3 |

---

## 7. AI/ML Security CTFs

### 7.1 Emerging Category (2025-2026)

This is the newest and fastest-growing CTF category. Key platforms:

- **HTB Offensive AI Security CTF Pack** - Red team training for AI systems
- **8kSec AI Security Labs** - AI security challenges
- **OWASP LLM Top 10** - Framework for AI security challenges

### 7.2 Challenge Ideas for CyberShishya
| Challenge Idea | Attack Type | Difficulty |
|---------------|------------|-----------|
| Prompt Escape | Direct prompt injection | L1 |
| System Prompt Leak | Extract system prompt | L1 |
| Jailbreak Artist | Bypass LLM safety filters | L2 |
| Data Exfiltration | Indirect prompt injection | L2 |
| Model Inversion | Extract training data | L3 |
| Adversarial Image | Misclassify image via perturbation | L3 |
| Poisoned Pipeline | ML supply chain attack | L3 |
| Multimodal Attack | Cross-modal prompt injection | L3 |

### 7.3 OWASP LLM Top 10 Mapping
| OWASP LLM Risk | CTF Challenge Type |
|----------------|-------------------|
| LLM01: Prompt Injection | Direct/Indirect injection challenges |
| LLM02: Insecure Output | Output parsing exploitation |
| LLM03: Training Data Poisoning | Data poisoning simulation |
| LLM04: Model Denial of Service | Resource exhaustion attacks |
| LLM05: Supply Chain | Vulnerable model/plugin challenges |
| LLM06: Sensitive Information | Data leakage extraction |
| LLM07: Insecure Plugin Design | Plugin exploitation |
| LLM08: Excessive Agency | Unauthorized action execution |
| LLM09: Overreliance | Decision manipulation |
| LLM10: Model Theft | Model extraction attacks |

---

## 8. Mobile Security CTFs

### 8.1 Platforms
- **DIVA** (Damn Insecure and Vulnerable App) - Android
- **InsecureBankv2** - Android banking app
- **OWASP iGoat** - iOS vulnerable app
- **KGB Messenger** - Android reverse engineering CTF
- **8kSec Battlegrounds** - Android (10 labs) + iOS (11 labs)

### 8.2 Challenge Categories
| Category | Examples |
|----------|---------|
| APK Reverse Engineering | Decompile, find hardcoded secrets |
| Insecure Data Storage | SharedPreferences, SQLite, logs |
| SSL Pinning Bypass | Certificate pinning bypass with Frida |
| Root/Jailbreak Detection | Bypass root detection mechanisms |
| Intent Exploitation | Android intent manipulation |
| Webview Attacks | JavaScript bridge exploitation |
| Binary Analysis | ARM reverse engineering |
| Dynamic Instrumentation | Frida hooking challenges |

---

## 9. Hardware & IoT CTFs

### 9.1 Platforms
- **Ph0wn** - Smart device security CTF (connected weather stations, IP webcams)
- **Microcorruption** - Embedded security CTF
- **CSAW Embedded Security Challenge**
- **Riscure Hack Me** - Hardware CTF series

### 9.2 Challenge Categories
| Category | Examples |
|----------|---------|
| UART Analysis | Extract data from UART interface |
| JTAG Debugging | Access debug interfaces |
| Firmware Extraction | Dump and analyze firmware |
| Side-Channel | Power analysis, timing attacks |
| Radio Frequency | SDR signal decoding, replay attacks |
| Bluetooth LE | BLE sniffing and exploitation |
| IoT Protocol | MQTT, CoAP protocol exploitation |

### 9.3 IoT-Specific Vulnerable Platforms
- **IoTGoat** - Deliberately insecure firmware (OpenWrt-based)
- **DVID** (Damn Vulnerable IoT Device)
- **Damn Vulnerable Router Firmware (DVRF)**

---

## 10. Blue Team & DFIR CTFs

### 10.1 CyberDefenders
- **URL:** https://cyberdefenders.org
- **Focus:** Blue team, SOC analyst, threat hunting, DFIR
- **Challenge Types:**
  - Network forensics (PCAP analysis)
  - Memory forensics (Volatility)
  - Disk forensics
  - Malware analysis
  - Log analysis (SIEM)
  - Cloud incident response (AWS CloudTrail, GuardDuty)
  - Threat hunting
- **Inspiration for CyberShishya:**
  - Add "Blue Team" category alongside offensive challenges
  - Incident response scenarios
  - SOC analyst training challenges

### 10.2 Blue Team Labs Online
- **URL:** https://blueteamlabs.online
- **Focus:** SOC, incident response, forensics, threat intelligence
- **Inspiration:** Investigation-style challenges with evidence analysis

### 10.3 SANS Holiday Hack Challenge (KringleCon)
- **URL:** https://holidayhackchallenge.com
- **Unique Features:**
  - Story-driven adventure (navigate virtual world)
  - Mix of offense and defense challenges
  - Web hacking, curl/PowerShell, hardware hacking, mobile RE, SOC/SIEM, ransomware
  - Play-through mode (skip and come back)
  - Annual themed event (21+ years running)
- **Inspiration for CyberShishya:**
  - Narrative-driven challenge progression
  - Mix of offensive and defensive categories
  - Annual themed events / seasonal challenges

### 10.4 Blue Team Challenge Ideas
| Challenge Idea | Skill | Difficulty |
|---------------|-------|-----------|
| Log Parser | Analyze Apache/Nginx logs for attacks | L1 |
| Alert Triage | SOC alert analysis and classification | L1 |
| PCAP Hunter | Find IOCs in network capture | L2 |
| Memory Forensics | Analyze RAM dump with Volatility | L2 |
| Malware Sandbox | Analyze malware behavior report | L2 |
| Incident Report | Build incident timeline from artifacts | L3 |
| Threat Intel | Map IOCs to MITRE ATT&CK | L3 |
| YARA Writer | Write YARA rules to detect malware | L3 |

---

## 11. CTF Formats & Competition Styles

### 11.1 Jeopardy Style (Current CyberShishya format)
- Individual challenges organized by category
- Each challenge has a flag to submit
- Points awarded per challenge
- Most common format for training platforms
- **Best for:** Learning, individual practice, education

### 11.2 Attack/Defense (A/D)
- Teams given identical vulnerable services
- Attack other teams while defending own services
- Flags rotate on ticks (intervals)
- Points for: attacking, defending, service uptime
- **Best for:** Advanced team competitions
- **Inspiration:** Could add team-vs-team mode

### 11.3 King of the Hill (KotH)
- Compete for best solution in timed rounds
- Control a target system, defend against others
- Real-time scoreboard updates
- **Best for:** Competitive events
- **Inspiration:** Add competitive mode where users race to solve

### 11.4 Boot2Root
- Full machine compromise challenges
- Recon → Initial access → Privilege escalation → Root flag
- Multiple attack paths possible
- **Examples:** VulnHub machines, HTB machines
- **Inspiration:** Add machine-style challenges with multiple flags (user + root)

### 11.5 Scenario-Based / Realistic
- Multi-step real-world scenarios
- Combine multiple vulnerability types
- Often involve investigation + exploitation
- **Examples:** Root-Me "Realist" category
- **Inspiration:** Create storyline-driven multi-step challenges

---

## 12. Scoring Systems & Gamification

### 12.1 Static Scoring
- Fixed points per challenge (current CyberShishya: L1=100, L2=200, L3=300)
- Simple and predictable
- **Con:** Doesn't adapt to actual difficulty

### 12.2 Dynamic Scoring (Recommended Addition)
- Challenge value decreases as more people solve it
- Formula: `value = max(min_points, initial_points * decay_factor ^ solve_count)`
- **CTFd implementation:** Starts at max value, decays to minimum based on solve count
- **Benefits:** Auto-balances difficulty, rewards early solvers
- **Inspiration:** Implement for CyberShishya alongside static scoring

### 12.3 Advanced Scoring Ideas from Research
| Feature | Description | Source Platform |
|---------|------------|----------------|
| First Blood Bonus | Extra points for first solver | Multiple CTFs |
| Time Bonus | Points decrease over time | Google CTF |
| Hint Penalty | Points deducted for using hints | picoCTF |
| Streak Multiplier | Bonus for consecutive solves | TryHackMe |
| Category Mastery | Bonus for completing all in category | Custom |
| Speed Run | Time-limited challenge mode | HackTheBox |
| Partial Scoring | Points for intermediate steps | Some CTFs |
| Peer Review Bonus | Points for writing writeups | CTFd extension |

### 12.4 Gamification Elements from Other Platforms
| Element | Platform | Description |
|---------|----------|-------------|
| Ranks/Titles | HTB | Hacker, Pro Hacker, Elite, Guru, Omniscient |
| Badges | TryHackMe | Achievement-based badges |
| Streaks | TryHackMe | Daily login/solve streaks |
| Skill Radar | HTB | Visual skill chart per category |
| Leaderboard Seasons | Multiple | Monthly/seasonal resets |
| Team Rankings | CTFtime | Team-based scoring |
| Challenge Writeups | HTB | Write and share solutions |
| Endorsements | HTB | Community respect system |
| Certifications | HTB/THM | Completion certificates |
| Path Progress | TryHackMe | Visual learning path completion |

---

## 13. Challenge Design Best Practices

### 13.1 From CTFd Documentation
1. **Clear flag format** - Always use consistent format like `FLAG{...}` so players know when they've found it
2. **No guessing** - The flag itself should never require guessing
3. **Appropriate difficulty** - Target challenges to specific skill levels
4. **Quality descriptions** - Clear, concise problem statements
5. **Test everything** - Solve your own challenges before publishing
6. **Provide infrastructure** - Give players what they need to solve

### 13.2 From picoCTF Challenge Writing Guide
1. **Teach one concept per challenge** - Don't combine too many skills
2. **Provide context** - Frame challenges in a realistic scenario
3. **Scale difficulty within categories** - Create progression paths
4. **Include learning resources** - Link to relevant educational material
5. **Write hints at multiple levels** - Progressive hints that don't give away the answer
6. **Test with real users** - Get feedback before publishing

### 13.3 From VulnHub Boot2Root Design Tips
1. **Multiple attack paths** - Don't make it linear
2. **Realistic services** - Use real-world software with real CVEs
3. **Avoid rabbit holes** - Don't waste player time with dead ends
4. **Document the solution** - Create a writeup for your own challenge
5. **Version your challenges** - Track changes and fixes

### 13.4 Common Anti-Patterns to Avoid
- Challenges solvable by brute force alone
- Flags that look like regular strings (no clear format)
- Challenges requiring specific OS/tools not mentioned
- Unstable infrastructure that crashes during competition
- Challenges with unintended solutions that bypass the learning goal
- Overly guessy challenges (steganography without clear indicators)

---

## 14. Open Source CTF Frameworks

### 14.1 CTFd
- **URL:** https://ctfd.io / https://github.com/CTFd/CTFd
- **Features:** Challenge management, scoring, teams, plugins, dynamic challenges
- **Flag Types:** Static, Regex, Programmable, Code
- **Inspiration:** Plugin architecture for challenge types

### 14.2 FBCTF (Facebook)
- **URL:** https://github.com/facebookarchive/fbctf
- **Features:** Map-based interface, team management, real-time scoreboard

### 14.3 echoCTF.RED
- **URL:** https://echoctf.red
- **Features:** Full CTF infrastructure with target management

### 14.4 RootTheBox
- **URL:** https://github.com/moloch--/RootTheBox
- **Features:** CTF scoring engine with team features

### 14.5 Key GitHub Repositories for Challenge Ideas
| Repository | Content |
|-----------|---------|
| [awesome-ctf](https://github.com/apsdehal/awesome-ctf) | Curated CTF frameworks, tools, resources |
| [awesome-ctf-resources](https://github.com/devploit/awesome-ctf-resources) | CTF frameworks, libraries, resources |
| [Common-CTF-Challenges](https://github.com/ByamB4/Common-CTF-Challenges) | Crypto, pwn, web, RE tools & writeups |
| [ctf-challenges](https://github.com/alex-bellon/ctf-challenges) | Custom-written CTF challenges |
| [google-ctf](https://github.com/google/google-ctf) | Google CTF challenges (open source) |
| [awesome-ctf-challenge-design](https://github.com/kareniel/awesome-ctf-challenge-design) | Challenge design resources |
| [cyber-open-2022](https://github.com/tj-oconnor/cyber-open-2022) | US Cyber Games challenges |
| [Awesome-CloudSec-Labs](https://github.com/iknowjason/Awesome-CloudSec-Labs) | Free cloud security labs |
| [ctf-blockchain](https://github.com/minaminao/ctf-blockchain) | 200+ blockchain CTF challenges |
| [awesome-mobile-CTF](https://github.com/xtiankisutsa/awesome-mobile-CTF) | Mobile CTF collection |
| [Privilege-Escalation](https://github.com/Ignitetechnologies/Privilege-Escalation) | Privesc cheatsheet for CTFs |

---

## 15. Challenge Ideas for CyberShishya

Based on the complete research above, here are categorized challenge ideas specifically tailored for CyberShishya's architecture and AI Council system.

### 15.1 Expand Current Categories

#### Web Security (Currently: 3 challenges → Target: 30+)

**L1 - Beginner (100 pts)**
| # | Title | Vulnerability | OWASP | Flag |
|---|-------|--------------|-------|------|
| 1 | Source Code Secrets | View source HTML comments | A01 | `FLAG{source_code_inspector}` |
| 2 | Robot Exclusion | robots.txt sensitive path disclosure | A01 | `FLAG{robots_txt_revealed}` |
| 3 | Cookie Tampering | Modify cookie to gain admin access | A01 | `FLAG{cookie_monster_admin}` |
| 4 | HTTP Header Hunt | Hidden flag in response headers | A05 | `FLAG{header_detective}` |
| 5 | Base64 Login | Decode base64-encoded credentials | A02 | `FLAG{encoding_not_encryption}` |
| 6 | Directory Listing | Find exposed directory listing | A01 | `FLAG{directory_exposed}` |
| 7 | Default Credentials | Common username/password combo | A07 | `FLAG{default_creds_danger}` |
| 8 | GET vs POST | Method tampering to bypass restrictions | A01 | `FLAG{method_matters}` |

**L2 - Intermediate (200 pts)**
| # | Title | Vulnerability | OWASP | Flag |
|---|-------|--------------|-------|------|
| 9 | Blind SQL Explorer | Boolean-based blind SQLi | A03 | `FLAG{blind_sql_master}` |
| 10 | XSS Reflector | Reflected XSS with basic filter bypass | A03 | `FLAG{xss_reflection_king}` |
| 11 | CSRF Token Forge | Cross-site request forgery attack | A01 | `FLAG{csrf_forger_pro}` |
| 12 | JWT None Algorithm | JWT algorithm confusion attack | A02 | `FLAG{jwt_none_bypass}` |
| 13 | IDOR Account Takeover | Change another user's password via IDOR | A01 | `FLAG{idor_account_pwned}` |
| 14 | Path Traversal Files | Read /etc/passwd via path traversal | A01 | `FLAG{path_traversal_hero}` |
| 15 | Command Injection | OS command injection in ping utility | A03 | `FLAG{command_injector}` |
| 16 | LFI to RCE | Local file inclusion with log poisoning | A03 | `FLAG{lfi_to_rce_chain}` |
| 17 | SSTI Flask | Jinja2 template injection | A03 | `FLAG{template_injection_win}` |
| 18 | Stored XSS Forum | Persistent XSS in comment system | A03 | `FLAG{stored_xss_persistent}` |

**L3 - Advanced (300 pts)**
| # | Title | Vulnerability | OWASP | Flag |
|---|-------|--------------|-------|------|
| 19 | XXE Data Exfil | XXE with out-of-band exfiltration | A05 | `FLAG{xxe_oob_exfil}` |
| 20 | Deserialization RCE | Python pickle deserialization RCE | A08 | `FLAG{deserialization_rce}` |
| 21 | Race Condition | TOCTOU race in transfer function | A04 | `FLAG{race_condition_winner}` |
| 22 | OAuth Token Theft | OAuth redirect_uri manipulation | A07 | `FLAG{oauth_token_stolen}` |
| 23 | GraphQL Introspect | GraphQL introspection + mutation abuse | A01 | `FLAG{graphql_exposed}` |
| 24 | Prototype Pollution | Node.js prototype pollution to RCE | A03 | `FLAG{prototype_polluted}` |

#### Cryptography (Currently: 1 challenge → Target: 15+)

| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | Caesar Decoder | Caesar cipher shift | L1 | `FLAG{caesar_shifted}` |
| 2 | Base64 Chain | Multi-layer encoding | L1 | `FLAG{decode_layers}` |
| 3 | XOR Reveal | Single-byte XOR key | L1 | `FLAG{xor_key_found}` |
| 4 | Hash Lookup | MD5 rainbow table lookup | L1 | `FLAG{hash_cracked}` |
| 5 | Vigenere Break | Vigenere with known plaintext | L2 | `FLAG{vigenere_broken}` |
| 6 | RSA Small E | RSA with e=3, small message | L2 | `FLAG{small_exponent}` |
| 7 | ECB Penguin | Detect ECB mode patterns | L2 | `FLAG{ecb_penguin_mode}` |
| 8 | Padding Oracle | CBC padding oracle attack | L2 | `FLAG{padding_oracle_win}` |
| 9 | RSA Factoring | Factor small N to get private key | L2 | `FLAG{rsa_factored}` |
| 10 | AES CBC Flip | Bit-flip attack on CBC mode | L3 | `FLAG{cbc_bit_flipped}` |
| 11 | RSA Wiener | Wiener's continued fraction attack | L3 | `FLAG{wiener_attack_done}` |
| 12 | Hash Extension | Hash length extension attack | L3 | `FLAG{hash_extended}` |

#### Network (Currently: 1 challenge → Target: 12+)

| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | Port Discovery | Nmap scan to find hidden service | L1 | `FLAG{port_discovered}` |
| 2 | FTP Treasure | Anonymous FTP with hidden files | L1 | `FLAG{ftp_anonymous_loot}` |
| 3 | DNS Zone | DNS zone transfer leaking info | L1 | `FLAG{zone_transfer_leak}` |
| 4 | PCAP Credentials | Extract credentials from PCAP | L2 | `FLAG{pcap_creds_found}` |
| 5 | HTTP Stream | Reconstruct HTTP session from PCAP | L2 | `FLAG{http_reconstructed}` |
| 6 | WiFi Handshake | Crack WPA2 from captured handshake | L2 | `FLAG{wifi_cracked}` |
| 7 | SNMP Secrets | SNMP community string exploitation | L2 | `FLAG{snmp_community}` |
| 8 | TLS Decrypt | Decrypt TLS with provided key | L3 | `FLAG{tls_decrypted}` |
| 9 | Covert DNS | Detect DNS tunneling exfiltration | L3 | `FLAG{dns_tunnel_found}` |
| 10 | Protocol RE | Reverse custom binary protocol | L3 | `FLAG{custom_protocol}` |

#### Forensics (Currently: 1 challenge → Target: 15+)

| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | EXIF Hunter | Extract GPS coords from image | L1 | `FLAG{exif_location}` |
| 2 | Strings Search | Find flag with strings command | L1 | `FLAG{strings_found_it}` |
| 3 | File Magic | Identify file by magic bytes | L1 | `FLAG{wrong_extension}` |
| 4 | Hex Deep Dive | Find hidden data in hex editor | L1 | `FLAG{hex_hidden_data}` |
| 5 | ZIP Password | Crack password-protected ZIP | L2 | `FLAG{zip_cracked}` |
| 6 | Image Stego | LSB steganography extraction | L2 | `FLAG{lsb_stego_found}` |
| 7 | PCAP Files | Export objects from PCAP capture | L2 | `FLAG{pcap_file_export}` |
| 8 | Log Analysis | Find attack in web server logs | L2 | `FLAG{log_attack_found}` |
| 9 | Memory Dump | Volatility analysis of RAM dump | L2 | `FLAG{memory_analyzed}` |
| 10 | Disk Image | Mount and analyze disk image | L2 | `FLAG{disk_forensics}` |
| 11 | PDF Secrets | Extract hidden layers from PDF | L2 | `FLAG{pdf_layers}` |
| 12 | Audio Stego | Spectrogram analysis | L3 | `FLAG{audio_spectrogram}` |
| 13 | Timeline Build | Reconstruct incident timeline | L3 | `FLAG{timeline_built}` |
| 14 | Anti-Forensics | Detect deleted/wiped evidence | L3 | `FLAG{anti_forensics_fail}` |

### 15.2 New Categories to Add

#### OSINT
| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | Username Tracker | Find user across social platforms | L1 | `FLAG{username_tracked}` |
| 2 | Email Recon | OSINT from email address | L1 | `FLAG{email_intel}` |
| 3 | Domain Intel | Whois + subdomain enumeration | L2 | `FLAG{domain_mapped}` |
| 4 | Geolocation | Identify location from photo clues | L2 | `FLAG{geo_located}` |
| 5 | Archived Secrets | Find deleted content via Wayback | L2 | `FLAG{wayback_found}` |
| 6 | Corporate Recon | Map organization structure via LinkedIn | L3 | `FLAG{org_mapped}` |

#### Reverse Engineering
| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | String Dump | Find hardcoded password in binary | L1 | `FLAG{strings_password}` |
| 2 | Python Bytecode | Decompile .pyc to find flag | L1 | `FLAG{pyc_decompiled}` |
| 3 | JS Deobfuscate | Undo JavaScript obfuscation | L1 | `FLAG{js_deobfuscated}` |
| 4 | Crackme Basic | Basic x86 password checker | L2 | `FLAG{crackme_solved}` |
| 5 | Anti-Debug | Bypass ptrace/IsDebuggerPresent | L2 | `FLAG{anti_debug_bypassed}` |
| 6 | Custom Algo | Reverse custom encryption | L3 | `FLAG{algorithm_reversed}` |
| 7 | Packed Binary | Unpack and analyze packed binary | L3 | `FLAG{unpacked_binary}` |

#### Privilege Escalation
| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | SUID Finder | Exploit SUID binary | L1 | `FLAG{suid_escalated}` |
| 2 | Sudo Loophole | Exploit sudo misconfiguration | L1 | `FLAG{sudo_abused}` |
| 3 | Cron Hijack | Hijack writable cron job | L2 | `FLAG{cron_hijacked}` |
| 4 | PATH Injection | Exploit PATH variable | L2 | `FLAG{path_injected}` |
| 5 | Docker Escape | Escape privileged container | L3 | `FLAG{docker_escaped}` |
| 6 | Kernel Exploit | Exploit kernel vulnerability | L3 | `FLAG{kernel_pwned}` |

#### AI/ML Security (Unique to CyberShishya!)
| # | Title | Concept | Difficulty | Flag |
|---|-------|---------|-----------|------|
| 1 | Prompt Leak | Extract system prompt from AI | L1 | `FLAG{system_prompt_leaked}` |
| 2 | Jailbreak 101 | Bypass AI safety filters | L1 | `FLAG{ai_jailbroken}` |
| 3 | Indirect Injection | Hidden instructions in content | L2 | `FLAG{indirect_injection}` |
| 4 | Data Poisoning | Manipulate AI training data | L2 | `FLAG{data_poisoned}` |
| 5 | Model Extraction | Extract model parameters | L3 | `FLAG{model_extracted}` |
| 6 | Adversarial ML | Fool image classifier | L3 | `FLAG{adversarial_success}` |

### 15.3 Multi-Step Scenario Challenges (New Format)

These combine multiple skills into realistic attack chains:

#### Scenario 1: "Corporate Breach" (500 pts)
```
Step 1: OSINT → Find employee email on LinkedIn
Step 2: Web → Exploit password reset vulnerability
Step 3: Web → Access admin panel via IDOR
Step 4: Network → Pivot to internal service
Step 5: Privesc → Escalate to root
Flags: FLAG{recon_complete}, FLAG{initial_access}, FLAG{lateral_movement}, FLAG{domain_admin}
```

#### Scenario 2: "Ransomware Response" (500 pts)
```
Step 1: Forensics → Analyze phishing email
Step 2: Forensics → Extract malware from attachment
Step 3: Reverse → Analyze ransomware binary
Step 4: Crypto → Find weakness in encryption
Step 5: Forensics → Recover encrypted files
Flags: FLAG{phish_found}, FLAG{malware_extracted}, FLAG{ransomware_analyzed}, FLAG{files_recovered}
```

#### Scenario 3: "Cloud Heist" (500 pts)
```
Step 1: Web → Exploit SSRF to reach metadata service
Step 2: Cloud → Steal IAM credentials from IMDS
Step 3: Cloud → Escalate IAM permissions
Step 4: Cloud → Access S3 bucket with secrets
Step 5: Cloud → Pivot to production database
Flags: FLAG{ssrf_to_cloud}, FLAG{iam_escalated}, FLAG{s3_accessed}, FLAG{db_compromised}
```

---

## 16. Implementation Roadmap

### Phase 1: Expand Current Categories (Quick Wins)
**Priority: HIGH | Effort: LOW-MEDIUM**

1. Add 20+ web security challenges using the vulnerable lab Docker containers
2. Add 10+ crypto challenges (can be static, no infrastructure needed)
3. Add 10+ forensics challenges (provide downloadable files)
4. Add 8+ network challenges (provide PCAP files)
5. Implement hint system improvements (3-level progressive hints per challenge)
6. Add MITRE ATT&CK and OWASP mapping to all challenges

### Phase 2: New Categories
**Priority: MEDIUM | Effort: MEDIUM**

7. Add OSINT category (6+ challenges)
8. Add Reverse Engineering category (7+ challenges)
9. Add Privilege Escalation category (6+ challenges)
10. Add AI/ML Security category (6+ challenges) - unique differentiator!
11. Implement dynamic scoring system alongside static

### Phase 3: Advanced Features
**Priority: MEDIUM | Effort: HIGH**

12. Add multi-step scenario challenges
13. Add Boot2Root style machines
14. Implement Attack/Defense mode for events
15. Add writeup submission and sharing system
16. Add team-based competitions

### Phase 4: Innovation
**Priority: LOW | Effort: HIGH**

17. Add cloud security challenges (AWS/Azure sandbox)
18. Add blockchain/smart contract challenges
19. Add mobile security challenges
20. Implement seasonal/themed events
21. Add certification/completion badges
22. AI Council auto-generates challenges per user skill level

---

## Key Differentiators for CyberShishya

What makes CyberShishya unique compared to existing platforms:

1. **AI Council** - 4-member AI team that generates, evaluates, and approves challenges automatically
2. **AI/ML Security Category** - Emerging category that most platforms don't have yet
3. **Indian Cybersecurity Focus** - Challenges mapped to Indian regulatory frameworks (IT Act, CERT-In)
4. **Adaptive Difficulty** - AI adjusts challenge recommendations based on user performance
5. **Integrated Governance** - GovernanceLayer ensures AI-generated content is safe and educational
6. **Full-Stack Platform** - Combined lab environment + CTF + learning paths + gamification in one
7. **MITRE ATT&CK + OWASP + NICE Mapping** - Industry framework alignment for career relevance

---

## Sources

### CTF Platforms
- [Hack The Box](https://www.hackthebox.com)
- [TryHackMe](https://tryhackme.com)
- [picoCTF](https://picoctf.org)
- [OverTheWire](https://overthewire.org/wargames/)
- [Root-Me](https://www.root-me.org)
- [RingZer0 CTF](https://ringzer0ctf.com)
- [CyberTalents](https://cybertalents.com)
- [MetaCTF](https://metactf.com)
- [CyberDefenders](https://cyberdefenders.org)
- [Blue Team Labs Online](https://blueteamlabs.online)
- [VulnHub](https://www.vulnhub.com)
- [CTFtime](https://ctftime.org)

### Vulnerable Applications
- [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/)
- [DVWA](https://github.com/digininja/DVWA)
- [WebGoat](https://owasp.org/www-project-webgoat/)
- [OWASP Juice Shop Companion Guide](https://pwning.owasp-juice.shop)

### Cloud & Container CTFs
- [Wiz CTF Hub](https://www.wiz.io/ctf)
- [Wiz Big IAM Challenge](https://www.wiz.io/blog/the-big-iam-challenge)
- [Wiz EKS Cluster Games](https://www.wiz.io/blog/announcing-the-eks-cluster-games)
- [Kubernetes LAN Party](https://k8slanparty.com/)
- [Awesome CloudSec Labs](https://github.com/iknowjason/Awesome-CloudSec-Labs)

### Blockchain CTFs
- [Ethernaut](https://ethernaut.openzeppelin.com)
- [Damn Vulnerable DeFi](https://www.damnvulnerabledefi.xyz)
- [CTF Blockchain Collection](https://github.com/minaminao/ctf-blockchain)
- [BlockSec CTFs](https://github.com/blockthreat/blocksec-ctfs)

### AI/ML Security
- [HTB Offensive AI Security](https://www.hackthebox.com/blog/offensive-ai-security-ctf-llm-prompt-injection-ml-backdoors)
- [OWASP LLM Top 10](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- [8kSec Battlegrounds](https://8ksec.io/battle/)

### Hardware & IoT
- [Ph0wn CTF](https://ph0wn.org/)
- [Microcorruption](https://microcorruption.com)
- [Awesome Embedded and IoT Security](https://github.com/fkie-cad/awesome-embedded-and-iot-security)

### CTF Design & Frameworks
- [CTFd Documentation](https://docs.ctfd.io)
- [CTFd Challenge Categories](https://docs.ctfd.io/events/challenge-categories/)
- [CTFd Challenge Levels](https://docs.ctfd.io/events/challenge-levels/)
- [picoCTF - How to Write CTF Challenges](https://picoctf.org/posts/2025-04-12-how-you-can-write-ctf-challenges.html)
- [Awesome CTF](https://github.com/apsdehal/awesome-ctf)
- [Awesome CTF Challenge Design](https://github.com/kareniel/awesome-ctf-challenge-design)
- [CTF Categories with Tools & Examples](https://hackerdna.com/blog/ctf-categories)
- [Snyk CTF Guide](https://snyk.io/articles/ctf/ctf-types/)

### Competitions & Events
- [Google CTF](https://capturetheflag.withgoogle.com)
- [Google CTF GitHub](https://github.com/google/google-ctf)
- [DEF CON CTF](https://oooverflow.io)
- [SANS Holiday Hack Challenge](https://holidayhackchallenge.com)
- [Craw Security - Best CTF Platforms 2026](https://www.craw.sg/best-ctf-platforms-to-learn/)
- [Snyk - Ultimate Guide to Upcoming CTFs](https://snyk.io/blog/the-ultimate-guide-to-upcoming-ctfs/)

### Forensics & Blue Team
- [CyberDefenders Blue Team CTF](https://cyberdefenders.org/blueteam-ctf-challenges/)
- [DFIR Diva Training](https://training.dfirdiva.com/listing-category/dfir-blue-team-ctfs)
- [Wireshark CTF Challenges](https://packetsafari.com/blog/2023/02/04/wireshark-ctf-challenges)
- [CTF Handbook - Wireshark](https://ctf101.org/forensics/what-is-wireshark/)

### Privilege Escalation
- [HackTricks - Linux Privilege Escalation](https://book.hacktricks.xyz/linux-hardening/privilege-escalation)
- [Practical CTF - Linux Privesc](https://book.jorianwoltjer.com/linux/linux-privilege-escalation)
- [Privilege Escalation Cheatsheet](https://github.com/Ignitetechnologies/Privilege-Escalation)

### Mobile Security
- [Awesome Mobile CTF](https://github.com/xtiankisutsa/awesome-mobile-CTF)
- [KGB Messenger](https://github.com/tlamb96/kgb_messenger)

### Scoring Research
- [Dynamic Scoring - CTFd](https://github.com/CTFd/DynamicValueChallenge)
- [CTF Scoring Algorithms Research](https://www.sciencedirect.com/science/article/pii/S0957417424013022)
- [OverTheWire Wargames Guide](https://hackerdna.com/blog/overthewire-wargames-guide)

---

*Research compiled on 2026-04-10 for CyberShishya v1.0.0*
*Total platforms researched: 30+ | Challenge ideas generated: 150+ | Categories covered: 15+*
