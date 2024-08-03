#!/usr/bin/env python3
"""Models N+1 virtualization cluster resilience across RAM, vCPU consolidation ratio, and SAN storage.

Author: Waleed Abdel Wanis Hassan (Eng-WaleedHassan)
"""
import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute N+1 cluster headroom.")
    parser.add_argument("--input", required=True, help="JSON cluster specification")
    parser.add_argument("--output", default="", help="Optional Markdown report path")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    hosts = data["hosts"]
    n_hosts = len(hosts)
    total_ram = sum(h["ram_gb"] for h in hosts)
    total_pcpu = sum(h["pcpus"] for h in hosts)

    largest_ram = max(h["ram_gb"] for h in hosts)
    largest_pcpu = max(h["pcpus"] for h in hosts)

    n1_ram = total_ram - largest_ram
    n1_pcpu = total_pcpu - largest_pcpu

    ram_util_n1 = round((data["allocated_ram_gb"] / n1_ram) * 100, 1) if n1_ram else 999.0
    vcpu_ratio_n1 = round(data["allocated_vcpus"] / n1_pcpu, 2) if n1_pcpu else 99.0
    san_util = round((data["san_used_tb"] / data["san_usable_tb"]) * 100, 1)

    status = "HEALTHY"
    if ram_util_n1 > 85 or vcpu_ratio_n1 > 4.0 or san_util > 80:
        status = "EXPANSION_REQUIRED"

    md = "\n".join([
        f"# N+1 Virtualization Capacity Report — `{data['cluster_name']}`",
        "",
        f"- **Cluster Status**: **{status}**",
        f"- **Host Count**: {n_hosts} nodes (N+1 surviving capacity: {n_hosts - 1} nodes)",
        "",
        "| Resource Metric | Total Cluster | N+1 Surviving Capacity | Current Workload | N+1 Utilization |",
        "| :--- | ---: | ---: | ---: | ---: |",
        f"| Memory (RAM) | {total_ram} GB | {n1_ram} GB | {data['allocated_ram_gb']} GB | **{ram_util_n1}%** |",
        f"| Compute (pCPU -> vCPU) | {total_pcpu} cores | {n1_pcpu} cores | {data['allocated_vcpus']} vCPUs | **{vcpu_ratio_n1}:1** |",
        f"| SAN Storage | {data['san_usable_tb']} TB | {data['san_usable_tb']} TB | {data['san_used_tb']} TB | **{san_util}%** |",
        "",
        "Threshold policy: RAM under 85% in N+1, vCPU:pCPU under 4:1, SAN under 80%.",
        "",
    ])

    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
        print(f"Capacity report saved to {out} (Status: {status})")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
