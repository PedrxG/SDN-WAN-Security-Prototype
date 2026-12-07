# Network & Control-Plane Architecture Description

## 1. Architectural Overview

The **SDN-WAN Security-Control Prototype** models a small-to-medium enterprise (SME) hub-and-spoke network in Mininet. The design intentionally separates **Layer 3 IP routing** (handled by Linux router namespaces) from **Layer 2 transport and OpenFlow security policy enforcement** (handled by Open vSwitch bridges connected to an OS-Ken controller).

```text
                    +-------------------------------+
                    |      OS-Ken SDN Controller    |
                    |        (OpenFlow 1.3)         |
                    +---------------+---------------+
                                    |
                   Proactive Policy | (TCP/80 DROP: 10.2.0.0/24 -> 10.3.0.0/24)
                         +----------+----------+
                         |                     |
                         v                     v
                 +---------------+     +---------------+
                 |    s_wan_a    |     |     s_wab     |
                 |   (DPID 4)    |     |   (DPID 6)    |
                 | Primary WAN A |     | Backup WAN A  |
                 +---------------+     +---------------+
```

## 2. Site Breakdown

| Site | Subnet | Router Node | LAN Switch | End Host |
| :--- | :--- | :--- | :--- | :--- |
| **Headquarters (HQ)** | `10.1.0.0/24` | `hq` (`10.1.0.1`) | `s_hq` (`DPID 1`) | `pc_hq` (`10.1.0.10`) |
| **Branch A** | `10.2.0.0/24` | `branch_a` (`10.2.0.1`) | `s_a` (`DPID 2`) | `pc_a` (`10.2.0.10`) |
| **Branch B** | `10.3.0.0/24` | `branch_b` (`10.3.0.1`) | `s_b` (`DPID 3`) | `pc_b` (`10.3.0.10`) |

## 3. WAN Transit Segments

Four point-to-point `/30` transit networks connect the branch routers to the HQ hub router across dedicated OVS bridges:

| Transit Link | Role | Subnet | HQ Interface | Branch Interface | OVS Bridge (DPID) | Policy Managed? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HQ ↔ Branch A (Primary)** | Primary (`metric 100`) | `10.10.1.0/30` | `hq-eth1` (`10.10.1.1`) | `branch_a-eth1` (`10.10.1.2`) | `s_wan_a` (`DPID 4`) | **Yes (OS-Ken)** |
| **HQ ↔ Branch B (Primary)** | Primary (`metric 100`) | `10.10.2.0/30` | `hq-eth2` (`10.10.2.1`) | `branch_b-eth1` (`10.10.2.2`) | `s_wan_b` (`DPID 5`) | No (L2 Learning) |
| **HQ ↔ Branch A (Backup)** | Backup (`metric 200`) | `10.10.3.0/30` | `hq-eth3` (`10.10.3.1`) | `branch_a-eth2` (`10.10.3.2`) | `s_wab` (`DPID 6`) | **Yes (OS-Ken)** |
| **HQ ↔ Branch B (Backup)** | Backup (`metric 200`) | `10.10.4.0/30` | `hq-eth4` (`10.10.4.1`) | `branch_b-eth2` (`10.10.4.2`) | `s_wbb` (`DPID 7`) | No (L2 Learning) |

## 4. Separation of Routing and Policy Enforcement

* **Layer 3 Routing (`configure-network.txt`):** Each router namespace (`hq`, `branch_a`, `branch_b`) has IPv4 forwarding enabled (`net.ipv4.ip_forward=1`) and maintains primary static routes (`metric 100`) alongside backup static routes (`metric 200`).
* **Layer 2 Switching & Policy (`simple_switch_13_policy.py`):** All seven OVS switches operate under OpenFlow 1.3 and perform standard MAC-learning forwarding (`priority=1`). Additionally, when switches with `datapath.id in (4, 6)` connect, OS-Ken installs a `priority=100` match-and-drop rule for `10.2.0.0/24 -> 10.3.0.0/24` on `TCP/80`. Installing the rule on both `s_wan_a` and `s_wab` prevents Branch A HTTP traffic from bypassing the security policy if traffic shifts onto the backup WAN path.
