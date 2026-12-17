# Azure CLI — selected reproduction commands

These fragments reproduce selected stages described in the report, not the complete tested original deployment. Use your own authorized subscription, resource names, public peer address, credentials and budget. Verify quotas and current CLI parameters. Gateway creation and storage incur costs. The missing NSG, NIC, VM and gateway creation steps must be completed and reviewed separately.

```bash
RG=rg-menara-branch
az group create -n "$RG" -l eastus
az network vnet create -g "$RG" -n vnet-menara-branch \
  --address-prefixes 10.60.0.0/16 \
  --subnet-name subnet-servers --subnet-prefixes 10.60.2.0/24
az network vnet subnet create -g "$RG" --vnet-name vnet-menara-branch \
  -n GatewaySubnet --address-prefixes 10.60.255.0/27
```

After separately provisioning the gateway, configure an authorized local peer and both on-premises prefixes. Do not paste or commit secrets. Inspect the connection using:

```bash
az network vpn-connection show -g "$RG" -n conn-menara-ipsec \
  --query connectionStatus -o tsv
```

Forced tunneling used a route table with 0.0.0.0/0 next hop VirtualNetworkGateway, a gateway default site and a route-table association with the server subnet. OPNsense source NAT translated the Azure DC egress to WAN. Apply such routing only after reviewing management access and rollback.

The backup storage account was StorageV2 / Standard_LRS / Hot, HTTPS-only, TLS 1.2 minimum, public blob access disabled. Keep container access private and scope the upload service principal's read/write permissions to required containers. Delete permission was not granted; immutability was not implemented.
