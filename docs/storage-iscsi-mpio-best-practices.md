# Enterprise SAN / iSCSI MPIO Best Practices (Hyper-V & VMware)

- Dedicate **two physically separate switches/VLANs** for iSCSI storage traffic (`iSCSI-A` and `iSCSI-B`)—never route iSCSI through the perimeter firewall.
- Enable **Jumbo Frames (`MTU 9000`)** end-to-end (Host NIC -> Switch Ports -> SAN Controllers) and verify with `ping -f -l 8972 <SAN_IP>`.
- Configure MPIO policy to **Round Robin** on Windows Server and VMware ESXi for active-active SAN controllers.
- Separate RAID-10 LUNs for high-IOPS SQL/ERP databases from RAID-6 LUNs used for archival file shares and backups.
