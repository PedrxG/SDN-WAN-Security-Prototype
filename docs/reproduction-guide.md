# Step-by-Step Reproduction Guide

## 1. Prerequisites

- **OS:** Ubuntu Server 24.04.5 LTS
- **Packages:** `mininet`, `openvswitch-switch`, `python3-os-ken`, `iptables`, `iproute2`, `curl`

Verify services before starting:
```bash
sudo systemctl status openvswitch-switch
osken-manager --version
mn --version
```

## 2. Clean Environment Check

Ensure no leftover Mininet namespaces or OVS bridges exist from previous runs:
```bash
sudo mn -c
```

## 3. Start the OS-Ken Controller (Terminal 1)

```bash
cd ~/SDN-WAN-Security-Prototype
osken-manager controller/simple_switch_13_policy.py
```
Expected log output upon switch connection:
```text
HTTP security policy installed on WAN switch DPID 4: 10.2.0.0/24 -> 10.3.0.0/24, TCP destination port 80
HTTP security policy installed on WAN switch DPID 6: 10.2.0.0/24 -> 10.3.0.0/24, TCP destination port 80
POLICY_INSTALL_ACK: switch=4 elapsed_ms=...
POLICY_INSTALL_ACK: switch=6 elapsed_ms=...
```

## 4. Start the Mininet Topology (Terminal 2)

```bash
sudo mn --custom ~/SDN-WAN-Security-Prototype/topology/sme_hub_spoke.py         --topo sme         --controller=remote,ip=127.0.0.1,port=6653         --switch ovs,protocols=OpenFlow13
```

## 5. Apply Layer 3 Network Configuration (Mininet CLI)

Inside the `mininet>` prompt, configure IPv4 forwarding, LAN gateway IPs, and primary/backup static routes:
```text
mininet> source ~/SDN-WAN-Security-Prototype/topology/configure-network.txt
```

Verify routing tables:
```text
mininet> hq ip route
mininet> branch_a ip route
mininet> branch_b ip route
```

## 6. Validate SDN Security Policy (Mininet CLI)

1. **Inspect OpenFlow 1.3 flow tables on managed WAN switches:**
   ```text
   mininet> sh ovs-ofctl -O OpenFlow13 dump-flows s_wan_a
   mininet> sh ovs-ofctl -O OpenFlow13 dump-flows s_wab
   ```
2. **Start a temporary HTTP listener on Branch B (`10.3.0.10`) and test from Branch A (`10.2.0.10`):**
   ```text
   mininet> pc_b python3 -m http.server 80 &
   mininet> pc_a curl -m 3 http://10.3.0.10
   ```
   *Expected result:* Connection times out, and `n_packets` increments on the `priority=100` `DROP` rule in `s_wan_a`.
3. **Verify ICMP control connectivity:**
   ```text
   mininet> pc_a ping -c 4 10.3.0.10
   ```
   *Expected result:* `4 packets transmitted, 4 received, 0% packet loss`.

## 7. Run the Traditional Firewall Baseline

To test the traditional `iptables` baseline without OpenFlow drops:
1. Either stop the OS-Ken controller and set switches to standalone mode (`ovs-vsctl set-fail-mode s_wan_a standalone`), or delete the `priority=100` flow rule (`ovs-ofctl -O OpenFlow13 del-flows s_wan_a "tcp,nw_src=10.2.0.0/24,nw_dst=10.3.0.0/24,tp_dst=80"`).
2. Apply the `iptables` script on `hq`:
   ```text
   mininet> hq bash ~/SDN-WAN-Security-Prototype/traditional/configure-firewall.sh
   mininet> hq iptables -L FORWARD -v -n
   ```
3. Repeat the `curl` and `ping` tests from `pc_a` to `pc_b`.
4. To run the 10-trial timing script on `hq`:
   ```text
   mininet> hq python3 ~/SDN-WAN-Security-Prototype/experiments/traditional_firewall_timing.py
   ```
