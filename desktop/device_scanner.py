# desktop_app/device_scanner.py
import psutil

def list_drives():
    parts = psutil.disk_partitions(all=False)
    drives = []
    for p in parts:
        try:
            drives.append(f"{p.device} ({p.mountpoint})")
        except Exception:
            continue
    # include simple root (for demo)
    if not drives:
        drives = ["C: (/)"]
    return drives
