# Junos validation plan

## Platform and evidence

The GNS3 diagram is the source for the topology model. The Junos files were reconstructed from the design with AI assistance. The recorded results cover configuration consistency and graph connectivity. Live forwarding and EVPN learning remain unverified.

The original routing platform was Junos Olive. The replacement image and release are undocumented. [Juniper vQFX](https://community.juniper.net/discussion/evpn-vxlan-on-vqfx-eve-ng-lab) is a reference for the switching design. Symmetric IRB and Type 5 support depend on the selected release.

1. On each node, record the model and Junos release from `show version`. Compare them with the GNS3 appliance template and image filename.
2. Match the original `em*` labels to data interfaces with `show interfaces terse`. Keep management interfaces separate.
3. Validate the overlay on the identified release before combining it with the routing baseline. Check MAC-VRF support, gateway addressing and the forwarding path between APP-1 and APP-2.

## BGP autonomous systems

The drawing labels the edges and ISP-A as AS 65100. The configuration uses AS 65000 at both edges and AS 65100 at ISP-A, making the provider session external. ISP-B uses AS 65200 and the fabric uses AS 65110.

## Control-plane and forwarding checks

The following checks apply to a running lab. Command availability varies by Junos release.

| Question | Evidence | What to look for |
| --- | --- | --- |
| Which nodes run Junos? | `show version` and `show interfaces terse` | Map device, release, interfaces and addresses. |
| Which peers are up? | `show ospf neighbor` and `show bgp summary` where configured | Match expected neighbors and peer AS numbers to the design. |
| Is ECMP installed? | `show route <remote-loopback> detail` and `show route forwarding-table destination <remote-loopback>` | Compare routing candidates with installed forwarding next hops on the source leaf. |
| Did policy affect route selection? | Capture the same prefix before and after one policy change. | Compare local preference, AS path, communities and selected next hop. |
| Is the overlay working? | On supported VTEPs, collect `show evpn database`, `show route table bgp.evpn.0` and a host connectivity test. | Match a learned remote MAC to the expected VNI and remote VTEP. |

## Single-spine test in the isolated lab

1. Identify two test endpoints on separate leaves. Record their addresses, VLAN, VNI and baseline reachability.
2. Start a timestamped ping and record the forwarding entry for the remote VTEP.
3. Stop one spine in GNS3. Record the surviving next hop and count lost replies.
4. Restore the spine and verify the baseline has returned before testing the second spine.
5. Record the ping interval alongside loss counts.

## Service acceptance criteria

The service tests require an active overlay, attached filters and a working service. A successful connection from an allowed source establishes the control case for each denied flow.

| Observation point | Check | Expected outcome |
| --- | --- | --- |
| EDGE-1 | `show route advertising-protocol bgp 172.16.0.0` | Only 203.0.113.0/24 |
| EDGE-2 | `show route 0.0.0.0/0 exact detail` | Prefer A via EDGE-1, then B when A is withdrawn |
| LEAF-1 | `ping 10.255.1.12 source 10.255.1.11` | Remote VTEP loopback reachable before overlay work |
| LEAF-1 | `show route table bgp.evpn.0` | After host learning, correlate APP-2 MAC with LEAF-2 |
| APP-1 | `ping -c 5 10.10.10.12` | Same-segment reachability |
| APP-1 | `nc -vz -w 3 10.10.20.11 8443` | Allow with return traffic |
| APP-1 | `nc -vz -w 3 10.10.30.11 5432` | Deny and increment APP filter counter |
| WEB-1 | `nc -vz -w 3 10.10.30.11 5432` | Allow with return traffic |
| WEB-1 | `nc -vz -w 3 10.10.30.11 8443` | Deny and increment WEB filter counter |

Compare `show firewall` before and after each attempt. Check VRF routes independently. A timeout alone cannot distinguish a policy drop from a missing route or an unavailable service.
