import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.loader.engine import LoaderEngine
from core.device_engine.usb_manager import USBManager


class ElectronicsDumpLab:
    def __init__(self, root):
        self.root = root
        self.root.title("ELECTRONICS-DUMP-LAB | Universal Loader")
        self.root.geometry("1050x700")
        self.root.minsize(850, 600)
        self.root.configure(bg="#101827")
        self.file_path = None

        self.build_ui()

    def build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Arial", 11), padding=9)

        header = tk.Frame(self.root, bg="#17243a")
        header.pack(fill="x")

        tk.Label(
            header, text="ELECTRONICS-DUMP-LAB",
            font=("Arial", 23, "bold"),
            fg="#38bdf8", bg="#17243a"
        ).pack(pady=(14, 3))

        tk.Label(
            header, text="UNIVERSAL PROGRAMMER & DUMP TOOL",
            font=("Arial", 10), fg="white", bg="#17243a"
        ).pack(pady=(0, 12))

        body = tk.Frame(self.root, bg="#101827")
        body.pack(fill="both", expand=True, padx=18, pady=18)

        sidebar = tk.Frame(body, bg="#17243a", width=225)
        sidebar.pack(side="left", fill="y", padx=(0, 15))
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="القائمة الرئيسية",
            font=("Arial", 15, "bold"),
            fg="white", bg="#17243a"
        ).pack(pady=20)

        self.menu_button(sidebar, "اختيار ملف DUMP", self.choose_file)
        self.menu_button(sidebar, "تحليل الملف", self.analyze_file)
        self.menu_button(sidebar, "مقارنة ملفين", self.compare_files)
        self.menu_button(sidebar, "اكتشاف USB", self.scan_usb)
        self.menu_button(sidebar, "معلومات المشروع", self.about)

        main = tk.Frame(body, bg="#101827")
        main.pack(side="left", fill="both", expand=True)

        self.file_label = tk.Label(
            main, text="لم يتم اختيار ملف",
            font=("Arial", 12), fg="#38bdf8",
            bg="#101827", anchor="w"
        )
        self.file_label.pack(fill="x", pady=(5, 15))

        tk.Label(
            main, text="لوحة العمليات والنتائج",
            font=("Arial", 17, "bold"),
            fg="white", bg="#101827"
        ).pack(anchor="w", pady=(0, 10))

        self.output = tk.Text(
            main, bg="#07111f", fg="#dbeafe",
            insertbackground="white",
            font=("Courier", 11),
            wrap="word", relief="flat",
            padx=12, pady=12
        )
        self.output.pack(fill="both", expand=True)

        self.log("ELECTRONICS-DUMP-LAB")
        self.log("Universal Loader - Desktop Interface")
        self.log("واجهة التطوير جاهزة.")
        self.log("اختر ملف DUMP للبدء.")

        tk.Label(
            self.root,
            text="ELECTRONICS-DUMP-LAB | Development Build 0.5",
            bg="#17243a", fg="#94a3b8", pady=8
        ).pack(fill="x")

    def menu_button(self, parent, text, command):
        ttk.Button(
            parent, text=text, command=command
        ).pack(fill="x", padx=12, pady=7)

    def log(self, text):
        self.output.insert("end", str(text) + "\n")
        self.output.see("end")

    def choose_file(self):
        filename = filedialog.askopenfilename(
            title="اختيار ملف DUMP",
            filetypes=[
                ("Firmware files", "*.bin *.rom *.hex *.eep"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.file_path = filename
            self.file_label.config(
                text="الملف: " + Path(filename).name
            )
            self.log("تم اختيار: " + filename)

    def analyze_file(self):
        if not self.file_path:
            messagebox.showwarning("تنبيه", "اختر ملفاً أولاً")
            return
        try:
            result = LoaderEngine.file_info(self.file_path)
            self.log("\n===== FILE ANALYSIS =====")
            for key, value in result.items():
                self.log(f"{key}: {value}")
        except Exception as error:
            messagebox.showerror("خطأ", str(error))

    def compare_files(self):
        first = filedialog.askopenfilename(
            title="اختيار الملف الأول"
        )
        if not first:
            return

        second = filedialog.askopenfilename(
            title="اختيار الملف الثاني"
        )
        if not second:
            return

        try:
            result = LoaderEngine.compare(first, second)
            self.log("\n===== DUMP COMPARISON =====")
            for key, value in result.items():
                self.log(f"{key}: {value}")
        except Exception as error:
            messagebox.showerror("خطأ", str(error))

    def scan_usb(self):
        self.log("\n===== USB SCAN =====")
        try:
            devices = USBManager().scan()
            if not devices:
                self.log("لم يتم العثور على أجهزة.")
                self.log("تأكد من توصيل الجهاز والتعريفات.")
                return

            for number, device in enumerate(devices, 1):
                self.log(f"\nDevice {number}")
                for key, value in device.items():
                    self.log(f"{key}: {value}")

        except Exception as error:
            self.log("USB Error: " + str(error))

    def about(self):
        messagebox.showinfo(
            "حول البرنامج",
            "ELECTRONICS-DUMP-LAB\n"
            "Universal Loader\n"
            "Development Version 0.5\n\n"
            "واجهة أولية لتحليل ومقارنة ملفات DUMP."
        )


def main():
    root = tk.Tk()
    ElectronicsDumpLab(root)
    root.mainloop()


if __name__ == "__main__":
    main()
