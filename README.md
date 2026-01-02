# RS-1 Hardware (RoomSense One)

Hardware design files for the RoomSense One vision/radar sensor fusion device.

## Overview

RS-1 is a ceiling-mounted occupancy sensor combining:
- **SC3336** - 3MP MIPI camera with 120° FOV
- **LD2450** - 24GHz mmWave radar (0.2-6m range, 3 targets)
- **RV1106G3** - Rockchip SoC with 1.0 TOPS NPU

## Repository Structure

```
rs1-hardware/
├── boards/rs1-main/     # Main carrier board (RV1106 + sensors)
├── fixtures/test-jig/   # Pogo-pin test fixture
├── database/            # Parts database (gitplm)
├── symbols/             # Custom KiCad symbols
├── footprints/          # Custom KiCad footprints
├── 3d-models/           # STEP files
├── releases/            # gitplm release output
├── docs/                # Documentation
└── scripts/             # Build/manufacturing scripts
```

## Requirements

- [KiCad 8.x](https://www.kicad.org/)
- [gitplm](https://github.com/git-plm/gitplm) - `go install github.com/git-plm/gitplm@latest`
- Python 3.x
- SQLite3

## Quick Start

```bash
# Clone with submodules
git clone --recurse-submodules https://github.com/r-mccarty/rs1-hardware.git

# Build parts database for KiCad
cd rs1-hardware
python scripts/build-database.py

# Open in KiCad
kicad boards/rs1-main/rs1-main.kicad_pro
```

## Parts Database

This project uses [gitplm](https://github.com/git-plm/gitplm) for PLM with a forked parts database from [git-plm/parts](https://github.com/git-plm/parts).

Parts are stored in CSV files and converted to SQLite for KiCad Database Libraries:
- `database/partmaster.csv` - IPN to MPN mapping
- `database/*.csv` - Component categories with LCSC part numbers

### IPN Scheme

| Prefix | Description |
|--------|-------------|
| PCA-XXX | Printed Circuit Assemblies |
| PCB-XXX | Bare PCBs |
| ASY-XXX | Mechanical Assemblies |
| FIX-XXX | Test Fixtures |
| DOC-XXX | Documentation |

## Manufacturing

Designed for [JLCPCB](https://jlcpcb.com/) assembly with [LCSC](https://www.lcsc.com/) components.

```bash
# Generate JLCPCB-formatted BOM and CPL
python scripts/generate-jlcpcb-bom.py boards/rs1-main/

# Create release package
gitplm -release PCA-001-0001
```

## Related

- [hardwareOS](https://github.com/r-mccarty/hardwareOS) - Firmware and software
- [git-plm/gitplm](https://github.com/git-plm/gitplm) - PLM tooling

## License

MIT License - See [LICENSE](LICENSE)
