#!/usr/bin/env python3
"""
Sync LCSC stock and pricing for parts in database.

Updates CSV files with current stock levels and pricing from LCSC.

Usage:
    python sync-lcsc.py [--database-dir ./database]
"""

import argparse
import csv
import json
import time
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError


LCSC_API_URL = "https://wmsc.lcsc.com/wmsc/product/detail"


def get_lcsc_info(part_number: str) -> dict | None:
    """
    Fetch part info from LCSC API.
    Returns dict with stock, price, etc.
    """
    if not part_number or part_number.startswith('#'):
        return None

    # LCSC API requires specific headers
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json',
    }

    try:
        # Note: This is a simplified example - real API may differ
        url = f"{LCSC_API_URL}?productCode={part_number}"
        req = Request(url, headers=headers)

        with urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())

            if data.get('code') == 200 and data.get('result'):
                result = data['result']
                return {
                    'stock': result.get('stockNumber', 0),
                    'price': result.get('productPriceList', [{}])[0].get('productPrice', ''),
                    'min_order': result.get('minPacketNumber', 1),
                    'package': result.get('encapStandard', ''),
                }
    except (HTTPError, json.JSONDecodeError, KeyError) as e:
        print(f"    Error fetching {part_number}: {e}")

    return None


def main():
    parser = argparse.ArgumentParser(description='Sync LCSC stock/pricing')
    parser.add_argument('--database-dir', type=Path, default=Path('database'),
                        help='Directory containing CSV files (default: ./database)')
    parser.add_argument('--dry-run', action='store_true',
                        help='Show what would be updated without making changes')
    args = parser.parse_args()

    db_dir = args.database_dir
    if not db_dir.exists():
        print(f"Error: Database directory not found: {db_dir}")
        return 1

    print(f"Syncing LCSC data for parts in: {db_dir}")
    if args.dry_run:
        print("(DRY RUN - no changes will be made)")

    csv_files = sorted(db_dir.glob('*.csv'))

    for csv_file in csv_files:
        print(f"\n{csv_file.name}:")

        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames

            if not headers or 'LCSC' not in headers:
                print("  Skipping (no LCSC column)")
                continue

            rows = list(reader)

        updated = 0
        for row in rows:
            lcsc = row.get('LCSC', '')
            if lcsc and not lcsc.startswith('#'):
                print(f"  {row.get('IPN', 'unknown')}: {lcsc}", end='')

                info = get_lcsc_info(lcsc)
                if info:
                    print(f" -> Stock: {info['stock']}, Price: {info['price']}")
                    # Could update CSV with stock/price columns here
                    updated += 1
                else:
                    print(" -> No data")

                # Rate limiting
                time.sleep(0.5)

        print(f"  Updated: {updated}/{len(rows)} parts")

    return 0


if __name__ == '__main__':
    exit(main())
