# Laboratory Evidence Index

This directory preserves all **22 raw verification outputs** captured from Open vSwitch (`ovs-ofctl`), Linux `ip route`, `iptables`, and host connectivity tools (`ping` / HTTP client) during laboratory execution.

## Categorised Evidence Map

### 1. `baseline/` — Pre-Policy & Standalone Reference States
| File | What It Demonstrates |
| :--- | :--- |
| `baseline/flow-table-baseline.txt` | Initial OpenFlow 1.3 flow table showing default L2 MAC-learning (`priority=1`) and table-miss controller forwarding (`priority=0`). |
| `baseline/s_wan_a-before-policy.txt` | Flow table state of primary Branch A WAN switch `s_wan_a` (`DPID 4`) prior to security policy installation. |
| `baseline/traditional-standalone-flow-table.txt` | OVS flow table operating in `standalone` (`NORMAL` L2 switching) mode without an SDN controller during traditional firewall testing. |

### 2. `sdn-policy/` — OpenFlow 1.3 Policy Enforcement & Verification Lifecycle
| File | What It Demonstrates |
| :--- | :--- |
| `sdn-policy/s_wan_a-policy-installed.txt` | Confirmation of the `priority=100,tcp,nw_src=10.2.0.0/24,nw_dst=10.3.0.0/24,tp_dst=80 actions=drop` rule on `s_wan_a` (`0` packets matched initially). |
| `sdn-policy/s_wan_a-http-blocked.txt` | Flow table of `s_wan_a` after HTTP test from Branch A to Branch B, showing `n_packets=3, n_bytes=222` matched by the `DROP` rule. |
| `sdn-policy/s_wan_a-http-blocked-repeat.txt` | Repeat verification confirming consistent `DROP` rule enforcement (`n_packets=3, n_bytes=222`) across subsequent test runs. |
| `sdn-policy/s_wan_a-after-icmp.txt` | Flow table state of `s_wan_a` after ICMP control traffic, verifying that ICMP packets traverse `priority=1` L2 forwarding flows unaffected. |
| `sdn-policy/s_wan_a-forwarding-restored.txt` | Verification of L2 forwarding entries (`priority=1`) and persistent `priority=100` security policy on `s_wan_a` after path restoration. |
| `sdn-policy/s_wan_a-final-verification.txt` | Final end-of-test flow dump on `s_wan_a` (`n_packets=6, n_bytes=444` cumulative HTTP drops). |
| `sdn-policy/sdn-icmp-permitted.txt` | Ping output from `10.2.0.10` to `10.3.0.10` under SDN control (`4/4` received, `0%` loss, `0.253 ms` avg RTT). |
| `sdn-policy/sdn-icmp-final-verification.txt` | Final ICMP verification (`4/4` received, `0%` loss, `0.380 ms` avg RTT). |
| `sdn-policy/openflow-flow-tables.txt` | Consolidated OpenFlow 1.3 flow dumps across unmanaged OVS bridges (`s_hq`, `s_a`, `s_b`, `s_wan_b`, `s_wbb`). |

### 3. `failover/` — Primary WAN Link Failure & Backup Path Verification
| File | What It Demonstrates |
| :--- | :--- |
| `failover/branch-b-failover-summary.txt` | Complete log of the Branch B WAN failover test (`10/10` ICMP packets on primary, backup, and manually restored primary paths) plus documented limitations. |
| `failover/sdn-primary-final-flows.txt` | Final flow table on primary WAN switch `s_wan_a` (`n_packets=5, n_bytes=370` dropped on `TCP/80`). |
| `failover/sdn-backup-final-flows.txt` | Final flow table on backup WAN switch `s_wab` (`DPID 6`), confirming the `priority=100` `DROP` rule also blocked `5 packets (370 bytes)` when traffic used the backup path. |
| `failover/s_wab-final-verification.txt` | Final verification dump of backup switch `s_wab` (`DPID 6`) confirming persistent policy installation. |

### 4. `routing/` — Layer 3 Static Routing Tables
| File | What It Demonstrates |
| :--- | :--- |
| `routing/hq-final-routing.txt` | Final `ip route` table on `hq` showing primary (`metric 100`) and backup (`metric 200`) routes to `10.2.0.0/24` and `10.3.0.0/24`. |
| `routing/branch-a-final-routing.txt` | Final `ip route` table on `branch_a` showing dual-path static routes via `10.10.1.1` (`metric 100`) and `10.10.3.1` (`metric 200`). |
| `routing/branch-b-final-routing.txt` | Final `ip route` table on `branch_b` showing dual-path static routes via `10.10.2.1` (`metric 100`) and `10.10.4.1` (`metric 200`). |

### 5. `traditional/` — Traditional Linux `iptables` Firewall Baseline
| File | What It Demonstrates |
| :--- | :--- |
| `traditional/traditional-firewall-rules.txt` | Output of `iptables -L FORWARD -v -n` on `hq` showing the `DROP` rule (`3 pkts, 180 bytes`) for `10.2.0.0/24 -> 10.3.0.0/24 tcp dpt:80`. |
| `traditional/traditional-http-blocked.txt` | Functional test log confirming `URLError - connection timed out` when requesting `TCP/80` from `10.2.0.10` to `10.3.0.10`. |
| `traditional/traditional-icmp-permitted.txt` | Functional control log confirming `4/4` ICMP packets permitted (`4.056 ms` avg RTT) while the `HTTP` `DROP` counter remained unchanged at `3 packets`. |
