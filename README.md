# VMware vSphere, Microsoft Hyper-V Clustering, SAN Storage & Hardware Operations

Complete datacenter compute and storage toolkit spanning **VMware vSphere / ESXi / vCenter (PowerCLI)**, **Microsoft Hyper-V Failover Clustering & CSVs**, **HPE ProLiant iLO & Dell PowerEdge iDRAC (Redfish API)**, **Dual-Fabric iSCSI MPIO / Fibre Channel SAN**, and **N+1 Failover Capacity Planning**.

## Reference Architecture

![Virtualization & SAN Architecture](docs/images/architecture.png)

## Implementation Workflow

![Virtualization & Capacity Rollout](docs/images/deployment-flow.png)

## Quick Start

```bash
# Run N+1 failover capacity planner across RAM, vCPU consolidation, and SAN storage
python3 capacity/cluster_n_plus_1_calculator.py --input capacity/sample_cluster.json --output reports/capacity-plan.md
```

```powershell
# Audit Hyper-V Failover Cluster CSV free space & stale checkpoints
./virtualization/Get-HyperVClusterHealth.ps1 -ClusterName "HV-CLU-PROD01"

# Audit VMware vCenter aged snapshots & low-space VMFS datastores
./virtualization/Get-VMwareClusterInventory.ps1 -VCenterServer "vcenter.corp.local" -SnapshotAgeDays 7
```

## Real-World Enterprise Context (Saudi Arabia & Egypt)

On-premises enterprise datacenter hosting ERP, Active Directory, and SQL workloads on VMware vSphere 8 / Hyper-V 2022 clusters backed by dual-controller iSCSI/FC SAN arrays in Riyadh and Cairo datacenters with N+1 failover capacity.

## Prerequisites & Target Environment

| Requirement | Specification |
|---|---|
| **Hypervisor** | Windows Server 2022 Hyper-V Failover Cluster & VMware vSphere 8 / vCenter |
| **Hardware Mgmt** | HPE iLO 5/6 or Dell iDRAC 9 with Redfish API enabled on dedicated OOB VLAN |
| **Tooling** | PowerShell 7+, VMware.PowerCLI, FailoverClusters module, Python 3.10+ |
| **Ports** | TCP 443 (vCenter/Redfish), TCP 3260 (iSCSI MPIO), TCP 5985/5986 (WinRM) |

## Quick-Start Implementation Steps

1. **Clone & Review Parameters:**
   ```bash
   git clone https://github.com/Eng-WaleedHassan/vmware-vsphere-hyperv-san-storage-ops.git
   cd vmware-vsphere-hyperv-san-storage-ops
   ```
2. **Run PowerShell Automation & Compliance Audits:**
   ```powershell
   .\virtualization\Get-HyperVClusterHealth.ps1
   .\virtualization\Get-VMwareClusterInventory.ps1
   ```
3. **Execute Python Tooling / Audits:**
   ```bash
   python3 capacity/cluster_n_plus_1_calculator.py
   python3 hardware/redfish_oob_health_collector.py
   ```
4. **Import Policies, Queries & Dashboards:**
   Import `capacity/sample_cluster.json`, `hardware/hosts.example.json` into Microsoft Sentinel / Defender XDR / Entra ID / Intune / Grafana and validate in Report-Only / Audit mode before enforcement.

## Post-Deployment Verification Commands

```bash
Get-ClusterNode | Format-Table Name, State; Get-ClusterSharedVolume
mpclaim -s -d  # Verify iSCSI MPIO paths are Active/Optimized
Get-VMHost | Select Name, ConnectionState, CpuUsageMhz, MemoryUsageGB
```

## Deployment Gotchas & Lessons Learned

- Set iSCSI path selection to Round Robin with IOPS=1 on flash SAN arrays and verify jumbo frames (MTU 9000) end-to-end with `vmkping -d -s 8972` before placing production datastores online.

## KSA & Egypt Multi-Site Topology & IP Plan

![vmware-vsphere-hyperv-san-storage-ops Topology](docs/images/topology-and-matrix.png)

## Enterprise IP Addressing & VLAN Allocation Plan (KSA & Egypt)

| Site / Segment | Subnet / CIDR | VLAN | Purpose & Security Zone |
|---|---|---|---|
| **Riyadh HQ — Core Servers & AD** | `10.10.10.0/24` | VLAN 10 | Domain Controllers, AD CS PKI, DNS/DHCP, Management |
| **Riyadh HQ — ERP & App Tier** | `10.10.20.0/24` | VLAN 20 | SQL Always On, VMware vCenter, ERP/SharePoint/RDS |
| **Riyadh HQ — Backup & Storage** | `10.10.30.0/24` | VLAN 30 | Veeam v12 Hardened Linux Immutable Repo, iSCSI/vSAN |
| **Cairo Operations / DR Site** | `10.20.10.0/24` | VLAN 10 | Cairo Local DC, Branch File Sync, Secondary Firewall |
| **Regional Branches (Jeddah/Dammam/Alex)** | `10.30.0.0/16` | VLAN 40 | Branch Users, POS/Kiosk, Branch Switching & Wi-Fi |
| **Azure UAE North Hub & Spokes** | `10.100.0.0/16` | Cloud VNet | GatewaySubnet, Azure Firewall, Private Endpoints, AVD |
| **Isolated OT / Medical IoT / Quarantine** | `10.90.0.0/24` | VLAN 90/999 | Zero-Trust Isolated Zone (No Direct Internet Egress) |


## Notion Workspace Integration

Import the bundled `notion/` folder (`notion/Notion-Project-Hub.md` + `notion/implementation-tasks.csv`) directly into **Notion** (*Settings → Import → Markdown & CSV*) for an interactive project hub and task board.

## Author, Services & Direct Contact

**Waleed Abdel Wanis Hassan Hassanin** — *Senior IT Infrastructure & Systems Engineer | Founder of ServaSpace*  
12+ years of hands-on enterprise experience across **Saudi Arabia (Riyadh — Council of Cooperative Societies, 2015–2024; Al Sabiqat Technical Consultant, 2024–Present)** and **Egypt (Cairo — Independent Senior Consultant & Founder of ServaSpace)**.

- **Personal CV & Portfolio Website:** [https://waleedhassan.servaspace.com](https://waleedhassan.servaspace.com) *(Official ATS Executive CV & PDF)*
- **Enterprise IT & Cloud Services:** [https://servaspace.com](https://servaspace.com)
- **WhatsApp (Primary):** [+20 103 7777 823](https://wa.me/201037777823)
- **WhatsApp (Secondary):** [+20 155 44 82 882](https://wa.me/201554482882)
- **LinkedIn:** [https://www.linkedin.com/in/Eng-WaleedHassan](https://www.linkedin.com/in/Eng-WaleedHassan)
- **GitHub:** [https://github.com/Eng-WaleedHassan](https://github.com/Eng-WaleedHassan)
- **Email:** [eng.waleedhassan12@gmail.com](mailto:eng.waleedhassan12@gmail.com)
- **Certifications:** Fortinet NSE 4 FortiOS (2026) | Microsoft SC-300, AZ-104, MD-102 (2026) | Cisco CCNP Enterprise | MCSE (Cloud, Productivity, SharePoint, Server) | MCSA | Veeam & VMware Enterprise Specialist
