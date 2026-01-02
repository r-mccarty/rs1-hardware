# BOM Management with gitplm

This document covers the parts management workflow using gitplm.

## Overview

We use [gitplm](https://github.com/git-plm/gitplm) for PLM (Product Lifecycle Management):

- Parts stored in CSV files (version controlled)
- IPNs (Internal Part Numbers) provide stable references
- BOMs generated from schematics + partmaster
- Manufacturing releases tracked in git

## IPN System

### Format: `CCC-NNN-VVVV`

- **CCC**: Category (3 letters)
- **NNN**: Sequential number (3 digits)
- **VVVV**: Variation (4 digits)

### Categories

| Code | Description | Example |
|------|-------------|---------|
| PCA | Printed Circuit Assembly | PCA-001-0001 |
| PCB | Bare PCB | PCB-001-0001 |
| ASY | Mechanical Assembly | ASY-001-0001 |
| FIX | Test Fixture | FIX-001-0001 |
| DOC | Documentation | DOC-001-0001 |
| RES | Resistor | RES-001-0005 |
| CAP | Capacitor | CAP-001-0003 |
| ICP | Processor/SoC | ICP-001-0001 |
| ICR | Voltage Regulator | ICR-001-0001 |
| CON | Connector | CON-001-0001 |
| SEN | Sensor | SEN-001-0001 |

## Database Structure

```
database/
├── partmaster.csv    # High-level assemblies and key parts
├── resistors.csv     # All resistor values
├── capacitors.csv    # All capacitor values
├── ics.csv           # ICs, regulators, processors
├── connectors.csv    # Connectors and headers
├── sensors.csv       # Sensors and modules
└── parts.sqlite3     # Generated SQLite (for KiCad)
```

## Adding New Parts

### 1. Determine Category and IPN

```bash
# Find next available IPN in category
grep "^RES-002" database/resistors.csv | tail -1
# RES-002-0009 -> next is RES-002-0010
```

### 2. Add to CSV

Edit the appropriate CSV file:

```csv
IPN,Description,Manufacturer,MPN,LCSC,Value,Package
RES-002-0010,Resistor 47K 0603 1%,Uniroyal,0603WAF4702T5E,C25819,47K,0603
```

### 3. Rebuild Database

```bash
python scripts/build-database.py
```

### 4. Verify in KiCad

Open KiCad and check the new part appears in the database library.

## LCSC Part Selection

### Prefer Basic Parts

JLCPCB has lower assembly fees for "Basic" parts:
- Pre-stocked at JLCPCB facility
- Marked in LCSC as "Basic Part"
- Common values: 0402/0603 resistors, MLCC capacitors

### Check Stock Before Ordering

```bash
python scripts/sync-lcsc.py --database-dir database
```

### Add LCSC Part Numbers

Every component should have an LCSC number in the database.
If not available on LCSC, leave blank and note in Description.

## Creating Releases

### Using gitplm

```bash
# Install gitplm
go install github.com/git-plm/gitplm@latest

# Create release for RS-1 main board
gitplm -release PCA-001-0001
```

This will:
1. Read source files from `boards/rs1-main/`
2. Apply transforms from `PCA-001.yml`
3. Run hooks (generate Gerbers, BOM, etc.)
4. Output to `releases/PCA-001-0001/`

### Release YAML Configuration

```yaml
# boards/rs1-main/PCA-001.yml

copy:
  - rs1-main.kicad_pro
  - rs1-main.kicad_sch

hooks:
  - name: gerbers
    command: kicad-cli pcb export gerbers ...

required:
  - gerbers/rs1-main-F_Cu.gbr
  - rs1-main-bom.csv
```

### Version Control

Tag releases in git:

```bash
git add releases/PCA-001-0001/
git commit -m "Release PCA-001-0001: RS-1 Main Board Rev A"
git tag PCA-001-0001
git push --tags
```

## BOM Workflow

### Design Phase

1. Place components from KiCad Database Library
2. IPN automatically captured in schematic symbol
3. Additional fields (Value, MPN) linked from database

### Release Phase

1. Export BOM from KiCad (or use gitplm hook)
2. gitplm merges with partmaster to add MPN, LCSC, etc.
3. Output formatted for JLCPCB

### Updating Parts

If a part becomes obsolete:
1. Find replacement in LCSC
2. Create new IPN variation (e.g., RES-001-0001 → RES-001-0002)
3. Update schematic to use new IPN
4. Old IPN remains in database (for reference)

## Best Practices

1. **Never reuse IPNs** - Create new variations instead
2. **Keep descriptions consistent** - Follow existing format
3. **Verify LCSC stock** - Before releasing for manufacturing
4. **Use Basic parts** - When possible, for lower assembly cost
5. **Document changes** - Use git commit messages
