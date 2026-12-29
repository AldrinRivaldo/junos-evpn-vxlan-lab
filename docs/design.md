# Design decisions and reproduction notes

## Routing baseline

The ten files in [configs](../configs/) contain candidate set commands. Before loading any file into a disposable lab, check the image with `show version` and map each GNS3 adapter to a data interface using `show interfaces terse`. The em labels represent the original plan. Preserve the management port. Use an existing initialized lab configuration, review `show | compare` and run `commit check` before committing any change.

1. Establish /31 links and /32 loopbacks. Run OSPF area 0 only between leaves and spines. Check four full neighbors per spine and two per leaf.
2. Bring up WAN BGP. The edges use static routes to one another's loopbacks over 172.16.0.4/31 and rewrite the iBGP next hop to self. Test 0.0.0.0/0 on EDGE-2 while both providers are up, then with ISP-A offline.
3. Establish EVPN signaling over loopbacks. Each spine uses a client group with a cluster ID and a separate non-client group for the other spine. A session can be established with zero tenant routes at this stage.
4. Check the image's supported switching, VXLAN MTU and gateway model before building the tenant services. The baseline does not extend the WAN default into a tenant VRF.

| Direction | Accepted prefix | Policy intent |
| --- | --- | --- |
| Provider to edge | 0.0.0.0/0 exact | Local preference 200 for A and 100 for B within AS 65000 |
| Edge to provider | 203.0.113.0/24 only | Reject tenant, transit and default routes |
| Edge to edge | Default only | Share the preferred exit |
| Edge to spine | Default only | Keep provider tables out of the fabric |
| Spine to edge | None | No upstream tenant export in this baseline |

The default discard routes on the ISPs and the service discard routes on both edges simulate route origination. Traffic matching those discard routes terminates there. No Internet service is provided. Preference 200 does not cross the eBGP boundary. The earlier /25 routes, reverse default advertisements and failure-test disable commands were removed. Community tagging and prepending remain optional experiments.

## Tenant design

| Segment | Port in plan | Host addresses | Gateway | VLAN | L2 VNI | VRF / L3 VNI |
| --- | --- | --- | --- | ---: | ---: | --- |
| APP | LEAF-1 and LEAF-2 em2 | 10.10.10.11, .12 | 10.10.10.1 | 110 | 10110 | PROD / 50000 |
| WEB | LEAF-3 em2 | 10.10.20.11 | 10.10.20.1 | 120 | 10120 | PROD / 50000 |
| DATABASE | LEAF-4 em2 | 10.10.30.11 | 10.10.30.1 | 130 | 10130 | PROD / 50000 |
| MANAGEMENT | LEAF-1 em3 | 10.10.40.10 | 10.10.40.1 | 140 | 10140 | MGMT / 50001 |

All four host subnets use /24. The planned route targets use target:65110 followed by the relevant VNI, for example target:65110:10110. Each L3 RD combines the local leaf loopback and the L3 VNI.

**APP-1 to APP-2** crosses the fabric in VNI 10110. Check local MAC learning, a remote EVPN Type 2 route and Type 3 membership on both VTEPs. Check transport to the remote loopback before investigating VXLAN.

**APP-1 to WEB-1** requires an IRB lookup in PROD. The target design uses edge routing and a symmetric overlay with Type 5 prefix exchange. Verify the selected MAC-VRF and IP-VRF model on the actual release before assigning L3 VNIs.

## Why the examples are separate

[Overlay excerpts](../reference/overlay.txt) combine an early default-switching design with symmetric IRB examples. They lack a verified MAC-VRF implementation. Use a supported virtual gateway with unique local IRB addresses on the two APP leaves or redesign around a single gateway. Never duplicate a plain gateway address on both leaves.

[Filter excerpts](../reference/filters.txt) span several leaves. Review each filter on its ingress IRB before attachment. Their stateless rules require explicit return-path checks. An allow term cannot create a route between MGMT and PROD. Keep the VRFs isolated until the exact management destinations and return routes have been approved. The broad /16 example includes infrastructure addresses and needs narrowing.

## Platform references

- [Juniper EVPN User Guide](https://www.juniper.net/documentation/us/en/software/junos/evpn/evpn.pdf)
- [Juniper community vQFX lab](https://community.juniper.net/discussion/evpn-vxlan-on-vqfx-eve-ng-lab)
- [vJunos-switch documentation](https://www.juniper.net/documentation/product/us/en/vjunos-switch/)
