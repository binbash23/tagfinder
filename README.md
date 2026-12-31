# UGREEN FineTrack G – Local BLE Tracking (Google Find Hub)

This project contains the Python script `track_ugreen_google.py` to locate UGREEN tags supporting Google's **Find Hub** (formerly Find My Device, e.g., FineTrack G, FineTrack Slim G, or FineTrack Duo) locally over Bluetooth Low Energy (BLE) using signal strength (RSSI).

## Requirements

- Python 3.8 or newer
- Bluetooth adapter (on Linux with an active BlueZ service)
- `bleak` package

## Installation

```bash
pip install bleak
```

## Usage

1. Save the script as `track_ugreen_google.py`.
2. Start scanning in your terminal:

```bash
python track_ugreen_google.py
```

3. Stop scanning at any time with `Ctrl+C`.

## How It Works

- **Service UUID:** The script filters specifically for Bluetooth service data under the 128-bit UUID `0000feaa-0000-1000-8000-00805f9b34fb` (`0xFEAA`).
- **Frame Types:** It evaluates Google FMDN frames starting with byte `0x40` or `0x41` (UT byte off or on).
- **Identifier (EID):** The frame byte is followed by 20 bytes of the rotating *Ephemeral Identifier* (`payload[1:21]`), printing the first 12 hex characters.
- **Distance Estimate (RSSI):**

| RSSI Range | Estimated Distance |
| --- | --- |
| `>= -55 dBm` | Very close (< 1 meter) |
| `-56` to `-70 dBm` | Nearby (1 - 3 meters) |
| `-71` to `-85 dBm` | Same room / area (3 - 10 meters) |
| `< -85 dBm` | Far away (> 10 meters) |

## Limitations & Notes

- **Address and EID Rotation:** Both the Bluetooth MAC address and the 20-byte EID rotate every **1024 seconds** (about 17 minutes) by default. Within that window, the EID stays constant.
- **Local Range Only:** The script only receives direct BLE advertisements within radio range.
- **Worldwide Location Lookup:** Google does not provide an official Python API for Find Hub. Community projects such as `GoogleFindMyTools` fetch and locally decrypt stored location data from your Google account (requiring a Google login and the keys from your Android setup).
- **Apple Find My Variant:** Older or Apple-only Find My models broadcast manufacturer data under Apple Company ID `0x004C` (frame byte `0x12`) instead of `0xFEAA` service data and are not detected by `track_ugreen_google.py`.
