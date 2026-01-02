# Testing Procedures

This document covers hardware validation and testing for RS-1 boards.

## Test Fixture Setup

### Hardware Required

- RS-1 Test Fixture PCB (FIX-001)
- Pogo pin headers (P75-E2 or equivalent)
- USB power supply (5V 2A)
- USB-UART adapter (3.3V)
- Multimeter
- Logic analyzer (optional)

### Pogo Pin Installation

1. Install pogo pins in fixture PCB
2. Verify pin alignment with RS-1 test points
3. Check spring action (100g nominal force)

## Test Sequence

### 1. Visual Inspection

Before powering:
- [ ] No visible solder bridges
- [ ] All components present and correctly oriented
- [ ] No damaged components
- [ ] PCB traces intact

### 2. Power Rails Test

| Test Point | Expected | Tolerance |
|------------|----------|-----------|
| TP1 (5V)   | 5.0V     | ±5%       |
| TP2 (3.3V) | 3.3V     | ±3%       |
| TP3 (1.8V) | 1.8V     | ±3%       |
| TP4 (GND)  | 0V       | Reference |

**Procedure**:
1. Connect 5V power to fixture
2. Measure each rail with multimeter
3. Check for excessive current draw (>500mA indicates short)

### 3. UART Communication Test

**Setup**:
1. Connect USB-UART to TP5 (TX), TP6 (RX), TP4 (GND)
2. Configure terminal: 115200 baud, 8N1

**Test**:
```bash
# Linux
picocom -b 115200 /dev/ttyUSB0

# Expected output on power-up
# [HardwareOS] Boot v1.0
# [HardwareOS] Initializing...
```

### 4. Boot Mode Test

**Normal Boot** (TP7 LOW):
- Device boots from flash
- LED blinks during startup

**Recovery Boot** (TP7 HIGH):
- Device enters USB boot mode
- Can flash firmware via USB

### 5. Sensor Interface Test

#### LD2450 Radar
```bash
# Check radar UART output
# TP5 should show radar frames at 10Hz
# Frame format: 0xF4 0xF3 0xF2 0xF1 [data] 0xF8 0xF7 0xF6 0xF5
```

#### SC3336 Camera
- Verify MIPI signals present (requires scope/analyzer)
- Check I2C communication to camera

### 6. I2C Bus Test

**Procedure**:
1. Connect logic analyzer to TP10 (SDA), TP11 (SCL)
2. Power on device
3. Look for I2C transactions at 400kHz

### 7. LED Status Test

| LED State | Meaning |
|-----------|---------|
| Off | No power |
| Solid | Booting |
| Slow blink | Ready |
| Fast blink | Error |

## Automated Testing

### Test Script

```bash
#!/bin/bash
# automated-test.sh

# Power on via GPIO or relay control
gpio_control power on
sleep 2

# Check UART for boot message
timeout 10 expect_uart "Boot complete" /dev/ttyUSB0
if [ $? -ne 0 ]; then
    echo "FAIL: Boot timeout"
    exit 1
fi

# Run self-test command
echo "selftest" > /dev/ttyUSB0
timeout 5 expect_uart "PASS" /dev/ttyUSB0
if [ $? -ne 0 ]; then
    echo "FAIL: Self-test failed"
    exit 1
fi

echo "PASS: All tests passed"
```

## Test Results Recording

Record results in test log:

```
Date: 2025-01-02
Board S/N: RS1-001
Tester: [Name]
Firmware: v1.0.0

Power Rails:    PASS
UART:           PASS
Radar:          PASS
Camera:         PASS
I2C:            PASS
LED:            PASS

Overall: PASS
```

## Troubleshooting

### No Power
1. Check USB power supply
2. Verify fixture pogo contact
3. Measure input voltage at test point

### No UART Output
1. Verify TX/RX not swapped
2. Check baud rate setting
3. Verify 3.3V logic levels

### Radar Not Responding
1. Check 5V to radar module
2. Verify UART connections
3. Try radar self-test command

### Camera Not Detected
1. Verify FPC connector seated
2. Check camera power rails
3. Scan I2C bus for camera address
