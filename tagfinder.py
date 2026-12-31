import asyncio
import time
from collections import deque
from bleak import BleakScanner
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# 128-bit UUID for Google Find Hub / Find My Device Network (0xFEAA)
FMDN_SERVICE_UUID = "0000feaa-0000-1000-8000-00805f9b34fb"

# Remove tags from the table after 30 seconds without a signal
STALE_AFTER_SECONDS = 30.0

console = Console()
tags = {}


def estimate_distance(rssi: float) -> tuple[str, str]:
    """Return distance label and color based on smoothed RSSI."""
    if rssi >= -55:
        return "Very close (< 1 m)", "bold green"
    if rssi >= -70:
        return "Nearby (1–3 m)", "green"
    if rssi >= -85:
        return "Same room (3–10 m)", "yellow"
    return "Far away (> 10 m)", "red"


def signal_bar(rssi: float, width: int = 14) -> Text:
    """Build a colored signal bar between -100 dBm and -40 dBm."""
    clamped = max(-100.0, min(-40.0, rssi))
    ratio = (clamped + 100.0) / 60.0
    filled = round(ratio * width)
    _, color = estimate_distance(rssi)

    bar = Text()
    bar.append("█" * filled, style=color)
    bar.append("░" * (width - filled), style="grey35")
    return bar


def trend_arrow(samples: deque[int]) -> Text:
    """Show whether the signal has recently grown stronger or weaker."""
    if len(samples) < 4:
        return Text("•", style="dim")
    recent = sum(list(samples)[-2:]) / 2
    older = sum(list(samples)[:-2]) / (len(samples) - 2)
    diff = recent - older
    if diff >= 2.0:
        return Text("↗ closer", style="green")
    if diff <= -2.0:
        return Text("↘ farther", style="red")
    return Text("→ steady", style="cyan")


def build_view() -> Panel:
    now = time.monotonic()
    expired = [eid for eid, info in tags.items() if now - info["last_seen"] > STALE_AFTER_SECONDS]
    for eid in expired:
        del tags[eid]

    table = Table(expand=True, show_header=True, header_style="bold cyan", box=None)
    table.add_column("EID (Short)", style="bold white", no_wrap=True)
    table.add_column("Signal", no_wrap=True)
    table.add_column("RSSI (Avg)", justify="right", no_wrap=True)
    table.add_column("Trend", no_wrap=True)
    table.add_column("Distance")
    table.add_column("Type", justify="center", no_wrap=True)
    table.add_column("Last Seen", justify="right", no_wrap=True)

    sorted_tags = sorted(
        tags.items(),
        key=lambda item: sum(item[1]["samples"]) / len(item[1]["samples"]),
        reverse=True,
    )

    for eid, info in sorted_tags:
        avg_rssi = sum(info["samples"]) / len(info["samples"])
        dist_text, color = estimate_distance(avg_rssi)
        age = now - info["last_seen"]

        table.add_row(
            f"{eid[:12]}…",
            signal_bar(avg_rssi),
            Text(f"{avg_rssi:5.1f} dBm", style=color),
            trend_arrow(info["samples"]),
            Text(dist_text, style=color),
            f"0x{info['frame_type']:02x}",
            f"{age:4.1f} s ago",
        )

    if not sorted_tags:
        body = Text(
            "\nWaiting for Bluetooth signals (UUID 0xFEAA) in range …\n",
            style="dim",
            justify="center",
        )
    else:
        body = table

    return Panel(
        body,
        title="[bold cyan]UGREEN FineTrack G · Live Radar (Google Find Hub)[/bold cyan]",
        subtitle=f"[dim]Active: {len(sorted_tags)} tag(s) · Press Ctrl+C to quit[/dim]",
        border_style="cyan",
        padding=(1, 2),
    )


async def scan_for_google_tags():
    def detection_callback(device, advertisement_data):
        payload = advertisement_data.service_data.get(FMDN_SERVICE_UUID)
        if not payload or len(payload) < 21:
            return

        frame_type = payload[0]
        if frame_type not in (0x40, 0x41):
            return

        eid_hex = payload[1:21].hex()
        entry = tags.get(eid_hex)
        if entry is None:
            entry = {
                "samples": deque(maxlen=6),
                "frame_type": frame_type,
                "last_seen": 0.0,
            }
            tags[eid_hex] = entry

        entry["samples"].append(advertisement_data.rssi)
        entry["frame_type"] = frame_type
        entry["last_seen"] = time.monotonic()

    scanner = BleakScanner(detection_callback=detection_callback)
    await scanner.start()

    try:
        with Live(build_view(), console=console, refresh_per_second=4, screen=True) as live:
            while True:
                live.update(build_view())
                await asyncio.sleep(0.25)
    except KeyboardInterrupt:
        pass
    finally:
        await scanner.stop()


if __name__ == "__main__":
    asyncio.run(scan_for_google_tags())

