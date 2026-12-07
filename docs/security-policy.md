# Security Policy Specification

## 1. Policy Definition

The prototype enforces a directional security policy designed to block unencrypted `HTTP` traffic originating from **Branch A** toward **Branch B** while permitting diagnostic `ICMP` traffic:

| Attribute | Specification |
| :--- | :--- |
| **Policy Name** | `BLOCK_BRANCH_A_TO_BRANCH_B_HTTP` |
| **Source CIDR** | `10.2.0.0/24` (`Branch A`) |
| **Destination CIDR** | `10.3.0.0/24` (`Branch B`) |
| **Transport Protocol** | `TCP` (`ip_proto = 6`) |
| **Destination Port** | `80` (`HTTP`) |
| **Enforcement Action** | `DROP` (silent packet discard) |
| **Control Traffic Exception** | `ICMP` (`ip_proto = 1`) permitted (`ACCEPT` / normal L2 forwarding) |

## 2. Implementation Comparison

### SDN OpenFlow 1.3 Implementation (`controller/simple_switch_13_policy.py`)
- **Target Datapaths:** `s_wan_a` (`DPID 4`, primary Branch A WAN) and `s_wab` (`DPID 6`, backup Branch A WAN).
- **Installation Trigger:** Proactive installation inside `switch_features_handler` (`CONFIG_DISPATCHER`) upon switch connection.
- **Flow Rule Structure:**
  - `priority=100`
  - `match`: `eth_type=0x0800, ip_proto=6, ipv4_src='10.2.0.0/24', ipv4_dst='10.3.0.0/24', tcp_dst=80`
  - `instructions`: `[]` (empty instruction list, which specifies `DROP` in OpenFlow 1.3).
- **Why Both Switches?** Applying the rule to both `DPID 4` and `DPID 6` guarantees that if primary WAN routing fails over to the secondary path (`10.10.3.0/30`), Branch A HTTP traffic remains blocked.

### Traditional Baseline Implementation (`traditional/configure-firewall.sh`)
- **Target Node:** `hq` hub router namespace.
- **Enforcement Mechanism:** Netfilter `iptables` `FORWARD` chain rule:
  ```bash
  iptables -A FORWARD -s 10.2.0.0/24 -d 10.3.0.0/24 -p tcp --dport 80 -j DROP
  ```
- **Architectural Difference:** The traditional firewall inspects and drops packets at Layer 3 on the central hub router, whereas the SDN prototype enforces filtering at Layer 2/3/4 directly on the WAN transit switches.
