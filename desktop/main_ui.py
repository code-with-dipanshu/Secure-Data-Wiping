# desktop_app/main_ui.py
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import os

from device_scanner import list_drives
from ai_analyzer import quick_risk_assess
from secure_wipe import secure_delete_path
from certificate_maker import generate_certificate_for_files

ROOT = Path(__file__).resolve().parent.parent
CERTS_DIR = ROOT / "certificates"
CERTS_DIR.mkdir(exist_ok=True)

class SecureWipeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SecureWipe Pro - Demo")
        self.geometry("760x480")
        self.create_widgets()
        self.refresh_drives()

    def create_widgets(self):
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Detected Drives:").grid(column=0, row=0, sticky="w")
        self.drive_combo = ttk.Combobox(frm, state="readonly", width=70)
        self.drive_combo.grid(column=0, row=1, sticky="w")
        ttk.Button(frm, text="Refresh", command=self.refresh_drives).grid(column=1, row=1, padx=6)

        ttk.Label(frm, text="Files / Folders to delete:").grid(column=0, row=2, sticky="w", pady=(10,0))
        self.listbox = tk.Listbox(frm, height=10, width=95, selectmode=tk.EXTENDED)
        self.listbox.grid(column=0, row=3, columnspan=2, sticky="w")

        btn_frame = ttk.Frame(frm)
        btn_frame.grid(column=0, row=4, columnspan=2, pady=8, sticky="w")
        ttk.Button(btn_frame, text="Add Files / Folders", command=self.add_items).grid(column=0, row=0, padx=4)
        ttk.Button(btn_frame, text="Remove Selected", command=self.remove_selected).grid(column=1, row=0, padx=4)
        ttk.Button(btn_frame, text="Clear List", command=lambda: self.listbox.delete(0, tk.END)).grid(column=2, row=0, padx=4)

        ttk.Label(frm, text="Risk Assessment:").grid(column=0, row=5, sticky="w", pady=(10,0))
        self.risk_var = tk.StringVar(value="N/A")
        ttk.Label(frm, textvariable=self.risk_var).grid(column=1, row=5, sticky="w")

        self.progress = ttk.Progressbar(frm, length=700, mode="determinate")
        self.progress.grid(column=0, row=6, columnspan=2, pady=12)

        action_frame = ttk.Frame(frm)
        action_frame.grid(column=0, row=7, columnspan=2, sticky="w")
        ttk.Button(action_frame, text="Start Secure Wipe", command=self.confirm_and_start).grid(column=0, row=0, padx=4)
        ttk.Button(action_frame, text="Open Certificates Folder", command=self.open_certs).grid(column=1, row=0, padx=4)

    def refresh_drives(self):
        drives = list_drives()
        self.drive_combo['values'] = drives
        if drives:
            try:
                self.drive_combo.current(0)
            except Exception:
                pass

    def add_items(self):
        # allow both files and directories
        paths = filedialog.askopenfilenames(title="Select files to add")
        for p in paths:
            self.listbox.insert(tk.END, p)
        # also allow directories
        dirpath = filedialog.askdirectory(title="Or select a folder (Cancel to skip)")
        if dirpath:
            self.listbox.insert(tk.END, dirpath)
        self.update_risk()

    def remove_selected(self):
        sel = list(self.listbox.curselection())
        for i in reversed(sel):
            self.listbox.delete(i)
        self.update_risk()

    def update_risk(self):
        items = list(self.listbox.get(0, tk.END))
        if not items:
            self.risk_var.set("N/A")
            return
        scores = [quick_risk_assess(p) for p in items]
        agg = "High" if "High" in scores else ("Medium" if "Medium" in scores else "Low")
        self.risk_var.set(agg)

    def confirm_and_start(self):
        items = list(self.listbox.get(0, tk.END))
        if not items:
            messagebox.showwarning("No items", "Add files or folders to delete.")
            return
        self.update_risk()
        risk = self.risk_var.get()
        if not messagebox.askyesno("Confirm wipe", f"Risk: {risk}\nThis will permanently delete {len(items)} item(s). Proceed?"):
            return
        # run in background thread to avoid UI freeze
        t = threading.Thread(target=self._run_wipe, args=(items,), daemon=True)
        t.start()

    def _run_wipe(self, items):
        self.progress['maximum'] = len(items)
        self.progress['value'] = 0
        wiped = []
        for idx, p in enumerate(items, start=1):
            try:
                secure_delete_path(p)
                wiped.append(p)
            except Exception as e:
                print("Wipe error:", e)
            self.progress['value'] = idx
        # generate certificate
        cert_meta = {
            "device": self.drive_combo.get() or "unknown",
            "files": wiped,
            "risk": self.risk_var.get()
        }
        cert_path = generate_certificate_for_files(cert_meta, CERTS_DIR)
        messagebox.showinfo("Done", f"Secure wipe finished.\nCertificate: {cert_path}")
        self.progress['value'] = 0
        # refresh list (remove wiped items)
        for p in wiped:
            try:
                idx = list(self.listbox.get(0, tk.END)).index(p)
                self.listbox.delete(idx)
            except ValueError:
                pass
        self.update_risk()

    def open_certs(self):
        p = str(CERTS_DIR)
        if os.name == 'nt':
            os.startfile(p)
        else:
            import subprocess, sys
            if sys.platform == "darwin":
                subprocess.Popen(["open", p])
            else:
                subprocess.Popen(["xdg-open", p])
