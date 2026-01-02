# Manufacturing Guide

This guide covers ordering PCBs and assembled boards from JLCPCB.

## Prerequisites

- Generated Gerber files (from gitplm release or kicad-cli)
- BOM in JLCPCB format
- CPL (Component Placement List) file

## Generating Manufacturing Files

### Using gitplm (Recommended)

```bash
# Generate release package for RS-1 main board
gitplm -release PCA-001-0001

# Files will be in releases/PCA-001-0001/
```

### Manual Generation

```bash
# Generate Gerbers
kicad-cli pcb export gerbers \
  --output ./gerbers/ \
  boards/rs1-main/rs1-main.kicad_pcb

# Generate drill files
kicad-cli pcb export drill \
  --output ./gerbers/ \
  boards/rs1-main/rs1-main.kicad_pcb

# Generate position file for assembly
kicad-cli pcb export pos \
  --output ./rs1-main-cpl.csv \
  --format csv \
  --units mm \
  boards/rs1-main/rs1-main.kicad_pcb

# Generate BOM
python scripts/generate-jlcpcb-bom.py boards/rs1-main/ ./rs1-main-bom.csv
```

## JLCPCB Order Process

### 1. PCB Order

1. Go to [jlcpcb.com](https://jlcpcb.com)
2. Click "Order Now" and upload Gerber ZIP
3. Configure options:
   - **Layers**: 2 or 4 (as designed)
   - **PCB Thickness**: 1.6mm
   - **Surface Finish**: HASL or ENIG
   - **Copper Weight**: 1oz
   - **Remove Order Number**: Yes (for clean boards)

### 2. SMT Assembly

1. Enable "SMT Assembly" toggle
2. Select assembly side (Top or Both)
3. Upload files:
   - **BOM**: `rs1-main-bom.csv`
   - **CPL**: `rs1-main-cpl.csv`
4. Review component placements in 3D viewer
5. Confirm parts availability and pricing

### 3. Parts Sourcing

Parts are sourced from LCSC. The BOM includes LCSC part numbers.

**Basic vs Extended Parts**:
- **Basic**: Lower assembly fee, in-stock at JLCPCB
- **Extended**: Higher fee, sourced from LCSC warehouse

Check stock levels before ordering:
```bash
python scripts/sync-lcsc.py --database-dir database
```

## CPL Rotation Corrections

JLCPCB may require rotation corrections. Add to footprint properties:
- `JLCPCB Rotation Offset`: Rotation correction in degrees

Common corrections:
| Package | Typical Correction |
|---------|-------------------|
| SOT-23 | 180° |
| QFN | 0° or 90° |
| SOP | 0° |

## Quality Checklist

Before ordering, verify:

- [ ] Gerber files preview correctly in JLCPCB viewer
- [ ] All drill holes visible
- [ ] Silkscreen readable
- [ ] BOM parts all have LCSC numbers
- [ ] CPL coordinates match footprint centers
- [ ] No parts on exclusion list (battery, antenna, etc.)

## Order Tracking

After ordering:
1. Save order number in release notes
2. Track production at JLCPCB account
3. Typical lead time: 5-7 days (PCB) + 3-5 days (assembly)

## Test After Receipt

1. Visual inspection for solder defects
2. Power-on test using test fixture
3. Functional test per `docs/TESTING.md`
