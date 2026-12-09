import shlex
from functools import partial
from pathlib import Path

from mininet.cli import CLI
from mininet.link import TCLink
from mininet.net import Mininet
from mininet.node import OVSSwitch, RemoteController
from mininet.term import cleanUpScreens, makeTerm
from mininet.topo import Topo


class MonTopo(Topo):
    """s1 = core; s2..s4 = edge, 3 hosts each.
    Ports: on s1, port k -> s(k+1); on edge switches, port 1 = uplink to s1."""

    def build(self, bw=100):
        core = self.addSwitch("s1")
        for i in range(3):
            edge = self.addSwitch(f"s{i + 2}")
            self.addLink(core, edge, bw=bw, use_tbf=True)
            for j in range(3):
                host = self.addHost(f"h{3 * i + j + 1}")
                self.addLink(edge, host, bw=bw, use_tbf=True)


topos = {"montopo": MonTopo}

FLOWS = [
    {"client": "h1", "server": "h2", "port": 5201, "scenario": "background"},
    {"client": "h3", "server": "h5", "port": 5202, "scenario": "bursts"},
    {"client": "h2", "server": "h9", "port": 5203, "scenario": "delayed"},
]


def main():
    scenario_script = Path(__file__).resolve().parents[1] / "scripts" / "traffic_scenario.py"
    net = Mininet(
        topo=MonTopo(),
        switch=partial(OVSSwitch, protocols="OpenFlow13"),
        controller=None,
        link=TCLink,
    )
    net.addController("c0", controller=RemoteController, ip="127.0.0.1", port=6653)
    net.start()
    try:
        for flow in FLOWS:
            makeTerm(
                net.get(flow["server"]),
                title=f"iperf3 server :{flow['port']}",
                cmd=f"iperf3 -s -p {flow['port']}",
            )

        makeTerm(
            net.get("s1"),
            title="tcpdump s1-eth1",
            cmd="tcpdump -n -i s1-eth1 udp portrange 5201-5203",
        )
        makeTerm(
            net.get("s1"),
            title="s1-eth1 throughput",
            cmd="python3 "
            + shlex.quote(
                str(Path(__file__).resolve().parents[1] / "scripts" / "traffic_monitor.py")
            )
            + " s1-eth1",
        )

        for flow in FLOWS:
            makeTerm(
                net.get(flow["client"]),
                title=f"{flow['client']} to {flow['server']} ({flow['scenario']})",
                cmd=f"python3 {shlex.quote(str(scenario_script))} {flow['scenario']}",
            )

        CLI(net)
    finally:
        cleanUpScreens()
        net.stop()


if __name__ == "__main__":
    main()
