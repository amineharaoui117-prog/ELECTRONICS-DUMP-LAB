#!/usr/bin/env python3
from pathlib import Path
from datetime import datetime
import shutil

target=Path("lab.py")
if not target.is_file():
    raise SystemExit("خطأ: شغّل هذا السكربت داخل مجلد v0.4 الذي يحتوي lab.py")
src=target.read_text(encoding="utf-8")
if 'VERSION = "0.4.0"' not in src:
    raise SystemExit("لم أتعرف على الإصدار 0.4.0؛ لم يتم تغيير الملف.")
if 'VERSION = "0.5.0"' in src:
    raise SystemExit("الإصدار v0.5 موجود مسبقاً.")

extra = r'''

def printable_strings(p, min_len=5, max_items=80):
    found=[]; run=bytearray()
    with open(p,"rb") as f:
        while True:
            b=f.read(CHUNK)
            if not b: break
            for x in b:
                if 32 <= x <= 126: run.append(x)
                else:
                    if len(run)>=min_len: found.append(run.decode("ascii",errors="replace"))
                    run.clear()
                    if len(found)>=max_items: return found
    if len(run)>=min_len and len(found)<max_items: found.append(run.decode("ascii",errors="replace"))
    return found

def ecu_analyze(p, system="auto", report=None, report_format="json"):
    p=Path(p)
    if not p.is_file(): raise FileNotFoundError(p)
    size=p.stat().st_size
    if size==0: raise ValueError("الملف فارغ")
    counts=Counter(); ent_sum=0.0; total=0; blocks=[]
    with p.open("rb") as f:
        off=0
        while True:
            b=f.read(CHUNK)
            if not b: break
            counts.update(b); e=entropy(b); ent_sum+=e*len(b); total+=len(b)
            blocks.append({"offset":off,"size":len(b),"entropy":round(e,4),
                           "zero_pct":round(b.count(0)/len(b)*100,2),
                           "ff_pct":round(b.count(255)/len(b)*100,2)})
            off+=len(b)
    labels={"AUTO":"غير محدد","ECU":"وحدة المحرك ECU/ECM","TCU":"وحدة ناقل الحركة",
            "ABS":"وحدة المكابح ABS","AIRBAG":"وحدة الوسائد الهوائية","BCM":"وحدة هيكل السيارة"}
    key=system.upper()
    if key not in labels: raise ValueError("اختر AUTO أو ECU أو TCU أو ABS أو AIRBAG أو BCM")
    with p.open("rb") as f: head=f.read(32)
    strings=printable_strings(p)
    result={"tool":"ELECTRONICS-DUMP-LAB","version":"0.5.0","file":p.name,
      "size_bytes":size,"sha256":digest(p),"system_category":key,"system_label":labels[key],
      "entropy_bits_per_byte":round(ent_sum/total,4),
      "zero_percent":round(counts[0]/size*100,2),"ff_percent":round(counts[255]/size*100,2),
      "first_32_bytes_hex":head.hex(" ").upper(),"ascii_strings":strings,"blocks":blocks,
      "limitations":["الفئة اختيار المستخدم وليست تحديداً آلياً للوحدة.",
      "Entropy والسلاسل النصية لا تثبت الشركة أو الطراز أو نوع الشريحة.",
      "لا يوجد اتصال بالسيارة أو كتابة أو تفليش أو فك تشفير."]}
    print("تحليل:",p.name,"| الفئة:",labels[key],"| الحجم:",size,"بايت")
    print("SHA-256:",result["sha256"])
    print("Entropy:",result["entropy_bits_per_byte"],"| 00:",result["zero_percent"],"% | FF:",result["ff_percent"],"%")
    print("سلاسل ASCII المكتشفة:",len(strings))
    for s in strings[:20]: print("  "+s)
    print("تنبيه: النتائج قرائن أولية ولا تثبت هوية ECU.")
    if report:
        out=Path(report); out.parent.mkdir(parents=True,exist_ok=True)
        if report_format=="json":
            out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
        else:
            lines=[f"{k}: {v}" for k,v in result.items() if k not in ("blocks","ascii_strings","limitations")]
            lines+=["","ASCII strings:"]+strings+["","Limitations:"]+result["limitations"]
            out.write_text("\n".join(lines)+"\n",encoding="utf-8")
        print("حُفظ التقرير:",out)

def systems():
    for code,name,desc in [
      ("ECU/ECM","وحدة المحرك","بنزين وديزل وحقن Common Rail"),
      ("TCU","وحدة ناقل الحركة","ناقل الحركة المتحكم به إلكترونياً"),
      ("ABS","وحدة المكابح","ABS/ESP"),
      ("AIRBAG","الوسائد الهوائية","SRS"),
      ("BCM","وحدة الهيكل","الإضاءة والأبواب ووظائف الهيكل"),
      ("EEPROM/FLASH","الذاكرة","EEPROM وSPI Flash وFirmware BIN")]:
        print(f"{code:<12} | {name} | {desc}")
'''
if src.count("def main():") != 1: raise SystemExit("موضع الدوال غير واضح؛ لم يتغير الملف.")
src=src.replace("def main():",extra+"\n\ndef main():",1)
src=src.replace('VERSION = "0.4.0"','VERSION = "0.5.0"',1)
src=src.replace('description="مختبر الإلكترونيات والدامب v0.4"','description="مختبر الإلكترونيات والدامب v0.5"',1)
anchor='    q=s.add_parser("eeprom-analyze"); q.add_argument("file"); q.add_argument("--block-size",type=int,default=256)\n'
addition=anchor+'''    q=s.add_parser("ecu-analyze",help="تحليل أولي لملف DUMP")
    q.add_argument("file"); q.add_argument("--system",choices=["auto","ECU","TCU","ABS","AIRBAG","BCM"],default="auto")
    q.add_argument("--report"); q.add_argument("--format",choices=["json","txt"],default="json")
    s.add_parser("systems",help="عرض فئات وحدات السيارات")
'''
if src.count(anchor)!=1: raise SystemExit("موضع الأوامر غير واضح؛ لم يتغير الملف.")
src=src.replace(anchor,addition,1)
dispatch='        elif a.cmd=="eeprom-analyze": eeprom_analyze(a.file,a.block_size)\n'
newdispatch=dispatch+'        elif a.cmd=="ecu-analyze": ecu_analyze(a.file,a.system,a.report,a.format)\n        elif a.cmd=="systems": systems()\n'
if src.count(dispatch)!=1: raise SystemExit("موضع ربط الأوامر غير واضح؛ لم يتغير الملف.")
src=src.replace(dispatch,newdispatch,1)
compile(src,"lab.py","exec")
backup=target.with_name("lab.py.v0.4-"+datetime.now().strftime("%Y%m%d-%H%M%S")+".bak")
shutil.copy2(target,backup)
tmp=target.with_suffix(".py.tmp"); tmp.write_text(src,encoding="utf-8"); tmp.replace(target)
print("تم التحديث إلى v0.5.0. النسخة الاحتياطية:",backup)
