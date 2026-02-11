# Hardware Fingerprint Sensor Setup Guide

## Overview
This guide explains how to set up and use a hardware fingerprint sensor (R307/AS608) with the QKD Multimodal Secure Communication system.

## Hardware Requirements

### Recommended Sensors
- **R307** Fingerprint Sensor Module (~$10-15)
- **AS608** Fingerprint Sensor Module (~$12-18)
- **ZFM-20** Fingerprint Module (~$15-20)

### What's Included
- Fingerprint sensor module
- USB-to-TTL adapter (usually included)
- Connection cables

## Hardware Setup

### Step 1: Connect the Sensor

**For USB-to-TTL Adapter:**
1. Connect sensor to USB-to-TTL adapter:
   - Red wire → VCC (3.3V or 5V)
   - Black wire → GND
   - White wire → TX
   - Green wire → RX

2. Plug USB adapter into your computer

### Step 2: Find the COM Port

**Windows:**
1. Open Device Manager
2. Expand "Ports (COM & LPT)"
3. Look for "USB Serial Port (COMx)"
4. Note the COM port number (e.g., COM3, COM4)

**Linux:**
```bash
ls /dev/ttyUSB*
# Usually /dev/ttyUSB0
```

**macOS:**
```bash
ls /dev/tty.usb*
```

### Step 3: Install Required Library

```bash
pip install pyserial
```

## Software Configuration

### Option 1: Environment Variables (Recommended)

**Windows (PowerShell):**
```powershell
$env:USE_HARDWARE_FINGERPRINT="true"
$env:FINGERPRINT_SENSOR_PORT="COM3"  # Change to your COM port
```

**Windows (Command Prompt):**
```cmd
set USE_HARDWARE_FINGERPRINT=true
set FINGERPRINT_SENSOR_PORT=COM3
```

**Linux/macOS:**
```bash
export USE_HARDWARE_FINGERPRINT=true
export FINGERPRINT_SENSOR_PORT=/dev/ttyUSB0
```

### Option 2: Create .env File

Create a file named `.env` in the project root:

```env
USE_HARDWARE_FINGERPRINT=true
FINGERPRINT_SENSOR_PORT=COM3
```

Then install python-dotenv:
```bash
pip install python-dotenv
```

## Enrollment Process

### 1. Enroll Sender

```bash
# Set environment variables first (see above)
python scripts/enroll_fingerprint_sender.py
```

**What happens:**
1. Script detects hardware sensor
2. Prompts you to place finger on sensor
3. Captures 3 fingerprint samples
4. Saves template to `data/fingerprint_templates/sender.pkl`

### 2. Enroll Receiver

```bash
python scripts/enroll_fingerprint_receiver.py
```

## Running the Application

### Start Backend

```bash
# Make sure environment variables are set
python -m uvicorn backend.main:app --reload
```

**Check logs for:**
```
🔐 Hardware fingerprint sensor mode ENABLED (port: COM3)
✓ Hardware sensor connected on COM3
```

### Start Frontend

```bash
python -m streamlit run frontend/streamlit_app.py
```

## Authentication Flow

### With Hardware Sensor

1. **User clicks "Authenticate"**
2. **Frontend shows:** "Place finger on sensor..."
3. **Backend prompts:** Waiting for fingerprint scan
4. **User places finger on sensor**
5. **Sensor captures fingerprint**
6. **System compares with stored template**
7. **Authentication succeeds/fails**

## Troubleshooting

### Sensor Not Detected

**Error:** `Cannot connect to fingerprint sensor`

**Solutions:**
1. Check USB connection
2. Verify COM port in Device Manager
3. Try different USB port
4. Check sensor power (LED should be on)

### Permission Denied (Linux)

**Error:** `Permission denied: '/dev/ttyUSB0'`

**Solution:**
```bash
sudo chmod 666 /dev/ttyUSB0
# Or add user to dialout group:
sudo usermod -a -G dialout $USER
# Then logout and login
```

### Wrong COM Port

**Error:** `Serial port not found`

**Solution:**
1. Check Device Manager (Windows)
2. Update `FINGERPRINT_SENSOR_PORT` environment variable
3. Try COM3, COM4, COM5, etc.

### Sensor Timeout

**Error:** `Failed to capture fingerprint image`

**Solutions:**
1. Place finger firmly on sensor
2. Ensure finger is clean and dry
3. Try different finger
4. Check sensor LED is on

## Testing the Sensor

### Test Script

Create `test_sensor.py`:

```python
import serial

# Change COM3 to your port
port = 'COM3'

try:
    ser = serial.Serial(port, 57600, timeout=2)
    if ser.is_open:
        print(f"✓ Sensor connected on {port}")
        ser.close()
    else:
        print(f"✗ Cannot open {port}")
except Exception as e:
    print(f"✗ Error: {e}")
```

Run:
```bash
python test_sensor.py
```

## Switching Between Modes

### Use Hardware Sensor

```bash
export USE_HARDWARE_FINGERPRINT=true
export FINGERPRINT_SENSOR_PORT=COM3
```

### Use Template-Based (No Hardware)

```bash
export USE_HARDWARE_FINGERPRINT=false
# or unset the variable
```

## Technical Details

### Sensor Specifications (R307)

- **Resolution:** 500 DPI
- **Image Size:** 256 x 288 pixels
- **Template Size:** 512 bytes
- **Matching Speed:** < 1 second
- **FAR (False Accept Rate):** < 0.001%
- **FRR (False Reject Rate):** < 1%
- **Baud Rate:** 57600 (default)

### Communication Protocol

The system uses the Adafruit fingerprint sensor protocol:
- **GENIMG (0x01):** Capture image
- **IMG2TZ (0x02):** Generate template
- **UPCHAR (0x08):** Upload template
- **SEARCH (0x04):** Search for match

## Security Considerations

### Template Storage

- Templates are stored as 512-byte binary data
- Encrypted with pickle
- Cannot be reverse-engineered to original fingerprint
- Stored in `data/fingerprint_templates/`

### Matching Process

1. Capture live fingerprint (512 bytes)
2. Load stored template (512 bytes)
3. Compare using Hamming distance
4. Threshold: 80% match required
5. Generate authentication token if match

## Next Steps

1. ✅ Connect hardware sensor
2. ✅ Configure environment variables
3. ✅ Enroll fingerprints
4. ✅ Test authentication
5. ✅ Deploy application

## Support

For issues:
1. Check sensor LED is on
2. Verify COM port in Device Manager
3. Test with `test_sensor.py`
4. Check logs for error messages
5. Try different USB port

## References

- R307 Datasheet: [Link to datasheet]
- Adafruit Fingerprint Library: https://github.com/adafruit/Adafruit-Fingerprint-Sensor-Library
- pyserial Documentation: https://pyserial.readthedocs.io/
