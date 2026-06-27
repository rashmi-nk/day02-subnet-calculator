# Day 02 — Subnet Calculator & IP Inventory Tool

A CLI tool that parses CIDR subnets, calculates all network details,
and exports a full IP inventory to JSON and CSV. Built for NOC and
network engineering workflows.

## What it does

- Accepts a single CIDR or a file with multiple CIDRs
- Calculates: network/broadcast address, subnet/wildcard mask, usable host range
- Classifies IPs (Class A/B/C, private/public)
- Exports full host lists per subnet to JSON
- Exports summary table to CSV
- Handles edge cases: host bits set in input, /30 and /31 links, /32 loopbacks

## Usage

```bash
# Single subnet — detailed view
python subnet_calculator.py --cidr 192.168.1.0/24

# Multiple subnets from file — summary table
python subnet_calculator.py --file subnets.txt

# Custom output filename
python subnet_calculator.py --file subnets.txt --output my_inventory

# Skip exports
python subnet_calculator.py --cidr 10.0.0.0/8 --no-json --no-csv
```

## Sample output

```
                   Subnet Details
                CIDR: 192.168.1.0/24
────────────────────────────────────────────────────
  Network address        192.168.1.0
  Broadcast address      192.168.1.255
  Subnet mask            255.255.255.0
  Wildcard mask          0.0.0.255
  Prefix length          /24
  IP class               C
  Private range          Yes
  Total addresses        256
  Usable hosts           254
  First host             192.168.1.1
  Last host              192.168.1.254
────────────────────────────────────────────────────
```

## Skills learned

- `ipaddress` stdlib module — IPv4Network, hosts(), netmask, hostmask
- `strict=False` for forgiving CIDR parsing
- Edge cases: /30 point-to-point, /31 RFC 3021, /32 host routes
- `argparse` mutually exclusive groups (`--cidr` vs `--file`)
- `json.dump()` with `indent=2` for readable output
- `csv.DictWriter` with `extrasaction="ignore"` to filter fields

## Files

| File | Purpose |
|------|---------|
| `subnet_calculator.py` | Main script |
| `subnets.txt` | Sample CIDR list |
| `subnet_report.json` | Auto-generated JSON (full host lists) |
| `subnet_report.csv` | Auto-generated CSV (summary) |
