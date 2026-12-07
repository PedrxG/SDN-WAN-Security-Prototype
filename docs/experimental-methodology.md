# Experimental Methodology

## 1. Testbed Environment

All experiments were executed inside an **Ubuntu Server 24.04.5 LTS** virtual machine hosted on Oracle VirtualBox (Windows 11 host) using Python `3.12.3`, Mininet `2.3.0`, Open vSwitch `3.3.9`, and OS-Ken `2.8.1`.

## 2. Independent and Dependent Variables

- **Independent Variable:** Security-control mechanism (**SDN OpenFlow 1.3 controller** vs. **Traditional Linux `iptables`**).
- **Dependent Variables:**
  1. **Functional Enforcement:** Reachability of `TCP/80` (`HTTP`) and `ICMP` echo requests from `pc_a` (`10.2.0.10`) to `pc_b` (`10.3.0.10`).
  2. **Policy-Programming Latency (`Elapsed_ms`):** Time required to apply and confirm the filtering rule across `n = 10` trials.
  3. **Failover Continuity:** Packet delivery across primary (`metric 100`) and backup (`metric 200`) WAN paths during simulated link failure.

## 3. Measurement Boundaries

A critical methodological distinction governs the timing comparison:

1. **SDN Policy Programming (`sdn-policy-timing.csv`):**
   - **Start:** `time.perf_counter_ns()` immediately before sending `OFPFlowMod` (`priority=100`) and `OFPBarrierRequest`.
   - **Stop:** `time.perf_counter_ns()` inside `barrier_reply_handler` upon receipt of `OFPBarrierReply` from the OVS switch.
   - **Trials:** 10 observations (1 initial switch handshake + 9 switch reconnection events).

2. **Traditional Firewall Insertion (`traditional-firewall-timing.csv`):**
   - **Start:** `time.perf_counter_ns()` immediately before `subprocess.run(["/usr/sbin/iptables", "-I", "FORWARD", "1", ...])`.
   - **Stop:** `time.perf_counter_ns()` immediately after `subprocess.run()` returns exit code `0`.
   - **Cleanup:** Between each trial, the rule is removed via `iptables -D FORWARD ...` to ensure identical initial table state.
   - **Trials:** 10 consecutive observations.

Because the SDN timer measures an asynchronous OpenFlow control-channel round-trip while the traditional timer measures synchronous OS process spawning and kernel netfilter locking, results are presented as **operation-specific latency observations** rather than an apples-to-apples production deployment benchmark.
