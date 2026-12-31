import asyncio
from bleak import BleakScanner

# 128-Bit-UUID für Google Find Hub / Find My Device Network (0xFEAA)
FMDN_SERVICE_UUID = "0000feaa-0000-1000-8000-00805f9b34fb"

def estimate_distance(rssi):
    """Grober Schätzwert der Entfernung anhand der Signalstärke (RSSI)."""
    if rssi >= -55:
        return "Sehr nah (< 1 Meter)"
    elif rssi >= -70:
        return "In der Nähe (1 - 3 Meter)"
    elif rssi >= -85:
        return "Im selben Raum / Bereich (3 - 10 Meter)"
    else:
        return "Weit entfernt (> 10 Meter)"

async def scan_for_google_tags():
    print("Suche nach UGREEN FineTrack G / Google-Find-Hub-Tags...")
    print("Drücke Strg+C zum Beenden.\n")

    def detection_callback(device, advertisement_data):
        payload = advertisement_data.service_data.get(FMDN_SERVICE_UUID)
        if not payload:
            return

        # Google-FMDN-Frames starten mit 0x40 oder 0x41, gefolgt von 20 Byte EID
        frame_type = payload[0]
        if frame_type in (0x40, 0x41):
            eid_hex = payload[1:21].hex()
            rssi = advertisement_data.rssi
            dist = estimate_distance(rssi)
            print(
                f"[Gefunden] MAC: {device.address} | Typ: 0x{frame_type:02x} | "
                f"Signal: {rssi} dBm | Abstand: {dist} | EID: {eid_hex[:12]}..."
            )

    scanner = BleakScanner(detection_callback=detection_callback)
    await scanner.start()

    try:
        while True:
            await asyncio.sleep(1.0)
    except KeyboardInterrupt:
        print("\nScan beendet.")
    finally:
        await scanner.stop()

if __name__ == "__main__":
    asyncio.run(scan_for_google_tags())

