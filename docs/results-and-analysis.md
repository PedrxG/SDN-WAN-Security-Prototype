# Results and Analysis

## 1. Policy-Programming Latency Observations

The raw datasets in `experiments/sdn-policy-timing.csv` and `experiments/traditional-firewall-timing.csv` yield the following descriptive statistics (`n = 10` trials each):

| Metric | SDN (OpenFlow `FlowMod` + `BarrierReply`) | Traditional (`subprocess` `iptables -I`) |
| :--- | :---: | :---: |
| **Mean** | **3.445 ms** | **12.223 ms** |
| **Median** | **3.189 ms** | **10.983 ms** |
| **Minimum** | 2.017 ms | 5.371 ms |
| **Maximum** | 6.307 ms | 35.937 ms |
| **Sample Size (`n`)** | 10 | 10 |

### Analytical Interpretation
- **SDN Distribution:** Trial 1 (initial switch connection) recorded `6.307 ms`, while subsequent switch reconnections settled between `2.017 ms` and `4.534 ms` (median `3.189 ms`), demonstrating low, predictable OpenFlow control-plane acknowledgement overhead over local loopback.
- **Traditional Distribution:** Trial 1 exhibited a cold-start spike of `35.937 ms`, followed by trials between `5.371 ms` and `11.912 ms` (median `10.983 ms`), reflecting OS process creation (`fork`/`exec` of `/usr/sbin/iptables`) and kernel `xtables` lock acquisition.

## 2. Functional Policy Enforcement

| Test Case | SDN Prototype (`s_wan_a` / `s_wab`) | Traditional Baseline (`hq` `iptables`) |
| :--- | :--- | :--- |
| **HTTP (`10.2.0.10` → `10.3.0.10:80`)** | **BLOCKED** (Connection timed out; `3 pkts / 222 bytes` dropped on `s_wan_a`; `5 pkts / 370 bytes` in final backup/primary totals) | **BLOCKED** (`URLError - connection timed out`; `3 pkts / 180 bytes` dropped in `FORWARD` chain) |
| **ICMP (`10.2.0.10` → `10.3.0.10`)** | **PERMITTED** (`4/4` received, `0%` loss, `0.253 ms` avg RTT) | **PERMITTED** (`4/4` received, `0%` loss, `4.056 ms` avg RTT; `DROP` counter unchanged at `3 pkts`) |

## 3. WAN Failover Behaviour (`Branch B` → `Branch A`)

As documented in `evidence/failover/branch-b-failover-summary.txt`:
1. **Primary Baseline (`metric 100` via `branch_b-eth1`):** `10/10` ICMP packets received (`0%` loss, `3.368 ms` avg RTT).
2. **Simulated Primary Link Failure (`link branch_b s_wan_b down; link hq s_wan_b down`):** Traffic shifted to the backup path (`metric 200` via `branch_b-eth2`), achieving `10/10` ICMP packets received (`0%` loss, `0.982 ms` avg RTT). Furthermore, `evidence/failover/sdn-backup-final-flows.txt` confirms that `s_wab` (`DPID 6`) actively enforced the `priority=100` `HTTP` `DROP` rule (`5 packets, 370 bytes`) on the backup path.
3. **Primary Link Restoration:** Bringing the links back up did not automatically restore `metric 100` routes in the Linux kernel; static routes had to be manually re-added to return traffic to `branch_b-eth1` (`0.573 ms` avg RTT).
