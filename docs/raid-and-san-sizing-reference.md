# Enterprise RAID & SAN Sizing Reference
- **RAID 10**: Mandatory for SQL Server, Exchange, and high-write ERP databases (50% usable capacity, zero parity write penalty).
- **RAID 6**: Suitable for general file shares, archive LUNs, and backup repositories (tolerates two simultaneous drive failures during long rebuilds on 8TB+ NL-SAS drives).
- **Never use RAID 5 on large mechanical disks (> 2TB)**: URE probability during rebuild frequently causes a second drive drop and total array loss.
