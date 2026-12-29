# Dual-ISP WAN and EVPN–VXLAN Fabric

**Aldrin Rivaldo Kumakauw** · Telecommunication Engineering, Telkom University

## Project overview

This GNS3 lab connects two simulated ISPs to a Junos spine–leaf fabric. The edge routers use BGP local preference to favor ISP-A and export only the lab service prefix. Inside the fabric, OSPF connects the loopbacks used by the EVPN peers.

The VXLAN design places tunnel endpoints on four leaves and separates production and management traffic into two VRFs. In the Python topology model, all six leaf pairs retain a path when either spine is removed.

[Device configurations](configs/) · [WAN and overlay design](docs/design.md) · [Verification plan](docs/validation.md) · [Static audit](audit.py)

![GNS3 topology with two ISP nodes, two edges, two spines and four leaves](topology/gns3.png)

## Lab platforms and roles

The lab started with **Junos Olive** for routing. **Juniper vQFX** is the reference platform for the QFX-style switching examples in this design. See the [platform verification notes](docs/validation.md#platform-and-evidence) for image and interface details.

| Layer | Nodes | Junos configuration | Connections |
| --- | ---: | --- | --- |
| ISP | 2 | eBGP and simulated default routes | One edge per provider |
| Edge | 2 | iBGP, eBGP and prefix filters | One ISP, the other edge and both spines |
| Spine | 2 | OSPF and BGP EVPN route reflection | Both edges and all four leaves |
| Leaf | 4 | OSPF and EVPN clients, with VXLAN VTEPs in the design | Both spines per leaf |

The [link inventory](topology/links.csv) records all 15 links once. For example, traffic from LEAF-1-1 to LEAF-4-1 has two candidate paths of equal hop count. One crosses SPINE-1-1 and the other crosses SPINE-2-1. Each ISP has a single attachment, so losing its edge also removes that provider's only connection to the fabric.

## Reproduce the topology check

Run from the repository root with Python 3.8 or later. Each script uses only the standard library.

```bash
python3 audit.py
python3 check_topology.py
```

| Modeled condition | Leaf pairs with a two-link path | Paths per pair |
| --- | ---: | ---: |
| Both spines available | 6/6 | 2 |
| SPINE-1-1 removed | 6/6 | 1 |
| SPINE-2-1 removed | 6/6 | 1 |

[Recorded script output](docs/model-output.txt) · [Validation guide](docs/validation.md)

These results come from a graph of the original drawing. Actual forwarding depends on routing policy, metrics and installed next hops. The model cannot measure packet loss, convergence time or ECMP utilization.

## Routing roles

| Nodes | AS | Loopbacks | Role |
| --- | --- | --- | --- |
| [ISP-A](configs/ISP-A.set), [ISP-B](configs/ISP-B.set) | 65100, 65200 | 192.0.2.1, .2 | Originate simulated defaults |
| [EDGE-1](configs/EDGE-1.set), [EDGE-2](configs/EDGE-2.set) | 65000 | 10.255.0.1, .2 | Filter routes and set local preference |
| [SPINE-1](configs/SPINE-1.set), [SPINE-2](configs/SPINE-2.set) | 65110 | 10.255.1.1, .2 | OSPF transit and EVPN route reflection |
| [LEAF-1](configs/LEAF-1.set), [LEAF-2](configs/LEAF-2.set), [LEAF-3](configs/LEAF-3.set), [LEAF-4](configs/LEAF-4.set) | 65110 | 10.255.1.11–14 | EVPN clients and planned VTEPs |

The original screenshot labels both edges AS 65100. The written plan and peer definitions use **65000**. This repository follows the written plan so ISP-A and EDGE-1 are external peers.

The [audit output](docs/audit.txt) covers 15 paired links and 16 reciprocal BGP node pairs. The nine EVPN pairs consist of eight leaf–spine pairs plus one logical inter-spine session over OSPF. No direct spine cable is required.

## Reproducing the lab

Start with the [routing baseline](configs/) and [deployment notes](docs/design.md). The [overlay and filter examples](reference/) document the proposed tenant services separately. Follow the [verification plan](docs/validation.md) to compare the offline results with live Junos behavior.
