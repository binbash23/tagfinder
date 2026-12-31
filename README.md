# UGREEN FineTrack G – Local BLE Tracking (Google Find Hub)

This project contains the Python script `tagfinder.py` to locate UGREEN tags supporting Google's **Find Hub** (formerly Find My Device, e.g., FineTrack G, FineTrack Slim G, or FineTrack Duo) locally over Bluetooth Low Energy (BLE) with a live terminal dashboard.

## Requirements

- Python 3.8 or newer
- Bluetooth adapter (on Linux with an active BlueZ service)
- `bleak` and `rich` packages

## Installation

```bash
pip install bleak rich
```

## Usage

1. Save the script as `tagfinder.py`.
2. Start the live radar in your terminal:

```bash
python tagfinder.py
```

3. Stop scanning at any time with `Ctrl+C`.

## How It Works

- **Service UUID:** Filters specifically for Bluetooth service data under the 128-bit UUID `0000feaa-0000-1000-8000-00805f9b34fb` (`0xFEAA`).
- **Frame Types:** Evaluates Google FMDN frames starting with byte `0x40` or `0x41` (UT byte off or on).
- **Identifier (EID):** Reads the 20-byte rotating *Ephemeral Identifier* (`payload[1:21]`) following the frame byte and displays the first 12 hex characters.
- **Live Dashboard:** Uses `rich` in full-screen mode (`refresh_per_second=4`) to sort active tags by proximity, smooth RSSI across the last 6 samples (`deque(maxlen=6)`), render a colored signal bar (`-100` to `-40 dBm`), show a movement trend (`↗ closer`, `↘ farther`, `→ steady`), and drop tags after 30 seconds without a signal.
- **Distance Estimate (Smoothed RSSI):**

| RSSI Range | Estimated Distance |
| --- | --- |
| `>= -55 dBm` | Very close (< 1 m) |
| `-56` to `-70 dBm` | Nearby (1–3 m) |
| `-71` to `-85 dBm` | Same room (3–10 m) |
| `< -85 dBm` | Far away (> 10 m) |

## Limitations & Notes

- **Address and EID Rotation:** Both the Bluetooth MAC address and the 20-byte EID rotate every **1024 seconds** (about 17 minutes) by default. Within that window, the EID stays constant.
- **Local Range Only:** The script only receives direct BLE advertisements within radio range.
- **Worldwide Location Lookup:** Google does not provide an official Python API for Find Hub. Community projects such as `GoogleFindMyTools` fetch and locally decrypt stored location data from your Google account (requiring a Google login and the keys from your Android setup).
- **Apple Find My Variant:** Older or Apple-only Find My models broadcast manufacturer data under Apple Company ID `0x004C` (frame byte `0x12`) instead of `0xFEAA` service data and are not detected by `tagfinder.py`.
