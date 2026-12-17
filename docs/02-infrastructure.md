# Virtualization, firewall and hybrid cloud

**Report basis:** Sections 3.1–3.4. This guide summarizes the implementation; commands are reproduction/inspection examples unless noted otherwise.

## Virtualization

PVE used a bridged upstream `vmbr0` (192.168.122.48/24) and VLAN-aware internal `vmbr1` (192.168.100.1/24). VMs 101–103 are the protected systems; VM 100 is excluded from the main backup policy. PBS is an independent Libvirt VM, not a guest of PVE.

```bash
ip -br address
ip route
pvesm status
```

![Proxmox bridges](../screenshots/pve-network-bridges.png)

## OPNsense

The configured interfaces included WAN, LAN, productionzone, backupzone, MGMTzone and EMPLOYEESzone. Hybrid outbound NAT was used to preserve generated rules while introducing a manual WAN translation for the private Azure DC (`10.60.2.20/32`). The complete final firewall rule set was not captured.

| CHILD traffic selector | Local | Remote |
| --- | --- | --- |
| Transit | 192.168.100.0/24 | 10.60.0.0/16 |
| Production | 192.168.10.0/24 | 10.60.0.0/16 |
| Forced-tunnel experiment | 0.0.0.0/0 | 10.60.2.20/32 |

![CHILD SA configuration](../screenshots/ipsec-child-sa.png)

Enabled entries are not evidence of all SAs being established. The broad selector was used for the forced-tunnel experiment and needs careful route/policy review.

## Azure deployment

The lab used East US, a RouteBased Generation1 VpnGw1AZ VPN gateway with a static public IP, and a private Windows Server VM (Standard_D2s_v4). Azure DC02 had no public IP. The server and client NSGs were associated with their subnets; a complete hardened NSG/firewall matrix was not demonstrated.

See [Azure command excerpts](../configurations/azure/README.md). The key stages were resource group, VNet/subnets, NSGs, private NIC/VM, VPN gateway and local network gateway, S2S connection and forced-tunnel route. The VPN connection reported `Connected` during the lab. The local gateway included transit and production prefixes.

From Azure DC02 the report records:

```powershell
ping 1.1.1.1
ping 192.168.10.10
Test-NetConnection 1.1.1.1 -Port 443
```

ICMP packet loss was 0% for both destinations, with average RTTs of 238 ms and 149 ms respectively. This is a point-in-time result, not a sustained network performance measurement. The screenshot shows unsuccessful TCP 443 checks before the successful ICMP replies. TCP 443 was subsequently reported operational, but the successful raw TCP output was not bundled. The screenshot therefore supports ICMP connectivity, not HTTPS success.

![Original connectivity output](../screenshots/azure-connectivity.png)

Do not reuse historical peer addresses, credentials or public routes from an unrelated deployment. Azure resources may incur charges; plan cleanup and access controls before creating them.
