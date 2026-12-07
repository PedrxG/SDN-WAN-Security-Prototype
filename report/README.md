# Project Dissertation

- **Full Report:** [final-project-report.pdf](final-project-report.pdf)
- **Title:** Design and Experimental Evaluation of a Programmable SDN-Based WAN Security-Control Prototype Compared with Traditional Edge-Firewall Networks for Small-to-Medium Enterprises
- **Author:** Pedro Gaetjens Molongua

## Contents

1. **Introduction & Literature Review** — SME hub-and-spoke WAN challenges, OpenFlow 1.3 security control, SD-WAN trade-offs, and research gap analysis.
2. **Methodology** — Controlled experimental design comparing OS-Ken OpenFlow 1.3 flow programming against a Linux `iptables` baseline ($N = 10$ timing trials, directional filtering, and failover states).
3. **Design & Implementation** — Mininet 3-site topology, IPv4 addressing scheme, dual-metric static routing (`metric 100` / `200`), and `simple_switch_13_policy.py` implementation.
4. **Evaluation & Conclusions** — Statistical analysis of control-plane vs. `iptables` rule-insertion times, HTTP/ICMP enforcement verification, asymmetric-routing failover findings, and SME adoption recommendations.
