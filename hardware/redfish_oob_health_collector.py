#!/usr/bin/env python3
"""Collects server hardware health (System, Thermal, Power) from HPE iLO and Dell iDRAC via Redfish API.

Author: Waleed Abdel Wanis Hassan (Eng-WaleedHassan)
"""
import argparse
import datetime
import json
import os
from pathlib import Path
from typing import Any, Dict

import requests


def poll_host(host: Dict[str, Any], user: str, password: str, verify_ssl: bool = False) -> Dict[str, Any]:
    base = f"https://{host['oob_ip']}/redfish/v1/Systems"
    res = {
        "name": host["name"],
        "vendor": host["vendor"],
        "oob_ip": host["oob_ip"],
        "health": "UNKNOWN",
        "model": None,
        "power_state": None,
        "error": None,
    }
    try:
        r = requests.get(base, auth=(user, password), verify=verify_ssl, timeout=10)
        r.raise_for_status()
        members = r.json().get("Members", [])
        if members:
            sys_url = f"https://{host['oob_ip']}{members[0]['@odata.id']}"
            s = requests.get(sys_url, auth=(user, password), verify=verify_ssl, timeout=10).json()
            res["model"] = s.get("Model")
            res["power_state"] = s.get("PowerState")
            res["health"] = s.get("Status", {}).get("Health", "UNKNOWN")
    except Exception as exc:
        res["health"] = "UNREACHABLE"
        res["error"] = str(exc)
    return res


def main() -> int:
    parser = argparse.ArgumentParser(description="Poll HPE iLO / Dell iDRAC Redfish health.")
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    user = os.getenv("OOB_USER", "")
    pw = os.getenv("OOB_PASS", "")
    if not user or not pw:
        raise SystemExit("Set OOB_USER and OOB_PASS environment variables first.")

    hosts = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    report = {
        "generated_utc": datetime.datetime.utcnow().isoformat() + "Z",
        "hosts": [poll_host(h, user, pw) for h in hosts],
    }
    for h in report["hosts"]:
        print(f"[{h['health']}] {h['name']} ({h['oob_ip']}) | {h['model']}")
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
