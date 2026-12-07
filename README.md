# SDN-WAN Security-Control Prototype

An experimental Software-Defined WAN security-control prototype for a virtual SME hub-and-spoke network, comparing OpenFlow-based policy programming with a traditional Linux `iptables` firewall.

---

## 1. Project Overview

Small-to-medium enterprises (SMEs) operating across multiple geographically separated sites require consistent, auditable network segmentation and inter-branch traffic filtering. In conventional WAN deployments, security policies are maintained manually on individual perimeter routers or firewall appliances, increasing configuration overhead and the risk of policy drift across primary and backup links.

This project investigates how a programmable Software-Defined Networking (SDN) control plane can enforce directional traffic-filtering rules across selected WAN switches, and compares that approach against a traditional host-based Linux firewall baseline. Both approaches were implemented in an isolated virtual testbed simulating a Headquarters (HQ) hub connected to two branch offices (Branch A and Branch B) over redundant primary and backup WAN links.

Rather than merely building a virtual network, the prototype implements both security-control mechanisms side by side, validates functional enforcement (blocking HTTP while permitting ICMP control traffic), records policy-programming timing observations, and examines routing behaviour under primary WAN link failure.

---

## 2. Research Question

> **How can a locally implemented SDN-based WAN security-control prototype apply a directional traffic-filtering policy across selected WAN switches, and how does its measured policy-programming operation compare with a traditional firewall-rule configuration?**

---

## 3. Project Objectives

1. Model a multi-site SME WAN environment using Mininet.
2. Implement a hub-and-spoke topology connecting Headquarters (HQ), Branch A, and Branch B.
3. Configure primary and backup WAN paths using Linux Layer 3 namespaces and static route metrics.
4. Develop an OS-Ken SDN controller application using OpenFlow 1.3.
5. Implement a directional TCP port 80 (`HTTP`) filtering policy on the primary and backup Branch A WAN switches (`DPID 4` and `DPID 6`).
6. Establish a traditional Linux `iptables` firewall baseline on the HQ hub router.
7. Functionally verify that HTTP traffic from Branch A to Branch B is dropped while ICMP echo traffic remains permitted.
8. Collect 10 timing observations for each policy-programming operation and compare their distributions.
9. Examine routing behaviour and connectivity during a simulated primary WAN link failure and manual restoration.
10. Critically evaluate experimental results, measurement boundaries, and architectural limitations.

---

## 4. Scope and Implementation Status

To maintain strict alignment between code, evidence, and documentation, the scope of this repository is explicitly bounded:

* **Local Open-Source Prototype:** The entire testbed runs locally on Ubuntu Server using open-source tools (OS-Ken, Mininet, Open vSwitch, and `iptables`).
* **Not a Commercial SD-WAN Product:** This is an academic proof-of-concept prototype, not a production-ready enterprise SD-WAN platform.
* **No Cloud / AWS Orchestration:** No AWS or cloud-based WAN management plane was implemented in the final prototype.
* **Static-Route Failover (Not Controller-Automated):** Layer 3 routing and failover between primary (`metric 100`) and backup (`metric 200`) WAN paths are handled by Linux static routes in the router namespaces, not by automated link-state detection in the OS-Ken controller. Primary route restoration after link recovery required manual route reinstallation.

---

## 5. Technologies

| Technology | Version / Spec | Purpose |
| :--- | :--- | :--- |
| **Ubuntu Server** | 24.04.5 LTS | Experimental host operating system (VirtualBox VM) |
| **Python** | 3.12.3 | OS-Ken controller application and timing benchmark script |
| **OS-Ken** | 2.8.1 (`2.8.1-0ubuntu1`) | OpenFlow 1.3 SDN controller framework |
| **Mininet** | 2.3.0 | Virtual network emulation environment |
| **Open vSwitch (OVS)** | 3.3.9 | Virtual Layer 2 switching infrastructure |
| **OpenFlow** | 1.3 | Southbound control protocol between OS-Ken and OVS bridges |
| **Linux Static Routing** | `iproute2` | Primary (`metric 100`) and backup (`metric 200`) WAN path selection |
| **iptables** | Linux netfilter | Traditional perimeter firewall baseline on the HQ router |

