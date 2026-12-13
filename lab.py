#!/usr/bin/env python3
"""ELECTRONICS-DUMP-LAB v0.4 - safe, file-only firmware and EEPROM dump tools."""
import argparse, hashlib, shutil, sys, json, math
from pathlib import Path
from datetime import datetime
from collections import Counter
CHUNK = 1024 * 1024
VERSION = "0.5.0"

def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""): h.update(b)
    return h.hexdigest()

def info(p):
    p = Path(p)
    with p.open("rb") as f: head = f.read(64)
    print(f"الملف: {p.name}\nالحجم: {p.stat().st_size} بايت\nSHA-256: {digest(p)}")
    print("أول 64 بايت:", head.hex(" ").upper())

def hexview(p, off, n):
    p = Path(p); size = p.stat().st_size
    if off < 0 or n < 0 or off > size: raise ValueError("إزاحة/طول غير صالح")
    with p.open("rb") as f: f.seek(off); data = f.read(min(n, size-off))
    for i in range(0, len(data), 16):
        r = data[i:i+16]
        print(f'{off+i:08X}  {" ".join(f"{x:02X}" for x in r):<48} |{"".join(chr(x) if 32<=x<127 else "." for x in r)}|')

def search(p, pat, text=False):
    needle = pat.encode() if text else bytes.fromhex(pat.replace(" ", ""))
    if not needle: raise ValueError("نمط فارغ")
    hits=[]; carry=b""; base=0
    with open(p, "rb") as f:
        while b := f.read(CHUNK):
            d=carry+b; pos=0
            while (i := d.find(needle, pos)) >= 0:
                hits.append(base-len(carry)+i); pos=i+1
            base += len(b); carry=d[-(len(needle)-1):] if len(needle)>1 else b""
    print("عدد النتائج:", len(hits))
    for x in hits[:500]: print(f"0x{x:X} ({x})")

def compare(a,b,limit):
    count=shown=0; first=None; off=0
    with open(a,"rb") as fa, open(b,"rb") as fb:
        while True:
            x,y=fa.read(CHUNK),fb.read(CHUNK)
            if not x and not y: break
            for i,(u,v) in enumerate(zip(x,y)):
                if u!=v:
                    count+=1; first=off+i if first is None else first
                    if shown<limit: print(f"0x{off+i:X}: {u:02X} -> {v:02X}"); shown+=1
            count += abs(len(x)-len(y)); off += min(len(x),len(y))
    print("إجمالي الاختلافات:",count,"| أول اختلاف:", "لا يوجد" if first is None else hex(first))
    if Path(a).stat().st_size != Path(b).stat().st_size: print("الحجمان مختلفان")

def backup(p,out):
    p=Path(p); d=Path(out); d.mkdir(parents=True,exist_ok=True)
    target=d/(p.name+"."+datetime.now().strftime("%Y%m%d-%H%M%S")+".bak")
    shutil.copy2(p,target)
    meta={"source":str(p.resolve()),"backup":str(target.resolve()),"size":target.stat().st_size,
          "sha256":digest(target),"created":datetime.now().astimezone().isoformat()}
    target.with_suffix(target.suffix+".json").write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding="utf8")
    print("نسخة احتياطية:",target,"\nSHA-256:",meta["sha256"])

def patch(p,out,off,old,new):
    src,dst=Path(p),Path(out); a=bytes.fromhex(old); b=bytes.fromhex(new)
    if not a or len(a)!=len(b): raise ValueError("يجب تساوي طول OLD وNEW")
    if src.resolve()==dst.resolve(): raise ValueError("لا يمكن الكتابة فوق الأصل")
    if off<0 or off+len(a)>src.stat().st_size: raise ValueError("الإزاحة خارج الملف")
    with src.open("rb") as f: f.seek(off); actual=f.read(len(a))
    if actual!=a: raise ValueError(f"البيانات لا تطابق OLD: {actual.hex()}")
    dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    with dst.open("r+b") as f: f.seek(off); f.write(b)
    print("أنشئ ملف معدل منفصل:",dst,"\nSHA-256:",digest(dst))

