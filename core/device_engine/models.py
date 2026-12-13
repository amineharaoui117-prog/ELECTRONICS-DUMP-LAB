from dataclasses import dataclass, field

@dataclass
class Device:
    name: str
    vendor_id: str = ""
    product_id: str = ""
    serial: str = ""
    transport: str = "USB"
    platform: str = ""
    adapter: str = ""
    capabilities: list = field(default_factory=list)
    status: str = "detected"