---

## 6. Network Architecture

![SDN-WAN Hub-and-Spoke Topology](architecture/network-topology.png)

*Vector version available at [`architecture/network-topology.pdf`](architecture/network-topology.pdf). Detailed component breakdown in [`architecture/architecture-description.md`](architecture/architecture-description.md).*

### Site Subnets and Hosts

* **Headquarters (HQ):** `10.1.0.0/24` — Hub router `hq` (`10.1.0.1`), LAN switch `s_hq` (`DPID 1`), host `pc_hq` (`10.1.0.10`).
* **Branch A:** `10.2.0.0/24` — Router `branch_a` (`10.2.0.1`), LAN switch `s_a` (`DPID 2`), host `pc_a` (`10.2.0.10`).
* **Branch B:** `10.3.0.0/24` — Router `branch_b` (`10.3.0.1`), LAN switch `s_b` (`DPID 3`), host `pc_b` (`10.3.0.10`).

### WAN Interconnects and Managed Switches

The topology uses seven Open vSwitch bridges (`DPID 1` through `DPID 7`). Layer 3 forwarding is performed by Linux router namespaces (`hq`, `branch_a`, `branch_b`), while Open vSwitch handles Layer 2 transport:

* **Primary WAN Path (`metric 100`):**
  * HQ ↔ Branch A: `10.10.1.0/30` via **`s_wan_a` (`DPID 4`)** — *Directly managed by OS-Ken policy*
  * HQ ↔ Branch B: `10.10.2.0/30` via `s_wan_b` (`DPID 5`)
* **Backup WAN Path (`metric 200`):**
  * HQ ↔ Branch A: `10.10.3.0/30` via **`s_wab` (`DPID 6`)** — *Directly managed by OS-Ken policy*
  * HQ ↔ Branch B: `10.10.4.0/30` via `s_wbb` (`DPID 7`)

---

## 7. Security Policy

The security policy enforces directional isolation of unencrypted web traffic (`HTTP`) originating from Branch A toward Branch B while keeping diagnostic connectivity (`ICMP`) intact:

| Field | Value |
| :--- | :--- |
| **Source network** | `10.2.0.0/24` (Branch A) |
| **Destination network** | `10.3.0.0/24` (Branch B) |
| **Protocol** | `TCP` (`ip_proto=6`) |
| **Destination port** | `80` (`HTTP`) |
| **Action** | `DROP` |
| **Direction** | Branch A → Branch B |

* **SDN Enforcement:** Upon switch handshake (`EventOFPSwitchFeatures`), `controller/simple_switch_13_policy.py` proactively installs a `priority=100` OpenFlow 1.3 flow entry with empty instructions (`DROP`) on **`s_wan_a` (`DPID 4`)** and **`s_wab` (`DPID 6`)**, ensuring the policy applies consistently across both primary and backup Branch A WAN paths.
* **Traditional Enforcement:** `traditional/configure-firewall.sh` appends an `iptables` `DROP` rule to the `FORWARD` chain on the `hq` hub router.
* **Connectivity Control:** `ICMP` echo requests between `10.2.0.10` and `10.3.0.10` were explicitly tested to verify that `HTTP` blocking was selective and did not cause general reachability loss.

---

## 8. Experimental Results

### Policy-Programming Timing Comparison

| Measurement | SDN (OpenFlow 1.3) | Traditional (`iptables`) |
| :--- | :---: | :---: |
| **Mean measured operation** | **3.445 ms** | **12.223 ms** |
| **Median** | **3.189 ms** | **10.983 ms** |
| **Minimum** | 2.017 ms | 5.371 ms |
| **Maximum** | 6.307 ms | 35.937 ms |
| **Observations** | 10 | 10 |