def ihex(p):
    eof=False; count=0
    with open(p,encoding="ascii") as f:
        for no,line in enumerate(f,1):
            s=line.strip()
            if not s: continue
            if eof or not s.startswith(":") or (len(s)-1)%2: raise ValueError(f"صيغة غير صحيحة بالسطر {no}")
            try: r=bytes.fromhex(s[1:])
            except ValueError: raise ValueError(f"Hex غير صحيح بالسطر {no}")
            if len(r)<5 or len(r)!=r[0]+5 or sum(r)&255: raise ValueError(f"طول/Checksum غير صحيح بالسطر {no}")
            if r[3]==1:
                if r[0]!=0: raise ValueError(f"EOF غير صحيح بالسطر {no}")
                eof=True
            count+=1
    if not eof: raise ValueError("سجل EOF غير موجود")
    print(f"Intel HEX سليم: {count} سجل")

def scan(p):
    sig={"ELF":b"\x7fELF","ZIP":b"PK\x03\x04","PNG":b"\x89PNG\r\n\x1a\n","JPEG":b"\xff\xd8\xff",
         "Android boot":b"ANDROID!","U-Boot":b"\x27\x05\x19\x56","SquashFS":b"hsqs","CRAMFS":b"E\x3d\xcd\x28"}
    found=[]; carry=b""; base=0
    with open(p,"rb") as f:
        while b:=f.read(CHUNK):
            d=carry+b
            for name,needle in sig.items():
                pos=0
                while (i:=d.find(needle,pos))>=0: found.append((base-len(carry)+i,name)); pos=i+1
            base+=len(b); carry=d[-32:]
    print("تواقيع مكتشفة:" if found else "لم تُكتشف تواقيع معروفة (لا يعني ذلك تلف الملف).")
    for off,name in sorted(found)[:200]: print(f"0x{off:X}  {name}")

def load_db():
    candidates=[Path(__file__).with_name("eeprom_db.json"), Path.cwd()/"eeprom_db.json"]
    for p in candidates:
        if p.is_file(): return json.loads(p.read_text(encoding="utf-8"))
    raise FileNotFoundError("لم أجد eeprom_db.json بجانب lab.py")

def eeprom_db(query=None):
    chips=load_db()["chips"]
    rows=[c for c in chips if not query or query.lower() in (c["part"]+" "+c["family"]+" "+c["interface"]).lower()]
    if not rows: print("لا توجد نتيجة."); return
    print("قاعدة شرائح EEPROM/Flash (مرجع أولي، وليست تعريفاً تلقائياً):")
    for c in rows:
        print(f'{c["part"]:<12} | {c["interface"]:<12} | {c["capacity_bytes"]:>10} بايت | {c["organization"]}')
        print("  "+c["notes"])

def entropy(data):
    if not data: return 0.0
    counts=Counter(data); n=len(data)
    return -sum((v/n)*math.log2(v/n) for v in counts.values())

def eeprom_analyze(p, block_size=256):
    p=Path(p); size=p.stat().st_size
    if block_size<16 or block_size>65536: raise ValueError("حجم الكتلة يجب أن يكون بين 16 و65536")
    if size==0: raise ValueError("الملف فارغ")
    counts=Counter(); ent_sum=0.0; ent_bytes=0; blocks=[]
    with p.open("rb") as f:
        offset=0
        while True:
            b=f.read(block_size)
            if not b: break
            counts.update(b); ent_sum += entropy(b)*len(b); ent_bytes += len(b)
            blocks.append((offset,len(b),entropy(b),b.count(0x00)/len(b),b.count(0xFF)/len(b)))
            offset += len(b)
    zero=counts[0]/size; ff=counts[255]/size
    avg_ent=ent_sum/ent_bytes
    print(f"تحليل DUMP: {p.name}")
    print(f"الحجم: {size} بايت ({size/1024:.2f} KiB / {size/1048576:.3f} MiB)")
    print(f"SHA-256: {digest(p)}")
    print(f"Entropy: {avg_ent:.3f} bit/byte (من 0 إلى 8)")
    print(f"البايت 00: {zero*100:.1f}% | البايت FF: {ff*100:.1f}%")
    if zero>0.90: print("ملاحظة: الملف يغلب عليه 00؛ قد يكون ممسوحاً/فارغاً أو ذا محتوى صفري.")
    if ff>0.90: print("ملاحظة: الملف يغلب عليه FF؛ قد يكون ممسوحاً/فارغاً أو ذا محتوى FF.")
    print("\nمطابقة السعة مع قاعدة البيانات:")
    matches=[c for c in load_db()["chips"] if c["capacity_bytes"]==size]
    if matches:
        for c in matches: print(f'مرشح بالحجم فقط: {c["part"]} ({c["interface"]})')
        print("تنبيه: تطابق السعة لا يحدد الشريحة؛ قد تشترك شرائح كثيرة في الحجم نفسه.")
    else: print("لا توجد سعة مطابقة تماماً في القاعدة الحالية.")
    print(f"\nملخص الكتل ({block_size} بايت، أول 40 كتلة):")
    for off,n,e,z,fv in blocks[:40]:
        flags=[]
        if z>0.95: flags.append("معظمها 00")
        if fv>0.95: flags.append("معظمها FF")
        print(f"0x{off:08X} | {n:5d} B | H={e:.2f} | 00={z*100:5.1f}% | FF={fv*100:5.1f}%"+(" | "+"، ".join(flags) if flags else ""))
    if len(blocks)>40: print(f"... توجد {len(blocks)-40} كتلة إضافية؛ غيّر --block-size لتفصيل مختلف.")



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


