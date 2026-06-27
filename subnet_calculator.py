#!/usr/bin/env python3
"""
Day 02: Subnet Calculator & IP Inventory Tool
==============================================
Parse CIDR subnets, calculate network details,
list usable hosts, and export to JSON + CSV.

Usage:
    python subnet_calculator.py --cidr 192.168.1.0/24
    python subnet_calculator.py --file subnets.txt
    python subnet_calculator.py --cidr 10.0.0.0/8 --output results.json
"""

import argparse
import csv
import json
import ipaddress
from datetime import datetime
from pathlib import Path


# ── core calculation ────────────────────────────────────────────────────────

def calculate_subnet(cidr: str) -> dict:
    """
    Given a CIDR string like '192.168.1.0/24', return a full
    breakdown of the subnet — network, broadcast, usable range,
    mask, wildcard, and the full host list.
    """
    try:
        # strict=False means 192.168.1.50/24 is accepted and normalised
        # to 192.168.1.0/24 automatically — forgiving of user input
        network = ipaddress.IPv4Network(cidr, strict=False)
    except ValueError as e:
        return {"cidr": cidr, "error": str(e)}

    prefix = network.prefixlen
    total_addresses = network.num_addresses

    # /31 and /32 are special cases (point-to-point & loopback)
    if prefix >= 31:
        usable_hosts = list(network.hosts()) or [network.network_address]
        usable_count = len(usable_hosts)
    else:
        usable_hosts = list(network.hosts())   # excludes network + broadcast
        usable_count = network.num_addresses - 2

    return {
        "cidr":              str(network),
        "network_address":   str(network.network_address),
        "broadcast_address": str(network.broadcast_address),
        "subnet_mask":       str(network.netmask),
        "wildcard_mask":     str(network.hostmask),
        "prefix_length":     prefix,
        "total_addresses":   total_addresses,
        "usable_hosts":      usable_count,
        "first_host":        str(usable_hosts[0])  if usable_hosts else "N/A",
        "last_host":         str(usable_hosts[-1]) if usable_hosts else "N/A",
        "ip_class":          _get_ip_class(str(network.network_address)),
        "is_private":        network.is_private,
        "host_list":         [str(h) for h in usable_hosts],
        "timestamp":         datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def _get_ip_class(ip: str) -> str:
    """Classify IP into A / B / C / D / E based on first octet."""
    first_octet = int(ip.split(".")[0])
    if first_octet < 128:   return "A"
    if first_octet < 192:   return "B"
    if first_octet < 224:   return "C"
    if first_octet < 240:   return "D (Multicast)"
    return "E (Reserved)"


# ── input helpers ───────────────────────────────────────────────────────────

def load_cidrs_from_file(path: str) -> list[str]:
    """Read CIDR entries from a text file, skipping comments/blanks."""
    cidrs = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            cidrs.append(line)
    return cidrs


# ── output helpers ──────────────────────────────────────────────────────────

def print_subnet_table(result: dict) -> None:
    """Pretty-print a single subnet result to the terminal."""
    if "error" in result:
        print(f"\n  [ERROR] {result['cidr']}: {result['error']}")
        return

    width = 52
    sep = "─" * width

    print(f"\n{'Subnet Details':^{width}}")
    print(f"{'CIDR: ' + result['cidr']:^{width}}")
    print(sep)

    rows = [
        ("Network address",   result["network_address"]),
        ("Broadcast address", result["broadcast_address"]),
        ("Subnet mask",       result["subnet_mask"]),
        ("Wildcard mask",     result["wildcard_mask"]),
        ("Prefix length",     f"/{result['prefix_length']}"),
        ("IP class",          result["ip_class"]),
        ("Private range",     "Yes" if result["is_private"] else "No"),
        ("Total addresses",   f"{result['total_addresses']:,}"),
        ("Usable hosts",      f"{result['usable_hosts']:,}"),
        ("First host",        result["first_host"]),
        ("Last host",         result["last_host"]),
    ]

    for label, value in rows:
        print(f"  {label:<22} {value}")

    print(sep)

    # Show host list only for small subnets (≤ /28 = 14 hosts)
    if result["prefix_length"] >= 28 and result["host_list"]:
        print(f"  Usable host list:")
        for ip in result["host_list"]:
            print(f"    {ip}")
        print(sep)


def print_summary_table(results: list[dict]) -> None:
    """Print a compact multi-subnet summary table."""
    valid = [r for r in results if "error" not in r]
    errors = [r for r in results if "error" in r]

    if not valid:
        print("\nNo valid subnets to display.")
        return

    col = {"cidr": 20, "mask": 16, "usable": 10, "first": 15, "last": 15}
    header = (
        f"{'CIDR':<{col['cidr']}} {'MASK':<{col['mask']}} "
        f"{'USABLE':<{col['usable']}} {'FIRST HOST':<{col['first']}} {'LAST HOST':<{col['last']}}"
    )
    sep = "─" * len(header)

    print(f"\n{'Subnet Summary':^{len(header)}}")
    print(sep)
    print(header)
    print(sep)

    for r in valid:
        print(
            f"{r['cidr']:<{col['cidr']}} {r['subnet_mask']:<{col['mask']}} "
            f"{r['usable_hosts']:<{col['usable']},} "
            f"{r['first_host']:<{col['first']}} {r['last_host']:<{col['last']}}"
        )

    print(sep)
    total_usable = sum(r["usable_hosts"] for r in valid)
    print(f"  {len(valid)} subnet(s)  ·  {total_usable:,} total usable IPs\n")

    if errors:
        print("Errors:")
        for e in errors:
            print(f"  {e['cidr']}: {e['error']}")


def save_json(results: list[dict], path: str) -> None:
    """Save full results (including host lists) to JSON."""
    with open(path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"JSON saved  → {path}")


def save_csv(results: list[dict], path: str) -> None:
    """Save summary results (no host list) to CSV."""
    fieldnames = [
        "cidr", "network_address", "broadcast_address", "subnet_mask",
        "wildcard_mask", "prefix_length", "ip_class", "is_private",
        "total_addresses", "usable_hosts", "first_host", "last_host", "timestamp",
    ]
    valid = [r for r in results if "error" not in r]
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(valid)
    print(f"CSV saved   → {path}")


# ── main ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Subnet calculator and IP inventory tool."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--cidr",  help="Single CIDR, e.g. 192.168.1.0/24")
    group.add_argument("--file",  help="Text file with one CIDR per line")

    parser.add_argument("--output", default="subnet_report",
                        help="Output filename base (no extension). Default: subnet_report")
    parser.add_argument("--no-csv",  action="store_true", help="Skip CSV export")
    parser.add_argument("--no-json", action="store_true", help="Skip JSON export")
    args = parser.parse_args()

    # Gather CIDRs
    if args.cidr:
        cidrs = [args.cidr]
    else:
        cidrs = load_cidrs_from_file(args.file)
        if not cidrs:
            print("No CIDRs found in file. Exiting.")
            return

    print(f"Processing {len(cidrs)} subnet(s)…")

    results = []
    for cidr in cidrs:
        print(f"  Calculating {cidr}…", end=" ", flush=True)
        r = calculate_subnet(cidr)
        results.append(r)
        if "error" in r:
            print(f"ERROR — {r['error']}")
        else:
            print(f"{r['usable_hosts']:,} usable hosts")

    # Display
    if len(results) == 1:
        print_subnet_table(results[0])
    else:
        print_summary_table(results)

    # Export
    if not args.no_json:
        save_json(results, f"{args.output}.json")
    if not args.no_csv:
        save_csv(results, f"{args.output}.csv")


if __name__ == "__main__":
    main()
