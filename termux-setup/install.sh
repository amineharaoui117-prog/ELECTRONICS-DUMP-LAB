#!/data/data/com.termux/files/usr/bin/bash
set -e
pkg update -y
pkg install python -y
echo
echo "تم تجهيز متطلبات ELECTRONICS-DUMP-LAB v0.4"
echo "شغّل: python lab.py --help"
