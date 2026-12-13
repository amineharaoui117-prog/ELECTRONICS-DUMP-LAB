import argparse
import json

from core.device_engine.usb_manager import USBManager
from core.loader.engine import LoaderEngine

def main():
    parser = argparse.ArgumentParser(
        description="ELECTRONICS-DUMP-LAB Universal Loader"
    )

    sub = parser.add_subparsers(dest="command")

    sub.add_parser("devices")
    info = sub.add_parser("info")
    info.add_argument("file")

    compare = sub.add_parser("compare")
    compare.add_argument("file1")
    compare.add_argument("file2")

    args = parser.parse_args()

    if args.command == "devices":
        devices = USBManager().scan()
        print(json.dumps(devices, indent=2, ensure_ascii=False))
        print(f"\nDetected devices: {len(devices)}")

    elif args.command == "info":
        print(json.dumps(
            LoaderEngine.file_info(args.file),
            indent=2,
            ensure_ascii=False
        ))

    elif args.command == "compare":
        print(json.dumps(
            LoaderEngine.compare(args.file1, args.file2),
            indent=2,
            ensure_ascii=False
        ))

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