> **Important Measurement Boundary Note:** The measurements represent different operation boundaries. The SDN measurement records an OpenFlow `OFPFlowMod` transmission followed by an `OFPBarrierRequest` / `OFPBarrierReply` acknowledgement inside the OS-Ken controller, whereas the traditional measurement records a Python `subprocess.run()` invocation inserting an `iptables` rule into the Linux kernel. The numerical difference should therefore not be interpreted as a fully equivalent end-to-end enterprise deployment benchmark.

### Functional Validation & Failover Findings

* **Selective HTTP Blocking:** `TCP` port `80` requests from `pc_a` (`10.2.0.10`) to `pc_b` (`10.3.0.10`) timed out in both implementations. OpenFlow counters confirmed `3 packets (222 bytes)` dropped on `s_wan_a` (`priority=100`), matching the `3 packets (180 bytes)` dropped by the `iptables` `FORWARD` rule in the traditional baseline.
* **ICMP Connectivity Preserved:** Ping tests from `10.2.0.10` to `10.3.0.10` achieved **4/4 packets received (0% packet loss)** in both SDN (`0.253 ms` avg RTT) and traditional (`4.056 ms` avg RTT) runs.
* **WAN Failover & Manual Restoration:** Disabling both ends of the primary Branch B WAN link (`s_wan_b`) caused traffic to traverse the backup path (`metric 200`) with `10/10` ICMP packets received (`0.982 ms` avg RTT). However, bringing the primary link back up did not automatically restore primary route preference; the `metric 100` static routes had to be manually re-added.

---

## 9. Repository Structure

```text
SDN-WAN-Security-Prototype/
├── README.md                                  # Main project documentation
├── LICENSE                                    # MIT License for project code & documentation
├── .gitignore                                 # Excludes Python cache, logs, and local env files
├── architecture/
│   ├── network-topology.png                   # High-resolution topology diagram
│   ├── network-topology.pdf                   # Vector topology diagram
│   └── architecture-description.md            # Detailed network & control-plane architecture
├── controller/
│   └── simple_switch_13_policy.py             # OS-Ken OpenFlow 1.3 controller with policy & barrier timing
├── topology/
│   ├── sme_hub_spoke.py                       # Primary Mininet topology (7 OVS bridges, primary + backup WAN)
│   ├── sme_hub_spoke_pre_failover.py          # Pre-failover topology variant (primary WAN links only)
│   └── configure-network.txt                  # IPv4 forwarding, interface IPs, and static route metrics
├── traditional/
│   └── configure-firewall.sh                  # Baseline iptables FORWARD DROP rule script
├── experiments/
│   ├── README.md                              # Experimental design and dataset guide
│   ├── traditional_firewall_timing.py         # Benchmark script for iptables insertion latency
│   ├── traditional-firewall-timing.csv        # Raw timing dataset (10 trials, traditional)
│   ├── sdn-policy-timing.csv                  # Raw timing dataset (10 trials, SDN barrier ACK)
│   └── sdn-http-policy-test.txt               # Recorded HTTP & ICMP policy validation log
├── evidence/
│   ├── README.md                              # Categorised index of all 22 laboratory evidence files
│   ├── baseline/                              # Pre-policy OVS flow tables & standalone baseline
│   ├── sdn-policy/                            # FlowMod installation, HTTP drop counters & ICMP verification
│   ├── failover/                              # Branch B failover summary & primary/backup flow states
│   ├── routing/                               # Final IPv4 routing tables for HQ, Branch A, and Branch B
│   └── traditional/                           # iptables rule dump, HTTP block & ICMP control logs
├── docs/
│   ├── project-overview.md                    # Background, problem framing, and scope evolution
│   ├── security-policy.md                     # Technical specification of SDN vs. iptables rules
│   ├── experimental-methodology.md            # Measurement boundaries, variables, and test protocol
│   ├── results-and-analysis.md                # Statistical breakdown and comparative interpretation
│   ├── limitations-and-future-work.md         # Critical evaluation and engineering roadmap
│   └── reproduction-guide.md                  # Step-by-step lab setup and verification guide
└── report/
    └── README.md                              # Notes on adding a redacted academic report PDF
```

