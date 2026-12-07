# Limitations and Future Work

## 1. Current Prototype Limitations

1. **Emulated Virtual Testbed:** Mininet and Open vSwitch execute within a single Linux kernel on a VirtualBox VM, omitting physical propagation delays, hardware TCAM constraints, and real-world WAN jitter.
2. **Limited Scope of Managed Switches:** Only two switches (`s_wan_a`, `DPID 4` and `s_wab`, `DPID 6`) enforce OpenFlow security rules; the remaining five bridges operate as standard L2 learning switches.
3. **Static-Route Failover Without Automated Failback:** Path failover relies on Linux static route metrics (`100` vs. `200`). When primary links recover, static routes purged during link-down events are not automatically reinstalled, requiring manual operator intervention.
4. **Different Timing Boundaries:** OpenFlow barrier reply timing and `subprocess`-based `iptables` execution measure distinct software boundaries and cannot be extrapolated directly to multi-site enterprise provisioning SLAs.
5. **Small Sample Size & Lack of Load Testing:** Timing datasets are limited to `n = 10` observations per mechanism, and throughput/latency under high concurrent traffic loads were not benchmarked.

## 2. Future Work

- **Controller-Driven Link Monitoring & Automated Failover:** Integrate OpenFlow port-status events (`OFPPortStatus`) or Bidirectional Forwarding Detection (BFD) in OS-Ken to dynamically update group tables (`OFPGT_FF` fast-failover groups) without relying on manual static route restoration.
- **Dynamic Routing Integration:** Pair OpenFlow data-plane enforcement with FRRouting (OSPF/BGP) in the router namespaces to automate route convergence and failback.
- **Bidirectional & Multi-Service Policies:** Extend policy rules beyond `Branch A -> Branch B TCP/80` to stateful or multi-port access control matrices across all branch sites.
- **High-Load Benchmarking & Controller HA:** Evaluate packet forwarding throughput using `iperf3` and test multi-controller clustering for control-plane high availability.
