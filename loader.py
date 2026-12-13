#!/usr/bin/env python3
"""ELECTRONICS-DUMP-LAB Loader v0.1 - safe dump file manager."""

import argparse
import hashlib
import shutil
from pathlib import Path
from datetime import datetime

VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parent
DUMPS = ROOT / "dumps"
BACKUPS = ROOT / "backups"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_file(path):
    if not path.is_file():
        raise FileNotFoundError(f"الملف غير موجود: {path}")
    print(f"الملف: {path.name}")
    print(f"الحجم: {path.stat().st_size} bytes")
    print(f"SHA256: {sha256(path)}")


def load_file(source, name=None):
    if not source.is_file():
        raise FileNotFoundError(f"الملف غير موجود: {source}")
    DUMPS.mkdir(parents=True, exist_ok=True)
    filename = name or source.name
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise ValueError("اسم الملف غير صالح")
    target = DUMPS / filename
    if target.exists():
        raise FileExistsError(f"الملف موجود مسبقاً: {target}")
    shutil.copy2(source, target)
    if sha256(source) != sha256(target):
        target.unlink(missing_ok=True)
        raise IOError("فشل التحقق من النسخة المنسوخة")
    print("تم تحميل نسخة الملف والتحقق منها:")
    inspect_file(target)


def backup_file(source):
    if not source.is_file():
        raise FileNotFoundError(f"الملف غير موجود: {source}")
    BACKUPS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = BACKUPS / f"{source.stem}-{stamp}{source.suffix}"
    shutil.copy2(source, target)
    if sha256(source) != sha256(target):
        target.unlink(missing_ok=True)
        raise IOError("فشل التحقق من النسخة الاحتياطية")
    print(f"النسخة الاحتياطية: {target}")
    print(f"SHA256: {sha256(target)}")


def compare_files(first, second):
    if not first.is_file() or not second.is_file():
        raise FileNotFoundError("تأكد من وجود الملفين")
    same_size = first.stat().st_size == second.stat().st_size
    same_hash = sha256(first) == sha256(second)
    print(f"تطابق الحجم: {'نعم' if same_size else 'لا'}")
    print(f"تطابق المحتوى: {'نعم' if same_hash else 'لا'}")
    print(f"SHA256 الأول: {sha256(first)}")
    print(f"SHA256 الثاني: {sha256(second)}")


def main():
    parser = argparse.ArgumentParser(
        description="ELECTRONICS-DUMP-LAB Loader"
    )
    parser.add_argument("--version", action="version",
                        version=f"Loader v{VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("inspect", help="فحص ملف DUMP")
    p.add_argument("file")

    p = sub.add_parser("load", help="نسخ ملف إلى مجلد DUMPS")
    p.add_argument("file")
    p.add_argument("--name")

    p = sub.add_parser("backup", help="إنشاء نسخة احتياطية")
    p.add_argument("file")

    p = sub.add_parser("compare", help="مقارنة ملفين")
    p.add_argument("first")
    p.add_argument("second")

    args = parser.parse_args()

    if args.command == "inspect":
        inspect_file(Path(args.file))
    elif args.command == "load":
        load_file(Path(args.file), args.name)
    elif args.command == "backup":
        backup_file(Path(args.file))
    elif args.command == "compare":
        compare_files(Path(args.first), Path(args.second))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"خطأ: {error}")
