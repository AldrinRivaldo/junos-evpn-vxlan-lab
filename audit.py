"""Static inventory and peer checks for this repository's Junos set format."""
from pathlib import Path
from ipaddress import ip_interface
from collections import defaultdict
import re
import csv

root = Path(__file__).resolve().parent
configs = {p.stem: p.read_text() for p in (root/'configs').glob('*.set')}
nets, owners, peers, asn = defaultdict(list), {}, {}, {}
def check(ok, detail):
    if not ok:
        raise ValueError(detail)

for node, text in configs.items():
    check(text.startswith('set system host-name '+node+'\n'), node)
    asn[node] = re.search(r'autonomous-system (\d+)', text)[1]
    for port, addr in re.findall(r'interfaces (\S+) unit 0 family inet address (\S+)', text):
        ip = ip_interface(addr)
        check(str(ip.ip) not in owners, addr)
        owners[str(ip.ip)] = node
        if port == 'lo0':
            check(ip.network.prefixlen == 32, addr)
        else:
            check(ip.network.prefixlen == 31, addr)
            nets[ip.network].append((node,port))
    check(' disable' not in text, node)
with (root/'topology/links.csv').open() as f:
    drawn = {frozenset(x[:-2] for x in row) for row in list(csv.reader(f))[1:]}
actual = set()
for net, ends in nets.items():
    check(len(ends)==2, net)
    actual.add(frozenset(n for n,p in ends))
    if str(net).startswith('10.10.'):
        for n,p in ends:
            check(f'ospf area 0.0.0.0 interface {p}.0 interface-type p2p' in configs[n], (n,p))
check(len(nets)==15 and actual==drawn and len(owners)==40, 'Address inventory')
for n,text in configs.items():
    for group,addr in re.findall(r'bgp group (\S+) neighbor (\S+)',text):
        other = owners[addr]
        base = 'bgp group '+group+' '
        kind = 'internal' if asn[n]==asn[other] else 'external'
        check(base+'type '+kind in text, (n,other))
        if kind=='external':
            check(base+'peer-as '+asn[other] in text, (n,other))
        peers[n,other] = (kind,base+'family evpn signaling' in text)
for (a,b), props in peers.items():
    check(peers.get((b,a))==props, (a,b))
check(len(peers)==32 and sum(v[1] for v in peers.values())==18, 'Peer counts')
print('10 nodes | 15 paired /31 links match drawing | 40 unique addresses')
print('16 reciprocal BGP pairs by node | 9 EVPN pairs | static checks only')
