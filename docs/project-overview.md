# Project Overview

## 1. Context and Problem Statement

Multi-site small-to-medium enterprises (SMEs) commonly connect regional branch offices to a central headquarters (HQ) using hub-and-spoke WAN topologies with redundant transit links. Enforcing granular inter-branch security policies—such as restricting unencrypted administrative or web protocols between branches—traditionally requires configuring Access Control Lists (ACLs) or firewall rules manually on perimeter routers.

As networks evolve, static perimeter rule management becomes error-prone, particularly when traffic reroutes across secondary backup links during link degradation or failure. Software-Defined Networking (SDN) addresses this challenge by decoupling the control plane from the data plane, allowing a centralized controller to programmatically install consistent forwarding and filtering rules across selected switches via OpenFlow.

## 2. Scope Evolution

While an early conceptual phase considered cloud-hosted WAN orchestration, the **final implemented prototype** was intentionally scoped to a reproducible, local, open-source testbed built on:
- **OS-Ken 2.8.1** (OpenFlow 1.3 SDN controller)
- **Mininet 2.3.0** & **Open vSwitch 3.3.9** (virtual switches and Linux network namespaces)
- **Linux `iproute2` & `iptables`** (Layer 3 static routing and traditional firewall baseline)

## 3. Core Contributions

1. **Dual-Architecture Implementation:** Built both an OpenFlow 1.3 policy-enforcing SDN prototype and a traditional `iptables` baseline over the exact same SME hub-and-spoke topology.
2. **Backup-Path Policy Consistency:** Installed the directional `TCP/80` `DROP` rule proactively on both the primary (`s_wan_a`, `DPID 4`) and backup (`s_wab`, `DPID 6`) Branch A WAN switches.
3. **Empirical Timing & Functional Verification:** Collected 10 timing measurements per approach and preserved 22 raw evidence logs covering flow tables, packet drop counters, ICMP controls, routing tables, and failover behaviour.
