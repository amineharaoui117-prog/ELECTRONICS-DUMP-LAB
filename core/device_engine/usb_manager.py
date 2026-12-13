import platform
from pathlib import Path

class USBManager:

    def scan(self):
        system = platform.system().lower()

        if system == "linux":
            return self._scan_linux()

        if system == "windows":
            return self._scan_windows()

        if system == "darwin":
            return self._scan_macos()

        return []

    def _scan_linux(self):
        root = Path("/sys/bus/usb/devices")
        devices = []

        if not root.exists():
            return devices

        for item in root.iterdir():
            vid = item / "idVendor"
            pid = item / "idProduct"

            if not vid.exists() or not pid.exists():
                continue

            def read_file(name):
                path = item / name
                return path.read_text(errors="ignore").strip() if path.exists() else ""

            devices.append({
                "name": read_file("product") or item.name,
                "vendor_id": read_file("idVendor"),
                "product_id": read_file("idProduct"),
                "manufacturer": read_file("manufacturer"),
                "serial": read_file("serial"),
                "transport": "USB"
            })

        return devices

    def _scan_windows(self):
        try:
            import serial.tools.list_ports
            return [{
                "name": p.description or "Serial device",
                "vendor_id": f"{p.vid:04X}" if p.vid else "",
                "product_id": f"{p.pid:04X}" if p.pid else "",
                "serial": p.serial_number or "",
                "transport": "SERIAL/USB"
            } for p in serial.tools.list_ports.comports()]
        except ImportError:
            return []

    def _scan_macos(self):
        return []
