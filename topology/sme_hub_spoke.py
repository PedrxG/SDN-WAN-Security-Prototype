from mininet.topo import Topo


class SMEHubSpokeTopo(Topo):

    def build(self):

        s_hq = self.addSwitch('s_hq', dpid='0000000000000001')
        s_a = self.addSwitch('s_a', dpid='0000000000000002')
        s_b = self.addSwitch('s_b', dpid='0000000000000003')

        s_wan_a = self.addSwitch('s_wan_a', dpid='0000000000000004')
        s_wan_b = self.addSwitch('s_wan_b', dpid='0000000000000005')

        s_wab = self.addSwitch(
            's_wab', dpid='0000000000000006'
        )
        s_wbb = self.addSwitch(
            's_wbb', dpid='0000000000000007'
        )

        hq = self.addHost('hq', ip='0.0.0.0')
        branch_a = self.addHost('branch_a', ip='0.0.0.0')
        branch_b = self.addHost('branch_b', ip='0.0.0.0')

        pc_hq = self.addHost(
            'pc_hq',
            ip='10.1.0.10/24',
            defaultRoute='via 10.1.0.1'
        )

        pc_a = self.addHost(
            'pc_a',
            ip='10.2.0.10/24',
            defaultRoute='via 10.2.0.1'
        )

        pc_b = self.addHost(
            'pc_b',
            ip='10.3.0.10/24',
            defaultRoute='via 10.3.0.1'
        )

        self.addLink(
            hq, s_hq,
            intfName1='hq-eth0',
            params1={'ip': '10.1.0.1/24'}
        )
        self.addLink(pc_hq, s_hq)


        self.addLink(
            branch_a, s_a,
            intfName1='branch_a-eth0',
            params1={'ip': '10.2.0.1/24'}
        )
        self.addLink(pc_a, s_a)

        self.addLink(
            branch_b, s_b,
            intfName1='branch_b-eth0',
            params1={'ip': '10.3.0.1/24'}
        )
        self.addLink(pc_b, s_b)

        self.addLink(
            hq, s_wan_a,
            intfName1='hq-eth1',
            params1={'ip': '10.10.1.1/30'}
        )
        self.addLink(
            branch_a, s_wan_a,
            intfName1='branch_a-eth1',
            params1={'ip': '10.10.1.2/30'}
        )

        self.addLink(
            hq, s_wan_b,
            intfName1='hq-eth2',
            params1={'ip': '10.10.2.1/30'}
        )
        self.addLink(
            branch_b, s_wan_b,
            intfName1='branch_b-eth1',
            params1={'ip': '10.10.2.2/30'}
        )

        # Backup WAN path: HQ to Branch A
        self.addLink(
            hq, s_wab,
            intfName1='hq-eth3',
            params1={'ip': '10.10.3.1/30'}
        )
        self.addLink(
            branch_a, s_wab,
            intfName1='branch_a-eth2',
            params1={'ip': '10.10.3.2/30'}
        )

        # Backup WAN path: HQ to Branch B
        self.addLink(
            hq, s_wbb,
            intfName1='hq-eth4',
            params1={'ip': '10.10.4.1/30'}
        )
        self.addLink(
            branch_b, s_wbb,
            intfName1='branch_b-eth2',
            params1={'ip': '10.10.4.2/30'}
        )

topos = {
    'sme': lambda: SMEHubSpokeTopo()
}