def main():
    p=argparse.ArgumentParser(description="مختبر الإلكترونيات والدامب v0.5")
    s=p.add_subparsers(dest="cmd",required=True)
    s.add_parser("version")
    q=s.add_parser("info"); q.add_argument("file")
    q=s.add_parser("hex"); q.add_argument("file"); q.add_argument("--offset",type=lambda x:int(x,0),default=0); q.add_argument("--length",type=int,default=256)
    q=s.add_parser("search"); q.add_argument("file"); q.add_argument("pattern"); q.add_argument("--text",action="store_true")
    q=s.add_parser("compare"); q.add_argument("a"); q.add_argument("b"); q.add_argument("--limit",type=int,default=100)
    q=s.add_parser("backup"); q.add_argument("file"); q.add_argument("--out",default="backups")
    q=s.add_parser("patch"); q.add_argument("file"); q.add_argument("output"); q.add_argument("--offset",required=True,type=lambda x:int(x,0)); q.add_argument("--old",required=True); q.add_argument("--new",required=True)
    q=s.add_parser("ihex-check"); q.add_argument("file")
    q=s.add_parser("scan"); q.add_argument("file")
    q=s.add_parser("chips"); q.add_argument("query",nargs="?")
    q=s.add_parser("eeprom-analyze"); q.add_argument("file"); q.add_argument("--block-size",type=int,default=256)
    q=s.add_parser("ecu-analyze",help="تحليل أولي لملف DUMP")
    q.add_argument("file"); q.add_argument("--system",choices=["auto","ECU","TCU","ABS","AIRBAG","BCM"],default="auto")
    q.add_argument("--report"); q.add_argument("--format",choices=["json","txt"],default="json")
    s.add_parser("systems",help="عرض فئات وحدات السيارات")
    a=p.parse_args()
    try:
        if a.cmd=="version": print(f"ELECTRONICS-DUMP-LAB v{VERSION}")
        elif a.cmd=="info": info(a.file)
        elif a.cmd=="hex": hexview(a.file,a.offset,a.length)
        elif a.cmd=="search": search(a.file,a.pattern,a.text)
        elif a.cmd=="compare": compare(a.a,a.b,max(0,a.limit))
        elif a.cmd=="backup": backup(a.file,a.out)
        elif a.cmd=="patch": patch(a.file,a.output,a.offset,a.old,a.new)
        elif a.cmd=="ihex-check": ihex(a.file)
        elif a.cmd=="scan": scan(a.file)
        elif a.cmd=="chips": eeprom_db(a.query)
        elif a.cmd=="eeprom-analyze": eeprom_analyze(a.file,a.block_size)
        elif a.cmd=="ecu-analyze": ecu_analyze(a.file,a.system,a.report,a.format)
        elif a.cmd=="systems": systems()
    except (OSError,ValueError,json.JSONDecodeError) as e:
        print("خطأ:",e,file=sys.stderr); return 2
    return 0

if __name__=="__main__": raise SystemExit(main())
