# Experiments & Datasets

This directory contains the scripts, raw CSV timing observations, and validation logs used to evaluate the SDN-WAN security-control prototype against a traditional Linux `iptables` firewall.

## Inventory

| File | Description |
| :--- | :--- |
| `sdn-policy-timing.csv` | 10 timing observations (`Elapsed_ms`) measuring OpenFlow `FlowMod` + `BarrierReply` acknowledgement latency in OS-Ken. |
| `traditional-firewall-timing.csv` | 10 timing observations (`Elapsed_ms`) measuring `subprocess` `iptables -I FORWARD 1 ... -j DROP` rule insertion latency. |
| `traditional_firewall_timing.py` | Python script used to execute and time the 10 `iptables` insertion and cleanup trials. |
| `sdn-http-policy-test.txt` | Recorded functional test showing `HTTP` (`TCP/80`) blocked (`3 packets, 222 bytes`) and `ICMP` permitted (`0%` loss) across `s_wan_a`. |

---

## Experimental Breakdown

### Experiment A — SDN Policy Programming (`sdn-policy-timing.csv`)
* **Objective:** Measure the control-plane round-trip latency required for the OS-Ken controller to install the `priority=100` OpenFlow 1.3 `DROP` rule and receive switch confirmation.
* **Mechanism:** Inside `switch_features_handler()` in `controller/simple_switch_13_policy.py`, `time.perf_counter_ns()` is recorded immediately prior to sending `OFPFlowMod` and `OFPBarrierRequest`. The timer stops in `barrier_reply_handler()` upon receiving `OFPBarrierReply`.
* **Observations:** 10 trials (`1` initial switch connection at `6.307 ms` + `9` switch reconnections ranging from `2.017 ms` to `4.534 ms`).
* **Summary Statistics:** Mean = **3.445 ms** | Median = **3.189 ms**.

### Experiment B — Traditional Firewall Programming (`traditional-firewall-timing.csv`)
* **Objective:** Measure the local rule-insertion latency of an equivalent `iptables` `FORWARD` rule.
* **Mechanism:** `traditional_firewall_timing.py` invokes `/usr/sbin/iptables -I FORWARD 1 -s 10.2.0.0/24 -d 10.3.0.0/24 -p tcp --dport 80 -j DROP` via `subprocess.run()`, timing the call with `time.perf_counter_ns()` and deleting the rule between trials.
* **Observations:** 10 trials (ranging from `5.371 ms` to `35.937 ms`).
* **Summary Statistics:** Mean = **12.223 ms** | Median = **10.983 ms**.
* **Methodological Note:** These two timing boundaries are not identical—SDN measures OpenFlow control-channel barrier confirmation, whereas the traditional test measures Linux process creation (`fork`/`exec`) and netfilter table updates.

### Experiment C — Functional Security Policy Validation (`sdn-http-policy-test.txt`)
* **Traffic Tested:** `pc_a` (`10.2.0.10`) → `pc_b` (`10.3.0.10`).
* **HTTP (`TCP/80`):** Connection timed out; `s_wan_a` flow counters incremented by `3 packets (222 bytes)`.
* **ICMP Control:** 4/4 echo replies received (`0%` packet loss, `0.253 ms` average RTT), confirming selective filtering.

### Experiment D — WAN Link Failure & Restoration (`evidence/failover/`)
* **Objective:** Observe path selection and connectivity when the primary Branch B WAN link (`s_wan_b`) fails.
* **Outcome:** Disabling both ends of `s_wan_b` shifted traffic to the backup path (`metric 200`, `10/10` ICMP packets received). Re-enabling the primary physical/virtual links did not automatically restore `metric 100` routing; static routes had to be re-added manually.
