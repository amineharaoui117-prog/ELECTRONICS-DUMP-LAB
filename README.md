# ELECTRONICS-DUMP-LAB v0.4

مختبر ملفات Firmware وDUMP يعمل على Android/Termux باستخدام Python القياسي.

## الجديد في v0.4
- تحليل DUMP: الحجم، SHA-256، Entropy، نسب البايتات `00` و`FF`، وملخص كتل الملف.
- قاعدة بيانات أولية لشرائح EEPROM/Flash من عائلات I2C 24xx وSPI 25xx وMicrowire 93xx.
- عرض الشرائح أو البحث داخل القاعدة بالأمر `chips`.
- مطابقة سعة الملف مع القاعدة كـ **مرشح بالحجم فقط**؛ لا يمكن تحديد الشريحة من حجم DUMP وحده.
- الإبقاء على أدوات v0.3: Hex، البحث، المقارنة، النسخ الاحتياطي، تعديل نسخة منفصلة، Intel HEX، وفحص التواقيع.

## التثبيت في Termux
```bash
pkg update -y
pkg install python unzip -y
unzip ELECTRONICS-DUMP-LAB-v0.4.zip
cd ELECTRONICS-DUMP-LAB-v0.4
python lab.py version
```

## أوامر الاستخدام
```bash
python lab.py chips
python lab.py chips 24C
python lab.py eeprom-analyze dump.bin
python lab.py eeprom-analyze dump.bin --block-size 512
python lab.py info dump.bin
python lab.py hex dump.bin --offset 0x100 --length 256
python lab.py search dump.bin "FF D8 FF"
python lab.py compare original.bin backup.bin
python lab.py backup dump.bin --out backups
python lab.py scan firmware.bin
python lab.py ihex-check firmware.hex
python lab.py patch dump.bin output.bin --offset 0x10 --old "00 FF" --new "12 34"
```

## تفسير النتائج
- Entropy مقياس لتنوع البيانات، وليس حكماً على سلامة الملف أو كونه مشفراً.
- كثرة `FF` أو `00` قد تشير إلى مناطق غير مبرمجة، لكنها ليست دليلاً قاطعاً.
- تطابق السعة مع شريحة في القاعدة لا يثبت هوية الشريحة.
- قاعدة البيانات مرجعية أولية وقد لا تغطي كل الشركات واللاحقات.

## حدود السلامة
هذه نسخة تحليل ملفات فقط. لا تتصل بمبرمج EEPROM، ولا تقرأ/تكتب الشريحة، ولا تفلّش ESP32 أو Arduino. قبل أي عمل على العتاد يجب معرفة رقم القطعة الكامل، ورقة البيانات، جهد التشغيل، نوع الواجهة، التوصيلات، ومبرمج متوافق. لا توصل 5V إلى شريحة 3.3V. احتفظ دائماً بنسخة أصلية غير معدلة.


## English overview

**ELECTRONICS-DUMP-LAB** is a Python-based firmware and binary DUMP analysis toolkit for Android and Termux. It provides read-only analysis tools for EEPROM and Flash dump files, including file information, SHA-256 hashing, entropy analysis, byte distribution, block summaries, hexadecimal viewing, byte-pattern search, file comparison, backups, Intel HEX validation, signature scanning, and safe patching of a separate output copy.

### Supported analysis topics

- EEPROM and SPI Flash dump analysis
- 24xx I2C, 25xx SPI, and 93xx Microwire chip-family reference database
- Firmware and binary file inspection
- SHA-256 checksum and entropy analysis
- Hex viewer, byte search, and binary comparison
- Intel HEX validation and signature scanning
- Backup and separate-copy patch workflow
- Android and Termux command-line usage

### Project keywords

Firmware dump analyzer, EEPROM dump analysis, SPI Flash, I2C EEPROM, Microwire EEPROM, binary file analyzer, firmware inspection, HEX editor, SHA-256, entropy analysis, Android Termux, Python electronics repair tools.

**Safety:** This project analyzes files only. It does not connect to or program physical EEPROM/Flash chips and does not flash microcontrollers.
