# HPE ProLiant & Dell PowerEdge Hardware Lifecycle SOP

- Isolate **HPE iLO** and **Dell iDRAC** interfaces on the dedicated Out-of-Band Management VLAN (`VLAN 10`) with SNMPv3 / Redfish alerting enabled.
- Maintain a 6-month firmware cadence (SPP for HPE ProLiant, Dell Repository Manager / Lifecycle Controller for PowerEdge): always update BIOS, RAID controller firmware, and NIC drivers in maintenance mode one cluster node at a time.
- Keep one cold-spare enterprise SAS/NVMe drive on-site per disk type so degraded RAID arrays rebuild immediately without waiting on vendor RMA shipping.
