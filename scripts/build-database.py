#!/usr/bin/env python3
"""
Build SQLite database from CSV files for KiCad Database Libraries.

Usage:
    python build-database.py [--database-dir ./database]
"""

import argparse
import csv
import sqlite3
from pathlib import Path


def csv_to_sqlite(csv_file: Path, conn: sqlite3.Connection) -> int:
    """Import a CSV file into SQLite table."""
    table_name = csv_file.stem  # e.g., resistors.csv -> resistors

    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        if not headers:
            print(f"  Skipping {csv_file.name}: no headers found")
            return 0

        # Create table
        columns = ', '.join([f'"{h}" TEXT' for h in headers])
        conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
        conn.execute(f'CREATE TABLE "{table_name}" ({columns})')

        # Insert rows
        placeholders = ', '.join(['?' for _ in headers])
        insert_sql = f'INSERT INTO "{table_name}" VALUES ({placeholders})'

        rows = list(reader)
        for row in rows:
            values = [row.get(h, '') for h in headers]
            conn.execute(insert_sql, values)

        conn.commit()
        return len(rows)


def main():
    parser = argparse.ArgumentParser(description='Build SQLite database from CSV parts files')
    parser.add_argument('--database-dir', type=Path, default=Path('database'),
                        help='Directory containing CSV files (default: ./database)')
    args = parser.parse_args()

    db_dir = args.database_dir
    if not db_dir.exists():
        print(f"Error: Database directory not found: {db_dir}")
        return 1

    db_file = db_dir / 'parts.sqlite3'
    print(f"Building database: {db_file}")

    # Remove existing database
    if db_file.exists():
        db_file.unlink()

    conn = sqlite3.connect(db_file)

    # Process all CSV files
    csv_files = sorted(db_dir.glob('*.csv'))
    total_rows = 0

    for csv_file in csv_files:
        rows = csv_to_sqlite(csv_file, conn)
        print(f"  {csv_file.name}: {rows} rows")
        total_rows += rows

    conn.close()
    print(f"\nDone! Total: {len(csv_files)} tables, {total_rows} parts")
    return 0


if __name__ == '__main__':
    exit(main())