---

## 10. Reproduction Instructions

> **Note:** The original lab scripts reference `/home/pedro/sdn-wan-project/...`. Adjust paths accordingly if cloning into a different directory.

### Step 1 — Start the OS-Ken SDN Controller (Terminal 1)

```bash
cd ~/SDN-WAN-Security-Prototype
osken-manager controller/simple_switch_13_policy.py
```

### Step 2 — Launch the Mininet Topology (Terminal 2)

```bash
sudo mn --custom ~/SDN-WAN-Security-Prototype/topology/sme_hub_spoke.py         --topo sme         --controller=remote,ip=127.0.0.1,port=6653         --switch ovs,protocols=OpenFlow13
```

### Step 3 — Configure Layer 3 Routing and Metrics (Mininet CLI)

Inside the `mininet>` prompt, apply IPv4 forwarding, LAN addresses, and static routes (`metric 100` primary, `metric 200` backup):

```text
mininet> source ~/SDN-WAN-Security-Prototype/topology/configure-network.txt
```

### Step 4 — Verify SDN Policy Enforcement (Mininet CLI)

```text
mininet> sh ovs-ofctl -O OpenFlow13 dump-flows s_wan_a
mininet> pc_b python3 -m http.server 80 &
mininet> pc_a curl -m 3 http://10.3.0.10
mininet> pc_a ping -c 4 10.3.0.10
```

### Step 5 — Run the Traditional Firewall Baseline (Optional / Separate Run)

To evaluate the traditional baseline without SDN policy drops, run OVS in standalone mode or remove the OpenFlow drop rule, then install the `iptables` rule on `hq`:

```text
mininet> hq bash ~/SDN-WAN-Security-Prototype/traditional/configure-firewall.sh
mininet> hq iptables -L FORWARD -v -n
```

For full step-by-step instructions—including failover testing and timing collection—see [`docs/reproduction-guide.md`](docs/reproduction-guide.md).

---

## 11. Limitations

* **Simulated Virtual Environment:** All experiments ran inside a single VirtualBox VM using Mininet and Linux network namespaces rather than physical WAN hardware.
* **Small-Scale Topology:** Only three sites and two directly policy-managed switches (`s_wan_a` and `s_wab`) were evaluated.
* **Limited Sample Size:** Timing datasets consist of `n = 10` observations per mechanism, suitable for prototype demonstration rather than production SLA benchmarking.
* **Asymmetric Measurement Boundaries:** OpenFlow barrier acknowledgement timing and OS-level `subprocess` `iptables` execution measure fundamentally different software paths.
* **Manual Failback:** Failover relied on Linux static route metrics, and restoring the primary WAN path after link recovery required manual route reinstallation rather than automated controller-driven link monitoring.
* **No Throughput or Administrative Effort Metrics:** Stress-testing under high traffic loads and quantitative measurement of operator configuration time were outside the project's scope.

---

## Full Dissertation

The complete BSc dissertation documenting the literature review, experimental methodology, statistical evaluation, and SME recommendations is available in [`report/final-project-report.pdf`](report/final-project-report.pdf).

---

## Author

**Pedro Gaetjens Molongua**  
BSc Applied Computing Student  
Networking & Cybersecurity Enthusiast

[GitHub](https://github.com/PedrxG) · [LinkedIn](https://www.linkedin.com/in/pedro-g-a81978214)

**Technical Interests:**  
Network Infrastructure · Cybersecurity · IT Support · SDN · Network Security
